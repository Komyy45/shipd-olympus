"""One-page status report for a submission: artifacts, gates, rollout, and what is still open.

Usage:
    python scripts/pipeline/report.py <challenge-id> [<problem-dir>]

Reads only - triggers nothing, spends nothing. Everything it prints comes from `checks view --json`,
`runs view --json` and the local files, so it is safe to run at any point and is the right thing to
paste into feedback.md after a round.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import state as st  # noqa: E402


def ascii(text):
    return str(text).encode("ascii", "replace").decode()


def md5(path):
    try:
        return hashlib.md5(io.open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest()[:8]
    except OSError:
        return "missing"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    challenge = sys.argv[1]
    folder = sys.argv[2] if len(sys.argv) > 2 else None

    data = st.view(challenge)
    checks = data.get("dynamicChecks") or {}
    rv = st.runs_view(challenge)

    print("=" * 78)
    print(f"SUBMISSION REPORT  {challenge}")
    print("=" * 78)

    if folder:
        print("\nARTIFACTS")
        for name in ("meta.md", "test.patch", "solution.patch", "Dockerfile", "BASE_COMMIT.txt"):
            path = os.path.join(folder, name)
            extra = ""
            if name == "test.patch" and os.path.exists(path):
                text = io.open(path, encoding="utf-8", errors="replace").read()
                extra = f"  {text.count('+    def test_')} tests"
            if name == "BASE_COMMIT.txt" and os.path.exists(path):
                extra = "  " + io.open(path, encoding="utf-8").read().strip()[:12]
            print(f"  {name:16} md5 {md5(path)}{extra}")

    print("\nQUALITY CHECKS (bar = verdict PASS plus the rubric, not the verdict alone)")
    for key in st.ORDER:
        v = checks.get(key) or {}
        ok, why = st.check_ok(checks, key)
        flag = "GREEN" if ok else "NOT GREEN"
        print(f"  {key:20} {flag:10} {ascii(why)[:82]}")

    print("\nGATE DETAIL")
    for line in st.gates(checks):
        print(ascii(line))

    print("\nREADINESS")
    r = data.get("readiness") or {}
    print(f"  canSubmit={r.get('canSubmit')} withoutBypass={r.get('canSubmitWithoutBypass')}")
    for c in r.get("criteria", []):
        stale = "" if c.get("stale") is None else f" stale={c.get('stale')}"
        print(f"  [{str(c.get('status')):5}] {str(c.get('label')):26}{stale} {ascii(c.get('detail'))[:60]}")

    status, detail = st.fp_state(challenge, data)
    print("\nFALSE POSITIVES")
    print(f"  roll-up status: {status.upper()} - {ascii(detail)}")
    if status != "pass":
        print("  NOT a pass. The CLI carries no per-run FP data, no panel notes and no dissents;")
        print("  read the panel in the UI before concluding anything about false positives.")

    a = checks.get("autoReview") or {}
    o = a.get("output") or {}
    if o:
        bands = ", ".join(f"{k}={(o.get(k) or {}).get('band')}"
                          for k in ("description", "tests", "solution") if isinstance(o.get(k), dict))
        print("\nAUTO REVIEW")
        print(f"  stale={a.get('stale')} bands[{bands}] issues={len(o.get('issues') or [])} "
              f"scope={(o.get('effectiveScope') or {}).get('verdict')}")
        for issue in o.get("issues") or []:
            print(f"    [{issue.get('severity')}] {ascii(issue.get('title') or issue.get('category'))}")

    verdict, band_detail = st.band_state(challenge)
    print("\nROLLOUT")
    print(f"  band: {verdict} - {ascii(band_detail)}")
    fresh = [run for run in (rv.get("runs") or []) if not run.get("stale")]
    if fresh:
        print(f"  {'run':22} {'verdict':26} msgs files LOC")
        for run in sorted(fresh, key=lambda x: str(x.get("label"))):
            out = run.get("output") or {}
            print(f"  {ascii(run.get('label'))[:22]:22} {str(run.get('verdict')):26} "
                  f"{str(out.get('agentMessages') or '-'):>4} "
                  f"{str(out.get('filesModified') or '-'):>5} {str(out.get('solutionLOC') or '-'):>4}")

    print("\nOPEN ITEMS")
    open_items = []
    for key in st.ORDER:
        ok, why = st.check_ok(checks, key)
        if not ok:
            open_items.append(f"{key}: {ascii(why)[:70]}")
    if status != "pass":
        open_items.append(f"false positives: roll-up is {status.upper()} - read the panel in the UI")
    for c in r.get("criteria", []):
        if str(c.get("status")) not in ("pass", "None"):
            open_items.append(f"{c.get('label')}: {c.get('status')} - {ascii(c.get('detail'))[:50]}")
    if verdict in ("unsolvable", "too_easy"):
        open_items.append(f"band is {verdict} - "
                          + ("recover by removing a feature" if verdict == "unsolvable" else "tune"))
    if not open_items:
        print("  none - every check green, every readiness row passing")
    for item in dict.fromkeys(open_items):
        print(f"  - {item}")
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
