"""Read the platform state for a challenge. ALWAYS run this before triggering anything.

Usage:
    python scripts/pipeline/state.py <challenge-id>
    python scripts/pipeline/state.py <challenge-id> --stale-only

Prints each dynamic check's status and staleness, the three gate readings, and the ordered list of
checks that actually need a re-run. The fairness gate also fails on any per-test `qualityCheck` note
that reads as criticism (overfit, coupling, brittleness, weak assertion, error-text pinning); use
`--notes` to read every note and the `overall` summary verbatim. A check that is running/pending must not be triggered again; a
check that is completed and not stale must not be re-run at all.
"""

from __future__ import annotations

import collections
import json
import shutil
import subprocess
import sys


def olympus_bin():
    """Resolve the CLI. On Windows the npm global bin is a .cmd shim that subprocess
    cannot find by bare name."""
    for name in ("olympus", "olympus.cmd", "olympus.ps1"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("olympus CLI not on PATH; npm i -g @shipd-ai/olympus-cli")

ORDER = ["verifyFairness", "solutionQuality", "descriptionQuality", "taskQuality",
         "verifyTests", "verifySolution", "verifyFlakiness"]


class StateUnreadable(Exception):
    """The platform could not be READ. This is NOT the same as a check being red.

    Network blips (ETIMEDOUT) and transient server errors are common on this CLI. Treating one as a
    failed check produces a misleading "STOP after <check>" when nothing is wrong with the bundle.
    The chain must still stop - never proceed on unknown state - but it has to say which it is.
    """


def view(challenge):
    last = ""
    for _attempt in range(3):
        out = subprocess.run([olympus_bin(), "checks", "view", challenge, "--json"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            return json.loads(out.stdout)
        except (ValueError, TypeError):
            last = (out.stdout or out.stderr or "")[:300]
    raise StateUnreadable(last or "no output from `olympus checks view`")


def runs_view(challenge):
    out = subprocess.run([olympus_bin(), "runs", "view", challenge, "--json"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(out.stdout)
    except (ValueError, TypeError):
        return {}


def replay_rate(path, ceiling=40):
    """Rate from a local replay log - the LIVE number once the platform's rollout is stale.

    Any change to the tests or the description stales every rollout, so the platform rate stops
    describing the current bundle the moment you push. Replaying the stored agent patches against
    the current suite is what measures it in between batches.
    """
    passing = total = 0
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if not line.startswith("RESULT|"):
                    continue
                parts = line.rstrip().split("|")
                if len(parts) < 4:
                    continue
                total += 1
                if parts[2] == "pass":
                    passing += 1
    except OSError:
        return None
    if not total:
        return None
    pct = 100 * passing // total
    detail = f"local replay {passing}/{total} = {pct}% (platform rollout is stale)"
    if passing == 0:
        return "unsolvable", detail
    if pct > ceiling:
        return "too_easy", detail
    return "ok", detail


def band_state(challenge, log=None, ceiling=40):
    """Measured solvability and difficulty, from the freshest rollout or a local replay.

    Returns (verdict, detail). verdict is one of: ok, unsolvable, too_easy, unmeasured.
    The chain runs this BEFORE any check so a 0% bundle recovers automatically instead of paying
    for seven checks against a task no agent can solve. RE-RUN IT after every change that can move
    the rate - a new test, a strengthened assertion, a removed feature - not only at the start.

    The measured set is EVERY NON-STALE RUN, which is the set on the current version. That can span
    several batches launched at different times; they still count together. Never score a single
    batchTag, and never mix in stale runs from an older version.
    """
    rv = runs_view(challenge)
    crit = rv.get("criteria") or {}
    rows = {c.get("id"): c for c in crit.get("criteria", []) if isinstance(c, dict)}
    fresh = [r for r in (rv.get("runs") or []) if not r.get("stale")]
    # A run with NO verdict is still being judged - a re-evaluation in flight, not a
    # failure. Counting those as non-passing reads a fresh push as "unsolvable" and would
    # send the caller off to remove a FEATURE on the strength of runs nobody has scored.
    inflight = [r for r in fresh if not r.get("verdict")]
    fresh = [r for r in fresh if r.get("verdict")]
    rate = crit.get("observedPassRate")
    if not fresh:
        local = replay_rate(log, ceiling) if log else None
        if local:
            return local
        if inflight:
            return ("unmeasured",
                    f"{len(inflight)} run(s) on this version are still being judged - no "
                    "verdict yet. Wait for them, or pass --replay-log to price it locally.")
        return ("unmeasured",
                "no fresh rollout - every run is stale against the current artifacts. Re-price with "
                "replay.sh (REPLAY_LOG=...) and pass --replay-log to measure it now.")
    passing = sum(1 for r in fresh if str(r.get("verdict", "")).startswith("PASS"))
    # "Latest batch" means every run on the CURRENT VERSION, which can span several batches run at
    # different times. Scoring only the newest batchTag is wrong and the error is large: on one
    # submission that read 2/6 = 33% where the correct set was 2/10 = 20%.
    tags = {r.get("batchTag") for r in fresh}
    spread = f" across {len(tags)} batch(es) on this version" if len(tags) > 1 else ""
    detail = (f"{passing}/{len(fresh)} fresh runs passing{spread}"
              + (f", observedPassRate={rate}" if rate is not None else "")
              + (f", difficulty={crit.get('computedDifficulty')}" if crit.get("computedDifficulty") else ""))
    solvable = rows.get("solvable") or {}
    difficulty = rows.get("difficulty") or {}
    if str(solvable.get("status")) == "fail" or (fresh and passing == 0):
        return "unsolvable", detail + " | " + str(solvable.get("detail") or "0 solved")
    if str(difficulty.get("status")) == "fail":
        return "too_easy", detail + " | " + str(difficulty.get("detail") or "over the ceiling")
    return "ok", detail


def fp_state(challenge, data=None):
    """The FP roll-up, and ONLY the roll-up. The CLI exposes nothing else about false positives.

    Verified against a live challenge: there is ZERO FP data at any depth of `checks view --json` or
    `runs view --json` beyond one criterion carrying a status and a one-line detail. No per-run FP
    verdict, no judge panel notes, no dissents, no list of which passing run was flagged.

    The criterion is LABELLED "No false positives" - that is its NAME, not its verdict. Reading the
    label as a result is how a tune run concludes "no false positives" while findings exist. The
    verdict is the `status` field: only `pass` means none were found, and even then the panel notes
    are not visible here.
    """
    data = data if data is not None else view(challenge)
    rows = []
    for source in ((data.get("readiness") or {}).get("criteria", []),
                   ((runs_view(challenge).get("criteria") or {}).get("criteria", []))):
        for c in source:
            if isinstance(c, dict) and "alsepositive" in str(c.get("id", "")).lower():
                rows.append(c)
    if not rows:
        return "unknown", "no FP criterion present - nothing has been reviewed yet"
    status = str(rows[0].get("status", "")).lower()
    detail = str(rows[0].get("detail") or "")
    return status, detail


def readiness_report(challenge, data):
    """Readiness criteria, the FP verdict, the Auto Review verdict and the rollout numbers.

    The rendered `problems view` can show a row as stale while the JSON readiness reports it
    passing, so read this rather than the human view. Everything here is READ-ONLY: the CLI cannot
    TRIGGER prechecks, the Scope Gate, rollouts or Auto Review, but it reads all of their results.
    """
    lines = []
    r = data.get("readiness") or {}
    flags = {k: v for k, v in r.items() if k != "criteria"}
    lines.append(f"readiness {flags}")
    for c in r.get("criteria", []):
        stale = "" if c.get("stale") is None else f" stale={c.get('stale')}"
        lines.append(f"  [{str(c.get('status')):5}] {str(c.get('label')):26}{stale} {str(c.get('detail'))[:90]}")
    a = (data.get("dynamicChecks") or {}).get("autoReview") or {}
    o = a.get("output") or {}
    if o:
        bands = ", ".join(f"{k}={(o.get(k) or {}).get('band')}"
                          for k in ("description", "tests", "solution") if isinstance(o.get(k), dict))
    status, detail = fp_state(challenge, data)
    if status == "pass":
        lines.append(f"  FP: PASS - {detail}")
    else:
        lines.append(f"  FP: {status.upper() or 'MISSING'} - {detail}  <-- NOT a pass. Findings may")
        lines.append("      exist and the CLI cannot list them; read the panel in the UI.")
    a = (data.get("dynamicChecks") or {}).get("autoReview") or {}
    o = a.get("output") or {}
    if o:
        lines.append(f"  AUTO REVIEW: status={a.get('status')} stale={a.get('stale')} "
                     f"bands[{bands}] issues={len(o.get('issues') or [])} "
                     f"scope={(o.get('effectiveScope') or {}).get('verdict')}")
        for issue in o.get("issues") or []:
            lines.append(f"    [{issue.get('severity')}] {issue.get('title') or issue.get('category')}")

    rv = runs_view(challenge)
    crit = (rv.get("criteria") or {})
    if crit:
        lines.append(f"  rollout: allPassing={crit.get('allPassing')} "
                     f"difficulty={crit.get('computedDifficulty')} rate={crit.get('observedPassRate')}")
    fresh = [run for run in (rv.get("runs") or []) if not run.get("stale")]
    if fresh:
        verdicts = collections.Counter(run.get("verdict") for run in fresh)
        lines.append(f"  fresh runs {len(fresh)}: {dict(verdicts)}")
        stats = [run.get("output") or {} for run in fresh]
        passing = [x for x, run in zip(stats, fresh) if str(run.get("verdict", "")).startswith("PASS")]
        for label, sample in (("passing", passing), ("all", stats)):
            msgs = [x.get("agentMessages") for x in sample if isinstance(x.get("agentMessages"), (int, float))]
            locs = [x.get("solutionLOC") for x in sample if isinstance(x.get("solutionLOC"), (int, float))]
            files = [x.get("filesModified") for x in sample if isinstance(x.get("filesModified"), (int, float))]
            if msgs or locs or files:
                med = lambda xs: sorted(xs)[len(xs) // 2] if xs else "-"
                lines.append(f"    long-horizon median ({label}): files={med(files)} "
                             f"messages={med(msgs)} LOC={med(locs)}")
    return lines


def gates(checks):
    lines = []
    fair = ((checks.get("verifyFairness") or {}).get("output") or {})
    if fair:
        bad = [r for r in (fair.get("requirements") or []) if str(r.get("covered")).lower() != "yes"]
        sug = fair.get("coverageSuggestions") or []
        concerns = [t for t in (fair.get("tests") or []) if t.get("concerns")]
        ok = not bad and not sug and fair.get("unfairTestCount") == 0 and not concerns
        lines.append(f"  fairness gate    {'GREEN' if ok else 'NOT GREEN'}  "
                     f"reqs={len(fair.get('requirements') or [])} not-yes={len(bad)} "
                     f"suggestions={len(sug)} unfair={fair.get('unfairTestCount')} concerns={len(concerns)}")
        for r in bad:
            lines.append(f"    PARTIAL: {r.get('requirement')}")
        for s in sug:
            lines.append(f"    SUGGESTION [{s.get('gapKind')}] {s.get('area')}: {str(s.get('suggestion'))[:300]}")
        flagged = quality_notes(fair)
        lines.append(f"    quality notes flagged: {len(flagged)} of {len(fair.get('tests') or [])} tests"
                     "  (read them all with --notes; `overall` prose is informational, it enumerates"
                     " what it CLEARED and is full of negations, so it is never scanned)")
        for name, note, marker in flagged:
            lines.append(f"    NOTE [{marker}] {name}: {note[:260]}")
    ev = ((checks.get("solutionQuality") or {}).get("output") or {}).get("evaluation") or {}
    if ev:
        cq = (ev.get("code_quality") or {}).get("score")
        sc = (ev.get("solution_comprehensiveness") or {}).get("score")
        iss = ev.get("issues") or []
        ok = cq == 3 and sc == 3 and not iss
        lines.append(f"  solution gate    {'GREEN' if ok else 'NOT GREEN'}  "
                     f"code_quality={cq} comprehensiveness={sc} issues={len(iss)}")
        for i in iss:
            lines.append(f"    ISSUE [{i.get('severity')}] {i.get('title')}")
    dq = ((checks.get("descriptionQuality") or {}).get("output") or {}).get("evaluation") or {}
    if dq:
        comments = dq.get("comments") or []
        basis = dq.get("verdictBasis") or {}
        detected = [k for k, v in (dq.get("formattingChecks") or {}).items()
                    if isinstance(v, dict) and v.get("detected")]
        blocking = [c for c in comments
                    if True
                    or str(c.get("severity", "")).lower() not in ("minor", "info")]
        waived = len(comments) - len(blocking)
        ok = (not blocking and basis.get("majors", 0) == 0
              and basis.get("unanchoredFormattingDetections", 0) == 0 and not detected)
        lines.append(f"  description gate {'GREEN' if ok else 'NOT GREEN'}  "
                     f"blocking={len(blocking)} majors={basis.get('majors')} "
                     f"minors={basis.get('minors')} unanchored={basis.get('unanchoredFormattingDetections')}"
                     + (f" waived-presentation-only={waived}" if waived else "")
                     + (f" formatting-detected={detected}" if detected else ""))
        for c in comments:
            tag = "COMMENT" if c in blocking else "COMMENT (presentation only, waived)"
            lines.append(f"    {tag}: {str(c)[:300]}")
        for k in detected:
            v = (dq.get("formattingChecks") or {}).get(k) or {}
            lines.append(f"    FORMATTING [{k}]: {str(v.get('note') or v.get('evidence'))[:220]}")

    tq = ((checks.get("taskQuality") or {}).get("output") or {}).get("evaluation") or {}
    if tq:
        ok = tq.get("fail_count") == 0 and tq.get("uncertain_count") == 0
        lines.append(f"  task gate        {'GREEN' if ok else 'NOT GREEN'}  "
                     f"pass={tq.get('pass_count')} fail={tq.get('fail_count')} uncertain={tq.get('uncertain_count')}")
    return lines


GATE_KEYS = {"fairness": "verifyFairness", "solution": "solutionQuality",
             "task": "taskQuality", "description": "descriptionQuality"}

# Phrases that read as a real criticism in a per-test qualityCheck note or in `overall`. Praise
# sentences routinely contain words like "implementation" ("discriminates bulk from per-object
# implementations") or "concern" ("no listed concern"), so only phrases that carry the criticism
# themselves belong here.
# A note is FLAGGED only when it says the test HAS a flaw. These are predicates,
# not bare nouns: "couples to" rather than "coupling", "is brittle" rather than
# "brittle". Four green gates were blocked by praise that merely NAMED a weakness
# ("avoids incidental coupling", "prevent overfitting", "minimizes implementation
# coupling; no concern"), and the vocabulary of praise is open-ended, so matching
# nouns and trying to negate them cannot be made to converge.
# A predicate right after one of these is the reviewer saying the test is NOT
# that thing: "avoids coupling to", "does not overfit", "never pins the message".
NEGATION_CUES = (
    "no ", "not ", "never ", "avoids ", "without ", "non-", "non", "isn't ",
    "hardly ", "prevent", "prevents", "prevented", "guards against",
    "guard against", "protects against", "precludes", "rules out",
    "minimizes", "minimises", "reduces", "eliminates", "defends against",
    "rather than ", "instead of ",
)


CRITICISM_PREDICATES = (
    "couples to", "coupled to", "is coupled", "overfits", "over-fits",
    "is brittle", "is fragile", "is redundant", "is tautological",
    "is weak", "weak assertion", "weakly asserts", "asserts weakly",
    "pins the message", "pins error", "exact message text",
    # "Pins the exact selector requested" is praise, so pinning something exact
    # is a flaw only when what is pinned is incidental text.
    "pins the exact message", "pins the exact error", "pins the exact text",
    "pins the exact wording", "pins the exact string", "pins the exact formatting",
    # The criticism in "A supporting shape check; the next test pins the exact
    # selector" is the shape check, not the pinning.
    "a supporting shape check", "only a shape check", "merely a shape check",
    "just a shape check", "is a shape check",
    "does not discriminate", "not discriminating", "fails to discriminate",
    "could still pass", "would still pass", "can still pass",
    "hidden setup", "depends on ordering", "ordering-dependent",
    "timing-dependent", "is flaky", "too narrow", "is unnecessary",
    # "duplicates" as a verb ("duplicates the previous test"), not the noun
    # ("a property test over duplicates and varied lengths" is praise).
    "duplicates the ", "duplicates another", "duplicates an ", "duplicates a ",
    "duplicates test", "duplicates coverage", "duplicates existing",
    "should be strengthened", "should assert",
    "does not force", "cannot detect", "would not catch",
)

# An explicit all-clear ends the question, whatever else the sentence names.
ALL_CLEAR = (
    "no concern", "not a concern", "no issue", "no concerns",
    "nothing to flag", "no coupling", "no risk",
    "no listed concern", "no listed concerns",
)


def quality_notes(out):
    """Per-test qualityCheck notes that read as criticism, not praise."""
    flagged = []
    for t in out.get("tests") or []:
        note = t.get("qualityCheck")
        if not isinstance(note, str) or not note:
            continue
        low = note.lower()
        if any(clear in low for clear in ALL_CLEAR):
            continue
        # A note opening by calling the test fair has already given its verdict.
        if low.startswith("fair") and not low[4:5].isalpha():
            continue
        hit = None
        for marker in CRITICISM_PREDICATES:
            at = low.find(marker)
            while at >= 0:
                starts = [0]
                for sep in (";", ".", ",", " but ", " though ", " although ",
                            " however ", " while ", " whereas "):
                    p = low.rfind(sep, 0, at)
                    if p >= 0:
                        starts.append(p + len(sep))
                before = low[max(starts):at]
                if any(cue in before for cue in NEGATION_CUES):
                    at = low.find(marker, at + 1)
                    continue
                hit = marker
                break
            if hit:
                break
        if hit:
            flagged.append((t.get("name"), note, hit))
    return flagged


def verdict_of(check):
    """The CLI reads output.verdict, falling back to output.evaluation.verdict."""
    out = check.get("output") or {}
    return out.get("verdict") or (out.get("evaluation") or {}).get("verdict")


def summary_of(check):
    out = check.get("output") or {}
    return (out.get("message") or out.get("summary")
            or (out.get("evaluation") or {}).get("summary") or "")


# Any non-empty list under one of these names is an ADVISORY - a comment, a finding, a suggestion -
# and stops the chain no matter how minor it is called. Data-bearing lists (requirements, tests,
# criteria, coveringTests) are deliberately NOT here: they are content, not criticism.
ADVISORY_LISTS = ("comments", "issues", "suggestions", "coveragesuggestions", "warnings",
                  "advisories", "recommendations", "blockers", "findings", "concerns")

# Any of these counters above zero is a defect, INCLUDING the ones the platform calls "minor".
ADVISORY_COUNTERS = ("majors", "minors", "unanchoredformattingdetections", "fail_count",
                     "uncertain_count", "unfairtestcount", "unfair_test_count")


def advisories(check):
    """Every comment / finding / minor anywhere in a check's payload.

    Hand-coded rubrics cover the four graded checks, but a check can carry an advisory under a key
    nobody anticipated. This walks the whole payload so "PASS with a minor" can never slip through
    on any check, present or future.
    """
    found = []

    def walk(node, path=""):
        if isinstance(node, dict):
            for k, v in node.items():
                kp = f"{path}.{k}" if path else k
                low = k.lower()
                if low in ADVISORY_LISTS and isinstance(v, list) and v:
                    for item in v:
                        label = item if isinstance(item, str) else (
                            (item.get("title") or item.get("area") or item.get("requirement")
                             or item.get("detail") or str(item)) if isinstance(item, dict) else str(item))
                        found.append((kp, str(label)[:150]))
                elif low in ADVISORY_COUNTERS and isinstance(v, (int, float)) and v > 0:
                    found.append((kp, f"{v} (a minor still counts)"))
                else:
                    walk(v, kp)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(check.get("output") or {})
    return found


def check_ok(checks, key):
    """Green = completed, fresh, verdict PASS, and the rubric bar for the three graded checks.

    Used to STOP the chain after EVERY stage. A stage that is not green must not be followed by
    another trigger: the rest of the order would be paid for against a bundle that is already known
    to need an edit.
    """
    v = checks.get(key) or {}
    if v.get("status") != "completed" or v.get("stale") is not False:
        return False, f"status={v.get('status')} stale={v.get('stale')}"
    verdict = verdict_of(v)
    if verdict is not None and str(verdict).upper() not in ("PASS", "PASSED", "OK"):
        return False, f"verdict={verdict}: {str(summary_of(v))[:220]}"
    for which, mapped in GATE_KEYS.items():
        if mapped == key:
            if not gate_ok(checks, which):
                return False, f"{which} rubric bar not met"
    open_items = advisories(v)
    if open_items:
        first = open_items[0]
        return False, (f"{len(open_items)} open advisory/advisories - "
                       f"{first[0]}: {first[1]}")
    return True, str(summary_of(v))[:160] or "PASS"


def gate_ok(checks, which):
    """True when the named gate is green AND its result is fresh."""
    key = GATE_KEYS[which]
    v = checks.get(key) or {}
    if v.get("status") != "completed" or v.get("stale") is not False:
        return False
    out = v.get("output") or {}
    if which == "fairness":
        bad = [r for r in (out.get("requirements") or []) if str(r.get("covered")).lower() != "yes"]
        # A bare `concerns` tag is DESCRIPTIVE (it records that a test inspects
        # metamodel metadata). What blocks is the payload's own verdict: a test
        # counted unfair, a requirement not covered, an open coverage
        # suggestion, or a qualityCheck note that faults the test. See this
        # module's fairness note; the tags are still printed as advisories.
        return (not bad and not (out.get("coverageSuggestions") or [])
                and out.get("unfairTestCount") == 0
                and not quality_notes(out))
    ev = out.get("evaluation") or {}
    if which == "solution":
        return ((ev.get("code_quality") or {}).get("score") == 3
                and (ev.get("solution_comprehensiveness") or {}).get("score") == 3
                and not (ev.get("issues") or []))
    if which == "description":
        basis = ev.get("verdictBasis") or {}
        formatting = ev.get("formattingChecks") or {}
        # EVERY comment blocks. The bar is `comments` EMPTY with majors and minors
        # both 0 - there is no presentationOnly exemption. A note that the prose is
        # hard to parse is a note that a solver may misread the requirement, which
        # is the failure mode this gate exists to catch.
        return (not (ev.get("comments") or [])
                and basis.get("majors", 0) == 0
                and basis.get("minors", 0) == 0
                and basis.get("unanchoredFormattingDetections", 0) == 0
                and not [k for k, v in formatting.items()
                         if isinstance(v, dict) and v.get("detected")])
    return ev.get("fail_count") == 0 and ev.get("uncertain_count") == 0


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    challenge = sys.argv[1]
    stale_only = "--stale-only" in sys.argv
    try:
        checks = view(challenge).get("dynamicChecks") or {}
    except StateUnreadable as error:
        print("STATE UNREADABLE after 3 attempts - this is NOT a failed check.")
        print(f"  {str(error)[:200]}")
        print("  Check the network and `olympus auth status`, then retry. Nothing was spent.")
        return 5
    if "--gate-all" in sys.argv:
        wanted = sys.argv[sys.argv.index("--gate-all") + 1].split(",")
        bad = []
        for key in [k for k in wanted if k]:
            ok, why = check_ok(checks, key)
            print(f"  {key:20} {'GREEN' if ok else 'NOT GREEN'}  {why[:80]}")
            if not ok:
                bad.append(key)
        if bad:
            print(f"NOT GREEN: {', '.join(bad)}")
            return 3
        print(f"all {len(wanted)} verified green")
        return 0
    if "--gate-check" in sys.argv:
        key = sys.argv[sys.argv.index("--gate-check") + 1]
        v = checks.get(key) or {}
        if v.get("status") in ("running", "pending"):
            print(f"{key}: STILL {str(v.get('status')).upper()} - not finished, so there is nothing to")
            print("  judge and nothing to fix. WAIT. Do NOT trigger it again - a second trigger is a")
            print("  second paid run.")
            return 6
        ok, why = check_ok(checks, key)
        print(f"{key}: {'GREEN' if ok else 'NOT GREEN'} - {why}")
        if not ok:
            for where, what in advisories(checks.get(key) or {}):
                print(f"    ADVISORY {where}: {what}")
            for line in gates(checks):
                print(line)
        return 0 if ok else 3
    for flag, which in (("--gate-fairness", "fairness"), ("--gate-solution", "solution"),
                        ("--gate-task", "task"), ("--gate-description", "description")):
        if flag in sys.argv:
            ok = gate_ok(checks, which)
            print("\n".join(gates(checks)))
            print(f"\n{which} gate: {'GREEN' if ok else 'NOT GREEN'}")
            return 0 if ok else 3
    if "--gate-band" in sys.argv:
        log = None
        if "--replay-log" in sys.argv:
            log = sys.argv[sys.argv.index("--replay-log") + 1]
        verdict, detail = band_state(challenge, log)
        print(f"band: {verdict} - {detail}")
        if verdict == "unsolvable":
            print("RECOVER FIRST: remove a hard FEATURE (description, then that feature's tests only,")
            print("then the solution), re-price by replay, until the rate is back to about 30%.")
            print("  /olympus-pipeline <id> recover")
            return 3
        if verdict == "too_easy":
            print("TUNE FIRST: fix every false positive, re-price, then resolve judge dissents one at")
            print("a time until the rate is in band while a passer survives.")
            print("  /olympus-pipeline <id> tune")
            return 4
        return 0
    if "--fp" in sys.argv:
        status, detail = fp_state(challenge, checks)
        print(f"FP roll-up status: {status.upper() or 'MISSING'} - {detail}")
        if status == "pass":
            print("  The panel found no false positive. The panel NOTES are still not in any CLI")
            print("  payload; read them in the UI if you need the reasoning.")
            return 0
        print("  FINDINGS MAY EXIST AND THE CLI CANNOT ENUMERATE THEM.")
        print("  'No false positives' is the criterion's NAME, not a verdict - the verdict is the")
        print("  status above. Anything other than pass means open the UI and read the FP panel")
        print("  before concluding anything. Do NOT report 'no false positives' from CLI data.")
        return 3
    if "--readiness" in sys.argv:
        for line in readiness_report(challenge, view(challenge)):
            print(line)
        return 0
    if "--notes" in sys.argv:
        fair = ((checks.get("verifyFairness") or {}).get("output") or {})
        print("overall:" + chr(10) + "  " + str(fair.get("overall") or "(none)"))
        print(chr(10) + "per-test qualityCheck notes:")
        for t in fair.get("tests") or []:
            print(f"  {t.get('name')}")
            print(f"    fairness={t.get('fairness')} | {str(t.get('qualityCheck'))[:400]}")
        return 0
    if "--status" in sys.argv:
        key = sys.argv[sys.argv.index("--status") + 1]
        v = checks.get(key) or {}
        # Staleness belongs in this line. Without it a caller cannot tell a
        # LEFTOVER "completed" from a fresh one, and a trigger that has not
        # started yet reads as a finished run - which silently walks a chain
        # past a check it never actually re-ran.
        print(v.get("status"), f"stale={v.get('stale')}")
        return 0
    stale = []
    rows = []
    for key in ORDER:
        v = checks.get(key) or {}
        status = v.get("status")
        if status in ("running", "pending"):
            verdict = "IN FLIGHT - do not trigger"
        elif status == "completed" and v.get("stale") is False:
            verdict = "fresh - SKIP"
        elif status == "completed":
            verdict = "stale - re-run"
            stale.append(key)
        else:
            verdict = "never run - run"
            stale.append(key)
        rows.append(f"  {key:20} {str(status):10} stale={str(v.get('stale')):6} {verdict}")
    if not stale_only:
        print("checks")
        print("\n".join(rows))
        print("\ngates")
        print("\n".join(gates(checks)) or "  (no results yet)")
    print("\nrerun, in order: " + (" ".join(stale) if stale else "(nothing stale)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
