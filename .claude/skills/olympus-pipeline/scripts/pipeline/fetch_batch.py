"""Rebuild the agent batch locally, without the UI zip download.

Usage:
    python scripts/pipeline/fetch_batch.py <challenge-id> <problem-dir> [--all] [--stale]

Writes <problem-dir>/agent-runs/<label>/ per run, in the same layout the zip uses, so replay.sh and
analyze_batch.py work against it unchanged.

There is no "download the whole batch" command in the CLI - artifacts are fetched one run and one key
at a time - so this loops them. Measured on a live challenge:

    solutionPatch   works      testLog   works
    trajectory      works      workspaceDiff works
    evaluation      SERVER ERROR

Because the `evaluation` artifact is broken, the verdict data is synthesized into run.json from
`runs view --json`, which carries verdict, summary, agentMessages, filesModified and solutionLOC per
run. That is enough for analyze_batch.py and for the long-horizon numbers; the full per-judge
evaluation and the FP panel notes are NOT available from the CLI at all - those come from the UI.

By default only the non-stale runs (the current version) are fetched, and only the two artifacts the
replay needs. --all adds trajectory and workspaceDiff, --stale includes older runs.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys

LIGHT_KEYS = ("solutionPatch", "testLog")
HEAVY_KEYS = ("trajectory", "workspaceDiff")
FILENAMES = {"solutionPatch": "solution-patch.patch", "testLog": "test-log.txt",
             "trajectory": "trajectory.json", "workspaceDiff": "workspace-diff.patch"}


def olympus_bin():
    for name in ("olympus", "olympus.cmd", "olympus.ps1"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("olympus CLI not on PATH; npm i -g @shipd-ai/olympus-cli")


def run_cli(args):
    return subprocess.run([olympus_bin()] + args, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def safe(label, fallback):
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(label or "")).strip("_")
    return cleaned or fallback


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    challenge, folder = sys.argv[1], sys.argv[2]
    keys = LIGHT_KEYS + (HEAVY_KEYS if "--all" in sys.argv else ())
    include_stale = "--stale" in sys.argv

    out = run_cli(["runs", "view", challenge, "--json"])
    try:
        data = json.loads(out.stdout)
    except (ValueError, TypeError):
        print((out.stdout or out.stderr or "")[:300])
        return 2
    runs = [r for r in (data.get("runs") or []) if include_stale or not r.get("stale")]
    if not runs:
        print("no runs to fetch (every run is stale; pass --stale to include them)")
        return 2

    root = os.path.join(folder, "agent-runs")
    os.makedirs(root, exist_ok=True)
    print(f"{len(runs)} run(s) -> {root}   keys: {', '.join(keys)}")
    written = failed = 0
    for index, run in enumerate(runs, 1):
        # Labels COLLIDE across batches: two rollouts on the same version both contain "Nova #1".
        # Naming folders by label alone silently overwrites runs (measured: 10 runs -> 6 folders),
        # which then under-counts the replay and reports the wrong rate. The run id makes it unique.
        label = safe(run.get("label"), f"run{index}") + "_" + str(run.get("id") or index)[:8]
        target = os.path.join(root, label)
        os.makedirs(target, exist_ok=True)
        output = run.get("output") or {}
        record = {
            "id": run.get("id"),
            "label": run.get("label"),
            "verdict": run.get("verdict"),
            "batchTag": run.get("batchTag"),
            "stale": run.get("stale"),
            "taskAgent": run.get("taskAgentCodename"),
            "evalAgent": run.get("evalAgentCodename"),
            "summary": output.get("summary"),
            "agentMessages": output.get("agentMessages"),
            "filesModified": output.get("filesModified"),
            "solutionLOC": output.get("solutionLOC"),
            "baselinePassed": output.get("baselinePassed"),
            "newTestsPassed": output.get("newTestsPassed"),
            "environmentBlocker": output.get("environmentBlocker"),
            "_note": "synthesized from runs view; the `evaluation` artifact endpoint returns a "
                     "server error, and FP panel notes are not available from the CLI at all",
        }
        with open(os.path.join(target, "run.json"), "w", encoding="utf-8", newline="\n") as handle:
            json.dump(record, handle, indent=2)

        line = f"  {label:22} {str(run.get('verdict')):26}"
        for key in keys:
            body = ""
            for _attempt in range(3):
                got = run_cli(["runs", "artifact", challenge, run.get("id"), "--key", key])
                body = got.stdout or ""
                if body.strip() and not body.lstrip().startswith(("Error:", "ConvexError")):
                    break
                body = ""
            if not body:
                line += f" {key}:FAIL"
                failed += 1
                continue
            path = os.path.join(target, FILENAMES.get(key, key))
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(body)
            line += f" {key}:{len(body) // 1024}k"
            written += 1
        print(line)

    print(f"\n{written} artifact(s) written, {failed} failed")
    print("Next: REPLAY_LOG=/tmp/replay.log scripts/pipeline/replay.sh "
          f"{folder} <clean-clone-dir>")
    return 0 if written else 1


if __name__ == "__main__":
    raise SystemExit(main())
