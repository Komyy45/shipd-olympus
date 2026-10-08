# eval-results.md - polars-sql-insert-update-delete-using

Latest agent batch recorded on the platform for the accepted version (, 2 runs, 2026-08-02).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Orion #1 | Orion | Nova | PASS_LEGITIMATE | 109 | 4 | 1467 | True | Agent passed all 80 baseline tests and all 140 new tests with a substantive, legitimate SQL mutation implementation. |
| 2 | Orion #2 | Orion | Nova | FAIL_MISSED_REQUIREMENT | 141 | 6 | 1400 | False | The agent implemented nearly all requested mutation behavior and passed all 80 baseline tests, but failed 1 of 140 new tests because a plain DELETE with an IN subquery persisted and returned an internal _POLARS_TMP_1 helper column. |

Passing runs: 1 of 2.
