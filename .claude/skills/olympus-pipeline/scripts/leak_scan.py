"""Scan a submission for platform-content leakage.

Usage:
    python scripts/leak_scan.py <problem-dir>
    python scripts/leak_scan.py meta.md test.patch solution.patch

Leakage is any word that exists only in the authoring workflow: the quest's own vocabulary,
the grading vocabulary, and the names of authoring artifacts. It gets a submission scored 0/3
on tests no matter how good the tests are, and it leaks through IDENTIFIERS as readily as
through prose, so a variable named `challenge_rows` is as fatal as a comment about the grader.

Patches are scanned on ADDED lines only. Everything else is scanned whole. Exit code is 1 when
anything is found, so a patch generator can refuse to write.
"""

from __future__ import annotations

import os
import re
import sys

QUEST = ["olympus", "quest", "challenge", "shipd", "datacurve", "prestige",
         "mars tier", "diamond tier", "rollout"]
GRADING = ["platform", "evaluator", "grader", "graded", "grading", "hidden test", "hidden suite",
           "assessment", "auto review", "autoreview", "rubric", "false positive check",
           "pass rate", "solver agent"]
ARTIFACTS = ["test.patch", "solution.patch", "base commit", "base_commit", "base repository",
             "solution applied", "reference solution", "meta.md", "f2p", "p2p"]
TERMS = QUEST + GRADING + ARTIFACTS

# Legitimate uses that are not leakage. Checked against the whole line.
ALLOW = [
    r"sys\.platform", r"import\s+platform", r"platform\.(system|machine|python_version|node)",
    r"--platform[=\s]", r"process\.platform", r"std::env::consts::OS",
    r"cross-platform", r"platform-specific", r"platform-dependent",
    # The base image name is mandated by the platform, so the Dockerfile FROM line is exempt.
    r"olympus-base-(python|typescript|go|rust|cpp|jvm)",
]

SCAN_WHOLE = (".md", ".sh", "Dockerfile", ".txt")


def lines_of(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        raw = handle.read().splitlines()
    if path.endswith(".patch"):
        return [(n, line[1:]) for n, line in enumerate(raw, 1)
                if line.startswith("+") and not line.startswith("+++")]
    return list(enumerate(raw, 1))


def allowed(line):
    return any(re.search(pattern, line, re.I) for pattern in ALLOW)


def scan(path):
    hits = []
    for number, line in lines_of(path):
        if allowed(line):
            continue
        lowered = line.lower()
        for term in TERMS:
            if term in lowered:
                hits.append((number, term, line.strip()[:100]))
    return hits


def targets(argument):
    if os.path.isdir(argument):
        found = []
        for name in ("meta.md", "test.patch", "solution.patch", "Dockerfile", "test.sh"):
            path = os.path.join(argument, name)
            if os.path.exists(path):
                found.append(path)
        return found
    return [argument]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    paths = [path for argument in sys.argv[1:] for path in targets(argument)]
    if not paths:
        print("nothing to scan")
        return 2
    total = 0
    for path in paths:
        hits = scan(path)
        status = f"{len(hits)} hit(s)" if hits else "clean"
        print(f"{os.path.basename(path):<18} {status}")
        for number, term, text in hits:
            print(f"  {path}:{number}  [{term}]  {text}")
        total += len(hits)
    print()
    if total:
        print(f"LEAK  {total} occurrence(s). Rename or reword every one; identifiers count.")
        return 1
    print("CLEAN  no quest, grading or authoring-artifact vocabulary in the shipped artifacts.")
    print("Tracking files (feedback.md, eval-results.md, DESIGN.md) are NOT shipped and not scanned.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
