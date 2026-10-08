"""Find the CHEAPEST feature removals that lift a 0% batch into the target solvability band.

Usage:
    REPLAY_LOG=/tmp/replay.log scripts/pipeline/replay.sh <problem-dir> <clone>
    python scripts/pipeline/solvability.py /tmp/replay.log [--features features.json]
                                           [--target 30] [--ceiling 40]

A run passes iff it fails nothing outside the set of removed features, so the whole search is
computable from one replay log with no agent spend. The script reports, for every candidate set of
features, the rate it would produce, and names the SMALLEST set that reaches the target without
crossing the ceiling.

It only tells you WHICH features to remove. Removing one is still the three-step job, in order:
DESCRIPTION first (take the promise out of the prose), TESTS second (only that feature's tests,
never another feature's), SOLUTION last (so the reference holds nothing undescribed and untested).
Re-replay after each removal rather than trusting the projection: these numbers are an UPPER bound,
because deleting a feature's tests frees exactly this much while merely rewording never frees more.

--features takes a JSON object mapping test name -> feature label. Without it, tests are grouped by
their leading tokens, which is a starting point for writing the real map, not a substitute for it.
"""

from __future__ import annotations

import argparse
import collections
import itertools
import json
import re
import sys


def parse_log(path):
    """Read the canonical RESULT lines that replay.sh appends when REPLAY_LOG is set."""
    runs = {}
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.startswith("RESULT|"):
                continue
            parts = line.rstrip("\n").split("|")
            if len(parts) < 4:
                continue
            _tag, name, _verdict, failing = parts[0], parts[1], parts[2], parts[3]
            runs[name] = set(t for t in failing.split() if t)
    return runs


def guess_feature(test, depth=3):
    return " ".join(re.sub(r"^test_", "", test).split("_")[:depth])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log", help="replay log written with REPLAY_LOG=...")
    parser.add_argument("--features", help="JSON map of test name -> feature label")
    parser.add_argument("--target", type=int, default=30, help="target pass rate percent (default 30)")
    parser.add_argument("--ceiling", type=int, default=40, help="reject-above rate percent (default 40)")
    parser.add_argument("--depth", type=int, default=3, help="tokens to group on without a map")
    parser.add_argument("--max-set", type=int, default=3, help="largest removal set to search")
    parser.add_argument("--protect", action="append", default=[],
                        help="substring of a feature or test that must NOT be removed; repeatable")
    args = parser.parse_args()

    runs = parse_log(args.log)
    if not runs:
        print(f"no RESULT lines in {args.log}; run replay.sh with REPLAY_LOG set")
        return 2
    mapping = {}
    if args.features:
        with open(args.features, encoding="utf-8") as handle:
            mapping = json.load(handle)

    def feature_of(test):
        return mapping.get(test) or guess_feature(test, args.depth)

    print("=" * 78)
    print("REMOVING TESTS ALONE IS NOT A VALID FIX. It is not a lighter version of removing a")
    print("feature - it is a different, invalid thing. A deleted test leaves its requirement")
    print("PROMISED IN THE DESCRIPTION AND UNENFORCED, which is missed coverage, and the next FP")
    print("panel finds the agent that passed while violating it. What this script reports is which")
    print("FEATURES to remove: description first, then that feature's tests, then its implementation.")
    print("=" * 78)

    total = len(runs)
    passers = [r for r, f in runs.items() if not f]
    rate = 100 * len(passers) // total
    print(f"runs {total} | passing {len(passers)} = {rate}% "
          f"| target {args.target}% | ceiling {args.ceiling}%")
    if passers:
        print("  current passers: " + ", ".join(sorted(passers)))
    if rate >= args.target:
        print("\nAlready at or above the target. Do not remove anything - run the pipeline.")
        return 0

    tests_by_feature = collections.defaultdict(set)
    runs_blocked = collections.Counter()
    for run, failing in runs.items():
        for test in failing:
            tests_by_feature[feature_of(test)].add(test)
            runs_blocked[feature_of(test)] += 1
    features = sorted(tests_by_feature, key=lambda f: -runs_blocked[f])
    protected = [f for f in features
                 if any(p.lower() in f.lower() for p in args.protect)
                 or any(p.lower() in t.lower() for p in args.protect for t in tests_by_feature[f])]
    if protected:
        print("\nPROTECTED, excluded from every candidate set:")
        for f in protected:
            print(f"  {f}")
        features = [f for f in features if f not in protected]

    if not mapping:
        print("\n!! NO FEATURE MAP GIVEN. The grouping below is PROVISIONAL, derived from test-name")
        print("!! tokens, so most 'features' are a SINGLE TEST - and a single test is a test, not")
        print("!! a feature. Removing one is the rate-chasing deletion that leaves a promise")
        print("!! unenforced. Write --features map.json (test name -> the FEATURE it belongs to,")
        print("!! named after the description sentence that promises it) before removing anything.")

    print(f"\nfeatures blocking runs ({len(features)})")
    for feature in features:
        print(f"  {runs_blocked[feature]:>3} run-blocks  {feature:42} "
              f"{len(tests_by_feature[feature])} test(s)")

    def rate_if(removed):
        forgiven = set()
        for feature in removed:
            forgiven |= tests_by_feature[feature]
        freed = [r for r, f in runs.items() if not (f - forgiven)]
        return 100 * len(freed) // total, freed

    print("\nsmallest removal sets that reach the target")
    found = []
    for size in range(1, min(args.max_set, len(features)) + 1):
        for combo in itertools.combinations(features, size):
            pct, freed = rate_if(combo)
            if pct >= args.target:
                found.append((size, pct, combo, freed))
        if found:
            break
    if not found:
        print(f"  none within {args.max_set} features. Widen with --max-set, or the batch needs a")
        print("  deeper redesign than feature removal can reach.")
        return 3

    found.sort(key=lambda item: (item[1] > args.ceiling, item[0], -item[1]))
    for size, pct, combo, freed in found[:8]:
        flag = "  OVER THE CEILING" if pct > args.ceiling else ""
        print(f"  {pct:>3}%  remove {size}: {', '.join(combo)}{flag}")
        print(f"        frees: {', '.join(sorted(freed))}")
    best = found[0]
    print(f"\nRECOMMENDED: remove {', '.join(best[2])} -> {best[1]}%")
    print("Tests that would come out with it:")
    for feature in best[2]:
        for test in sorted(tests_by_feature[feature]):
            print(f"  {feature}: {test}")
    print("\nBefore removing any of them:")
    print("  1. confirm the DESCRIPTION promises that feature and take the promise out FIRST - a")
    print("     removal justified against the wrong sentence breaks a described behaviour;")
    print("  2. confirm every listed test belongs to THAT feature and no other, and is not the")
    print("     sole cover of another requirement (requirements[].coveringTests);")
    print("  3. remove the implementation LAST, then re-replay - these rates are an upper bound.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
