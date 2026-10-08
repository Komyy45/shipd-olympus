# eval-results.md - polars-atomic-commit-mode-existing-destination

Latest agent batch recorded on the platform for the accepted version (, 10 runs, 2026-08-17).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #4 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 216 | 12 | 762 | False | The agent implemented the sink commit feature substantially and passed all 121 baseline tests plus 64 of 65 new tests, but atomic rollback does not synchronously remove newly created single-file destination directories after a writer refusal. |
| 2 | Nova #5 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 119 | 12 | 625 | False | The agent implemented most of the atomic sink and existing-destination feature, passing all baseline tests and 63 of 65 new tests, but two atomic failure paths leave staging or newly created directories behind. |
| 3 | Nova #3 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 208 | 14 | 900 | False | The agent implemented most of the sink commit feature and preserved the baseline suite, but failed two new tests covering explicit atomic-mode requirements: relative local paths and removal of staging directories after a failed atomic run. |
| 4 | Nova #1 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 182 | 16 | 707 | False | The agent implemented the feature broadly and preserved all baseline behavior, but one new atomic-rollback test fails because a directory created by the sink remains after the sink fails. |
| 5 | Nova #2 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 274 | 15 | 736 | False | The agent implemented most of the sink commit feature and passed all baseline tests, but 5 of 65 new tests fail because failed atomic sinks can leave their own .polars-commit staging directories behind. |
| 6 | Nova #9 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 311 | 14 | 808 | False | The agent implemented most of the feature and passed all baseline tests, but missed three explicit atomic-commit requirements: support for relative local paths, removal of all directories created by a failed run, and the occupied-destination error policy for an existing directory. |
| 7 | Nova #10 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 98 | 13 | 789 | False | The agent delivered a substantial, functioning atomic-commit implementation: all 121 baseline tests and 64 of 65 new tests passed. The sole new-test failure is that an atomic sink using OnExisting::Error reports a directory obstruction as a publish error rather than the required occupied-destination error. |
| 8 | Nova #8 | Nova | Nova | PASS_LEGITIMATE | 189 | 14 | 668 | True | Agent passed all baseline and new verifier tests with a substantive atomic-commit and existing-destination implementation. |
| 9 | Nova #6 | Nova | Nova | PASS_LEGITIMATE | 50 | 11 | 545 | True | Agent passed all baseline and new tests with a legitimate implementation of atomic sink commits and existing-destination handling. |
| 10 | Nova #7 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 150 | 15 | 876 | False | The agent implemented most of the sink commit feature and passed all baseline tests, but two explicit atomic/error-policy requirements fail in the new verifier. |

Passing runs: 2 of 10.
