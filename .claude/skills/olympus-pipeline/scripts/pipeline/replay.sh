#!/bin/sh
# Price the CURRENT suite against every stored agent patch. No agent spend, fully deterministic.
#
#   scripts/pipeline/replay.sh <problem-dir> <clean-clone-dir>
#   REPLAY_LOG=/tmp/replay.log scripts/pipeline/replay.sh <problem-dir> <clean-clone-dir>
#
# With REPLAY_LOG set it also appends one canonical line per run,
#   RESULT|<run>|pass|fail|<failing test names>
# which scripts/pipeline/solvability.py consumes to search for the cheapest feature removals.
#
# <clean-clone-dir> is a clone of the target repo checked out at BASE_COMMIT with nothing applied.
# For each run under <problem-dir>/agent-runs/, the run's solution-patch is applied on a clean tree,
# then the CURRENT test.patch, then the new tests are run. Prints per-run failures and the rate.
#
# Use it before accepting any coverage suggestion and before removing anything: a suggestion that
# costs no passer is free, and one that kills the only passer needs a FEATURE removed instead.
set -u
P="${1:?problem dir required}"
CLONE="${2:?clean clone dir required}"
cd "$CLONE" || exit 2
pass=0; total=0
for r in "$P"/agent-runs/*/; do
  [ -f "$r/solution-patch.patch" ] || continue
  name=$(basename "$r")
  git reset -q --hard && git clean -qfdx
  if ! git apply --3way "$r/solution-patch.patch" >/dev/null 2>&1; then
    printf "%-16s PATCH-FAILED\n" "$name"; continue
  fi
  git reset -q
  git apply "$P/test.patch" >/dev/null 2>&1 || { printf "%-16s TESTPATCH-FAILED\n" "$name"; continue; }
  total=$((total + 1))
  out=$(./test.sh new 2>&1)
  line=$(echo "$out" | tail -1)
  failed=$(echo "$out" | grep -oE 'FAILED [^ ]*::(test_[A-Za-z0-9_]+)' | sed -E 's/.*::(test_[A-Za-z0-9_]+).*/\1/' | sort -u | tr '\n' ' ')
  case "$line" in
    *" failed"*) verdict=fail ;;
    *) verdict=pass; pass=$((pass + 1)) ;;
  esac
  printf "%-16s %s\n" "$name" "$line"
  [ -n "$failed" ] && echo "                 $failed"
  [ -n "${REPLAY_LOG:-}" ] && echo "RESULT|$name|$verdict|$failed" >> "$REPLAY_LOG"
done
echo
echo "RATE: $pass/$total"
if [ "$pass" -eq 0 ]; then
  echo "UNSOLVABLE. Recover by removing a hard FEATURE: description first, then that feature's"
  echo "tests, then its implementation - and re-price. DELETING TESTS ALONE IS NOT A VALID FIX:"
  echo "the requirement stays promised and unenforced, which is missed coverage and a future"
  echo "false positive. Exhaust the cheaper fixes first (re-shape the input, narrow the"
  echo "assertion, split the test, swap which run passes, fix the reference)."
fi
