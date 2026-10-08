#!/bin/sh
# Drive the platform quality checks in the mandated order, state-first, stopping after EVERY stage.
#
#   scripts/pipeline/run_chain.sh <challenge-id>
#
# THE ORDER IS MANDATORY - do not edit the sequence below, and do not trigger checks by hand in a
# different one. No reordering, no skipping ahead, no batching, no `checks run-all`.
#
# Order: verifyFairness, solutionQuality, descriptionQuality, taskQuality, then verifyTests +
# verifySolution + verifyFlakiness together.
#
# EVERY stage is gated, not just the three graded ones. A stage is green only when it is completed,
# fresh, its verdict is PASS, and - for fairness, solutionQuality and taskQuality - the full rubric
# bar is met (no coverage suggestions, no non-yes requirement, no criticising quality note; 3/3 with
# no issues; 0 fail and 0 uncertain). The chain STOPS at the first stage that is not green, because
# every later check would be paid for against a bundle already known to need an edit.
#
# Each check is triggered ONLY when state says stale; a running/pending check is waited on, a fresh
# one is skipped.
#
# Exit codes: 0 all green, 3 a stage is not green (its finding is printed), 4 a trigger would not
# start.
set -u
C="${1:?challenge id required}"
HERE=$(dirname "$0")

# Only the state word. state.py prints "completed stale=True", and the callers below
# compare against bare tokens, so passing the whole line through made every
# comparison fail: a trigger that HAD landed was reported as "state did not change".
status() {
  out=$(python "$HERE/state.py" "$C" --status "$1" 2>/dev/null)
  if [ $? -ne 0 ]; then echo unreadable; return 0; fi
  printf '%s
' "$out" | tail -1 | awk '{print $1}'
}
stale_list() { python "$HERE/state.py" "$C" --stale-only 2>/dev/null | sed -n 's/^rerun, in order: //p'; }
needs() { echo " $(stale_list) " | grep -q " $1 "; }
settle() { olympus checks wait "$C" --interval 30 --timeout 50 >/dev/null 2>&1; }

# Trigger a check EXACTLY ONCE. NEVER re-fire it.
#
# Every `checks run` costs money. A trigger whose CLI output looks like a failure MAY STILL HAVE
# LANDED (verified), so re-firing on an unconfirmed trigger is the one mistake that silently bills
# twice - or ten times, which an earlier version of this function actually did by calling
# `checks run` inside a retry loop. There is no situation in which the same check is triggered
# twice by this script.
#
# After the single trigger, confirmation is by READING state, which is free. If the state never
# changes, that is reported and the chain STOPS - a human decides, nothing is re-fired.
trigger() {
  st=$(status "$1")
  # Never decide anything on an unknown state. Freshness is read from the same
  # source, so treating an unreadable read as "not stale" would SKIP a check that
  # is due, and treating it as "no change" would report a landed trigger as a
  # failure. Stop instead and let the caller retry: nothing was spent.
  if [ "$st" = unreadable ]; then
    echo "[$(date +%H:%M:%S)] $1: state could not be READ. Deciding nothing, nothing spent."
    return 5
  fi
  case "$st" in
    running|pending)
      echo "[$(date +%H:%M:%S)] $1 already $st - waiting, NOT triggering"; return 0 ;;
  esac
  if ! needs "$1"; then echo "[$(date +%H:%M:%S)] $1 fresh, SKIP"; return 0; fi

  echo "[$(date +%H:%M:%S)] $1: triggering ONCE"
  olympus checks run "$C" --check="$1" >/dev/null 2>&1

  a=0
  readable=0
  while [ $a -lt 6 ]; do                       # read-only polling; no second trigger, ever
    st=$(status "$1")
    case "$st" in
      running|pending) echo "[$(date +%H:%M:%S)] $1 -> $st"; return 0 ;;
      completed)
        # `completed` proves the trigger landed only when the result is FRESH. A
        # STALE completed is the previous run, still sitting there because the new
        # one has not started - accepting it confirms a trigger that never took,
        # and the next pass then fires the same paid check a second time.
        if ! needs "$1"; then
          echo "[$(date +%H:%M:%S)] $1 -> completed (fresh)"
          return 0
        fi
        readable=1
        ;;
      unreadable) ;;
      *) readable=1 ;;
    esac
    a=$((a + 1)); sleep 10
  done
  # A trigger confirmed only through unreadable reads has NOT been shown to fail.
  if [ "$readable" -eq 0 ]; then
    echo "[$(date +%H:%M:%S)] $1: triggered, but the state could not be READ to confirm it."
    echo "  It has most likely landed. NOT re-triggering; retry the read later."
    return 5
  fi
  echo "[$(date +%H:%M:%S)] $1: state did not change after ONE trigger. NOT re-triggering."
  echo "  It may still have landed. Check with: state.py <id> --status $1"
  return 4
}

