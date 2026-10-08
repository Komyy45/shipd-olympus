# eval-results.md - rust-analyzer-item-dependency-graph-export-crates

Latest agent batch recorded on the platform for the accepted version (, 3 runs, 2026-07-19).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Orion #1 | Orion | Nova | FAIL_MISSED_REQUIREMENT | 128 | 2 | 1350 | False | The agent delivered a substantial, legitimate implementation and passed all baseline smoke tests, but the hidden new suite failed because test-only filtering incorrectly removes an item guarded by cfg(any(test, unix)) even when unix is active. The verifier stopped after that first failure, so 15 of 54 new tests passed, one actually failed, and 38 were not run. |
| 2 | Orion #2 | Orion | Nova | PASS_LEGITIMATE | 181 | 2 | 1569 | True | Agent passed all baseline and new tests with a substantial, legitimate implementation of the per-crate item dependency graph feature. |
| 3 | Orion #3 | Orion | Nova | FAIL_MISSED_REQUIREMENT | 131 | 2 | 1218 | False | The agent delivered a substantial, compiling implementation and passed all baseline tests, but the new suite failed because its test-only filter drops an item guarded by `cfg(any(test, unix))` even when `unix` is active. The verifier stopped after that first real failure, with 18 of 54 new tests passed and 35 unrun. |

Passing runs: 1 of 3.
