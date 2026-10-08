"""Diagnose a rollout batch: verdicts, surface kill counts, message counts, and cut pricing.

Usage:
    python scripts/analyze_batch.py <batch-dir>
    python scripts/analyze_batch.py <batch-dir> --surfaces surfaces.json

<batch-dir> holds one subdirectory per run, as produced either by the platform's zip download or
by `olympus runs artifact <id> <run> <key>` for the keys evaluation, trajectory, testLog,
solutionPatch and workspaceDiff.

The two readings that matter, in order:

1. SURFACE kill counts. Group failing test names by the REQUIREMENT they test and count the RUNS
   each surface killed. A batch can show no single test failing everywhere and still be dying of one
   unstated requirement, because each run trips a different test of the same family.
2. Cut pricing. A run passes iff it failed nothing outside the set you forgive, so the whole bracket
   is computable from the stored JUnit with no rebuild and no agent spend. Forgiving a surface by
   DELETING its tests gives exactly the printed number; naming it in the description gives at most
   that, since the agent still has to implement it.

Pass --surfaces with a JSON object mapping test name to surface label. Without it, names are grouped
by their leading tokens as a first guess, which is a starting point for writing the real map.
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import xml.etree.ElementTree as ET

MESSAGE_FLOOR = 40


def find(run, *names):
    for name in names:
        hits = sorted(glob.glob(os.path.join(run, name)))
        if hits:
            return hits[0]
    return None


def read_verdict(run):
    path = find(run, "eval-result.json", "evaluation.json", "evaluation")
    if not path:
        return "?", None
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return "?", None
    assessment = data.get("problem_assessment") or {}
    flags = []
    if assessment.get("description_clear") is False:
        flags.append("description_clear=false")
    if assessment.get("tests_deterministic") is False:
        flags.append("tests_deterministic=false")
    if data.get("agent_blame_unfair"):
        flags.append("agent_blame_unfair")
    return data.get("verdict", "?"), (", ".join(flags) or None)


def read_failures(run):
    path = find(run, "junit-new.xml", "*new*.xml", "junit*.xml")
    if not path:
        return None, None
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return None, None
    cases = list(root.iter("testcase"))
    failed = {case.get("name") for case in cases
              if case.find("failure") is not None or case.find("error") is not None}
    return failed, len(cases)


def read_messages(run):
    path = find(run, "trajectory.json", "trajectory")
    if not path:
        return None
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    if isinstance(data, list):
        return len(data)
    metrics = data.get("final_metrics") or {}
    if isinstance(metrics.get("total_steps"), int):
        return metrics["total_steps"]
    for key in ("messages", "steps", "turns", "events"):
        value = data.get(key)
        if isinstance(value, list):
            return len(value)
    return None


def carries_a_solve(run):
    """True when the trajectory is the SOLVER's, not the evaluator's.

    A bundle exported for an evaluated run often ships the EVALUATION trajectory instead: a
    handful of system/user/agent steps carrying the grading prompt and verdict. Counting those
    as solver messages reports 4 steps for every run and fails the long-horizon floor falsely.
    A real solve has many steps and tool activity.
    """
    path = find(run, "trajectory.json", "trajectory")
    if not path:
        return False
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return False
    steps = data.get("steps") if isinstance(data, dict) else data
    if not isinstance(steps, list):
        return False
    sources = {str(step.get("source", "")).lower() for step in steps if isinstance(step, dict)}
    return len(steps) > 10 or any("tool" in source for source in sources)


def is_reeval(run):
    """A re-evaluation replays grading over an existing solve, so it carries no solver steps.

    Its trajectory reports a handful of steps no matter how long the original solve ran, and
    reading that as a message count produces a false long-horizon failure on every run.
    """
    path = find(run, "run.txt")
    if not path:
        return False
    with open(path, encoding="utf-8", errors="replace") as handle:
        return "re-eval" in handle.read().lower()


def guess_surface(name, depth=3):
    parts = re.sub(r"^test_", "", name).split("_")
    return " ".join(parts[:depth])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("batch", help="directory holding one subdirectory per run")
    parser.add_argument("--surfaces", help="JSON map of test name -> surface label")
    parser.add_argument("--depth", type=int, default=3,
                        help="tokens to group on when no surface map is given")
    args = parser.parse_args()

    runs = sorted(path for path in glob.glob(os.path.join(args.batch, "*")) if os.path.isdir(path))
    runs = [run for run in runs if find(run, "junit-new.xml", "*new*.xml", "junit*.xml")]
    if not runs:
        print(f"no runs with a JUnit report under {args.batch}")
        return 2

    mapping = {}
    if args.surfaces:
        with open(args.surfaces, encoding="utf-8") as handle:
            mapping = json.load(handle)

    fails, flagged, reevals = {}, [], 0
    print("runs")
    for run in runs:
        verdict, flags = read_verdict(run)
        failed, total = read_failures(run)
        messages = read_messages(run)
        fails[run] = failed
        name = os.path.basename(run)
        shown = f"{total - len(failed)}/{total} passed" if total else "no cases"
        solve = carries_a_solve(run)
        reeval = is_reeval(run)
        if not solve:
            msg = "re-eval, no solve" if reeval else "eval trajectory only"
        else:
            msg = f"{messages} steps" if messages else "steps ?"
        print(f"  {name:22} {verdict:26} {shown:16} {msg}")
        if flags:
            flagged.append((name, flags))
        if messages and solve and messages < MESSAGE_FLOOR:
            flagged.append((name, f"{messages} solver steps, under the {MESSAGE_FLOOR} floor"))
        reevals += 0 if solve else 1

    passers = [r for r in runs if not fails[r]]
    rate_pct = 100 * len(passers) // len(runs)
    band = "in band" if 0 < rate_pct <= 40 else ("UNSOLVABLE" if rate_pct == 0 else "TOO EASY")
    print(f"\nrate {len(passers)}/{len(runs)} = {rate_pct}%  ({band} vs the 40% HARD ceiling)")
    if reevals:
        print(f"{reevals} of {len(runs)} runs ship no solver trajectory (re-eval, or the")
        print("evaluation trajectory only), so the long-horizon message floor is NOT measurable")
        print("here. Read it from the platform run view or `olympus runs view <id> --json`.")

    if flagged:
        print("\nflags that outrank every number below (fix these first)")
        for name, flags in flagged:
            print(f"  {name}: {flags}")

    surf = collections.defaultdict(set)
    for run in runs:
        for name in fails[run]:
            surf[mapping.get(name, guess_surface(name, args.depth))].add(run)
    print(f"\nSURFACE kill counts ({'from --surfaces' if mapping else f'guessed on {args.depth} tokens'})")
    ordered = sorted(surf.items(), key=lambda item: -len(item[1]))
    for label, killed in ordered:
        mark = "  <-- universal miss" if len(killed) == len(runs) else ""
        print(f"  {len(killed)}/{len(runs)}  {label}{mark}")

    print("\ncut pricing, cumulative, cheapest surface first (UPPER bound per cut)")
    forgiven, tests_by_surface = set(), collections.defaultdict(set)
    for run in runs:
        for name in fails[run]:
            tests_by_surface[mapping.get(name, guess_surface(name, args.depth))].add(name)
    print(f"  {len(passers)}/{len(runs)} ({100 * len(passers) // len(runs):>3}%)  as shipped")
    for label, _ in ordered:
        forgiven |= tests_by_surface[label]
        kept = [r for r in runs if not (fails[r] - forgiven)]
        rate = 100 * len(kept) // len(runs)
        note = "  OVER a 40% ceiling" if rate > 40 else ""
        print(f"  {len(kept)}/{len(runs)} ({rate:>3}%)  + {label}{note}")

    print("\nA universal-miss surface whose requirement is NOT stated in the description is the")
    print("0%-trap: name that ONE surface in the description (a fairness clarification, never an")
    print("easing) and stop. Stated requirements that each kill one run are calibration, keep them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