# gate <check> - stop the whole chain unless this check is green on every axis
gate() {
  python "$HERE/state.py" "$C" --gate-check "$1"
  rc=$?
  if [ $rc -eq 5 ]; then
    echo
    echo "STOP: the platform state could not be READ (network or auth). That is NOT a failed check."
    echo "Nothing was spent. Retry when the connection is back."
    exit 5
  fi
  if [ $rc -eq 6 ]; then
    echo
    echo "PAUSE at $1: it is STILL RUNNING. ACT ONLY ON A FINISHED CHECK."
    echo "Nothing is wrong, nothing failed, and nothing is re-triggered - a second trigger would be a"
    echo "second paid run. Re-run this chain later: it skips everything already green and picks up"
    echo "exactly here."
    exit 6
  fi
  if [ $rc -ne 0 ]; then
    echo
    echo "STOP after $1. It is NOT green, and nothing later in the order runs."
    echo "FINISH THIS CHECK COMPLETELY - fix it, push, re-run parity, and bring THIS stage to green"
    echo "before any later stage is triggered. Never note it and move on."
    exit 3
  fi
}

# Every stage that has already been verified green. Re-verified before EVERY later trigger, because
# a stage can regress after it passed: a push mid-chain stales it, or a later edit invalidates it.
# Gating only the current stage lets the chain walk past a check that is no longer green.
DONE=""

require_done() {
  [ -z "$DONE" ] && return 0
  python "$HERE/state.py" "$C" --gate-all "$DONE"
  rc=$?
  [ "$rc" -eq 0 ] && return 0
  # An unreadable state is NOT a regressed stage. state.py exits 5 for a read it
  # could not make and 3 for a gate that is genuinely not green; collapsing the two
  # turned every network blip into a hard stop on a chain that was fine.
  if [ "$rc" -eq 5 ]; then
    echo
    echo "STOP: the platform state could not be READ (network or auth). That is NOT a failed check."
    echo "Nothing was spent. Retry when the connection is back."
    exit 5
  fi
  echo
  echo "STOP: an EARLIER stage is no longer green. Nothing further runs."
  echo "Every check before this point must be green and fresh at the same time - fix it, then"
  echo "start the chain again from the top of the order."
  exit 3
}

stage() {
  echo "== $1 =="
  require_done                 # all prior stages still green, before anything is spent on this one
  # Propagate trigger's own code. Collapsing it into 4 loses the difference
  # between "a trigger would not start" and "the state could not be read", and a
  # caller that retries only the second one then stops on a network blip.
  trigger "$1"
  rc=$?
  [ "$rc" -ne 0 ] && exit "$rc"
  settle
  gate "$1"
  DONE="${DONE:+$DONE,}$1"
}

# Solvability and difficulty are measured FIRST and automatically. A 0% bundle must recover before
# any check is paid for, and an over-ceiling one must be tuned - running seven checks against a task
# no agent can solve, or one that is already too easy, spends tokens on a bundle that has to change.
echo "== band check (automatic, before anything is spent) =="
python "$HERE/state.py" "$C" --gate-band
band=$?
if [ $band -eq 3 ]; then
  echo
  echo "STOP: the batch is UNSOLVABLE. Recover first, then run the chain."
  exit 3
fi
if [ $band -eq 4 ]; then
  echo
  echo "STOP: the batch is TOO EASY. Tune first, then run the chain."
  exit 3
fi

stage verifyFairness
stage solutionQuality
stage descriptionQuality
stage taskQuality

# The mechanical three are triggered together, as ordered, then gated INDIVIDUALLY so the chain
# still stops at the first one that is not green.
echo "== verifyTests + verifySolution + verifyFlakiness =="
require_done
# Propagate each trigger's own code for the same reason stage() does: 5 (state
# unreadable, nothing spent) is retryable, 4 (a trigger would not start) is not.
for mechanical in verifyTests verifySolution verifyFlakiness; do
  trigger "$mechanical"
  rc=$?
  [ "$rc" -ne 0 ] && exit "$rc"
done
settle; settle
gate verifyTests
gate verifySolution
gate verifyFlakiness

# Final sweep: every check in the order, verified green and fresh AT THE SAME TIME. A chain can go
# green stage by stage and still end with an early stage staled by a later push, so the run is not
# complete until all seven hold simultaneously.
echo "== final sweep: all seven green and fresh together =="
if ! python "$HERE/state.py" "$C" --gate-all \
     verifyFairness,solutionQuality,descriptionQuality,taskQuality,verifyTests,verifySolution,verifyFlakiness; then
  echo
  echo "STOP: the chain ended with at least one check not green. It is NOT complete."
  exit 3
fi

echo
python "$HERE/state.py" "$C"
echo "CHAIN COMPLETE - all seven green and fresh together. Next, in the UI: prechecks, then Scope"
echo "Gate, then the 10-Nova rollout and the FP check, then Auto Review 2-3 times."
