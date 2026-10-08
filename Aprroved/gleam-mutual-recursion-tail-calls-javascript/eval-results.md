# eval-results.md - gleam-mutual-recursion-tail-calls-javascript

Latest agent batch recorded on the platform for the accepted version (, 6 runs, 2026-07-31).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #3 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 123 | 11 | 1087 | False | The agent implemented an extensive, mostly correct mutual-tail-recursion rewrite: all 155 baseline tests passed and 85 of 87 new tests passed. The two failures expose one explicit missed requirement: private cycle members referenced by module constants must retain their named forwarding definitions. The implementation only collected references from emitted function expressions, so it emitted constants referring to `odd` while removing `function odd`. |
| 2 | Nova #2 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 91 | 6 | 713 | False | The agent implemented most of the mutual-recursion lowering correctly and passed all baseline tests plus 84 of 87 new tests, but it incorrectly drops private member definitions referenced by module constants and emits the wrong forwarding shape when every argument is discarded. |
| 3 | Nova #1 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 108 | 7 | 898 | False | The agent completed a substantial, legitimate mutual-recursion implementation and preserved all baseline behavior, but 5 of 87 new tests failed because cycle/reference analysis and rewriting mishandled three requirements explicitly covered by the prompt: anonymous/use callback boundaries, constant references that require wrappers, and a member whose own name is shadowed by an argument. |
| 4 | Nova #6 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 105 | 9 | 1161 | False | The agent implemented a substantial, legitimate mutual-tail-recursion rewrite and preserved all selected baseline behavior, but 3 of 87 new tests failed because constant references were omitted from wrapper-retention analysis and a member-name shadowing case incorrectly prevented an in-loop jump. |
| 5 | Nova #5 | Nova | Nova | PASS_LEGITIMATE | 135 | 9 | 1116 | True | Agent passed all 155 baseline tests and all 87 new tests with a legitimate mutual tail-call optimization implementation. |
| 6 | Nova #4 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 87 | 9 | 944 | False | All 155 baseline tests passed, but 2 of 87 new tests failed because the implementation drops a private mutual-recursion member's definition when that member is referenced by a module constant. |

Passing runs: 1 of 6.
