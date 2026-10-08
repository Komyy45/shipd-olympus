# trustfall-fold-aggregates — eval results

## Run log (2026-06-12, local 10-agent calibration: 5 Claude Sonnet + 5 Claude Opus solver agents, isolated clones at BASE, meta.md as sole spec, graded by hidden suite)

| # | Agent | Verdict | New tests | Base tests | Msgs | Files | LOC added | Failed tests | Failure reason |
|---|-------|---------|-----------|------------|------|-------|-----------|--------------|----------------|
| 1 | sonnet | **PASS** | 53/53 | 871/871 | 271 | 6 | 612 (450 eff) | — | — |
| 2 | sonnet | FAIL | 52/53 | 871/871 | 285 | 5 | 659 | aggregate_tag_imports_real_scalar_into_sibling_filter | MISSED_REQUIREMENT: tag-on-aggregate not delivered to sibling filter (row dropped) |
| 3 | sonnet | FAIL | 14/53 | 871/871 | 357 | 5 | 721 | 39 incl. all bag_* family | MISSED_REQUIREMENT: null-skipping + non-Numbers adapter path broken |
| 4 | sonnet | FAIL | 51/53 | 871/871 | 304 | 9 | 759 | both aggregate_tag_* | MISSED_REQUIREMENT: tag integration |
| 5 | sonnet | FAIL | 51/53 | 871/871 | 229 | 4 | 633 | both aggregate_tag_* | MISSED_REQUIREMENT: tag integration |
| 6 | opus | FAIL | 51/53 | 871/871 | 442 | 6 | 589 | both aggregate_tag_* | MISSED_REQUIREMENT: tag integration |
| 7 | opus | FAIL | 51/53 | 871/871 | 504 | 15 | 544 | both aggregate_tag_* | MISSED_REQUIREMENT: tag integration |
| 8 | opus | FAIL | 51/53 | 871/871 | 565 | 25 | 553 | both aggregate_tag_* | MISSED_REQUIREMENT: tag integration |
| 9 | opus | FAIL | 51/53 | 871/871 | 449 | 6 | 604 | both aggregate_tag_* | MISSED_REQUIREMENT: tag integration |
| 10 | opus | FAIL | 51/53 | 871/871 | 548 | 6 | 599 | both aggregate_tag_* | MISSED_REQUIREMENT: tag integration |

Notes:
- Solver-4's first eval attempt showed a compile error that was a disk-full artifact of the eval harness, not the agent's code; clean re-run compiled and scored 51/53.
- No run regressed the 871 base lib tests. All failures are fair (behavior described in meta: "the result can be output, tagged, and filtered") and near-miss (51-52/53), except solver-3 (broad miss on null handling, also described).

## Running tally
- Passes: **1 / 10 = 10%** (user mandate <= 20% MET; solvability >= 1 pass MET)
- By model: sonnet 1/5, opus 0/5 (agent-agnostic gate — which model passes is irrelevant)
- Statistical read: P(>=1 pass in 10 | p=0.10) = 65%; observed 1/10 is the modal outcome for a true ~10% rate. No redesign signal: misses are near-miss on a described surface, not unfair (no FAIL_TEST_MISMATCH).
- Dominant failure: 8/10 fail the tag-on-aggregate -> sibling-filter integration (the adapter-reachability surface: the value must be computed where the adapter is reachable and delivered through the imported-tag/filter machinery). Concentrated but NOT a 0%-trap (one pass, plus the surface is explicitly named in meta). Secondary scatter: null-skipping/adapter-generality (solver-3).

## Long-horizon (median of SUCCESSFUL runs; user mandate >= 5 files, >= 100 msgs, >= 450 effective LOC)
- Successful runs: solver-1 only -> medians = its values: **6 files, 271 messages, 450 effective LOC** (hook count; raw 612). All three thresholds MET.
- Whole-cohort medians (context): 399.5 messages, 6 files, 608 raw LOC — every run was long-horizon.
