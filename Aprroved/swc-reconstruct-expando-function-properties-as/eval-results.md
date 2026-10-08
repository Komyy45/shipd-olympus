# eval-results.md - swc-reconstruct-expando-function-properties-as

Latest agent batch recorded on the platform for the accepted version (, 2 runs, 2026-07-31).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Orion #1 | Orion | Nova | PASS_LEGITIMATE | 75 | 13 | 1352 | True | Agent passed all baseline and new tests with a substantive, legitimate expando-declaration implementation. |
| 2 | Orion #2 | Orion | Nova | FAIL_MISSED_REQUIREMENT | 107 | 15 | 1527 | False | The agent implemented nearly all expando reconstruction behavior and passed every baseline test, but failed one new test because `await` was incorrectly accepted as a synthesizable namespace member instead of rejecting the target. |

Passing runs: 1 of 2.
