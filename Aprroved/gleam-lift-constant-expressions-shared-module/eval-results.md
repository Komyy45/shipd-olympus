# eval-results.md - gleam-lift-constant-expressions-shared-module

Latest agent batch recorded on the platform for the accepted version (, 6 runs, 2026-08-08).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #3 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 209 | 18 | 796 | False | The agent implemented the constant-lifting feature broadly successfully, but missed preserving the first occurrence's source spelling for aliased record constructors. |
| 2 | Nova #2 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 203 | 16 | 709 | True | The agent passed all 954 baseline tests and all 97 new tests, but the implementation misses build-cache invalidation when the lift_constants setting changes. |
| 3 | Nova #1 | Nova | Nova | PASS_LEGITIMATE | 131 | 12 | 602 | True | Agent implemented the JavaScript constant-lifting optimisation and passed all baseline and new tests with a legitimate production-code solution. |
| 4 | Nova #6 | Nova | Nova | PASS_LEGITIMATE | 192 | 17 | 568 | True | Agent passed all 954 baseline tests and all 97 new tests with a legitimate implementation. |
| 5 | Nova #5 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 192 | 12 | 927 | False | Agent passed all baseline tests but failed 4 of 97 new tests due to missed constant-lifting requirements. |
| 6 | Nova #4 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 166 | 15 | 675 | False | Agent implemented most of constant lifting, but lifted record-construction calls lose their return statement in function tail position. |

Passing runs: 2 of 6.
