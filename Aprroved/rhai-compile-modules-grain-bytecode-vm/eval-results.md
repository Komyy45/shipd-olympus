# eval-results.md - rhai-compile-modules-grain-bytecode-vm

Latest agent batch recorded on the platform for the accepted version (, 6 runs, 2026-08-15).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #3 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 488 | 14 | 1484 | False | The agent implemented substantial module support and passed all baseline tests plus 51 of 60 new tests, but its bytecode/artifact integration produces unverifiable or malformed loaded programs and several module errors at the wrong source position. |
| 2 | Nova #2 | Nova | Nova | PASS_LEGITIMATE | 431 | 14 | 1578 | True | Agent passed every baseline and new module-compilation test with a substantive implementation spanning lowering, bytecode execution, module scoping, and artifact serialization. |
| 3 | Nova #1 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 362 | 13 | 1674 | False | The agent implemented most module compilation behavior and passed all baseline tests plus 57 of 60 new tests, but missed loop-iteration import unwinding and exact walker-compatible constant-assignment diagnostics. |
| 4 | Nova #6 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 331 | 13 | 1557 | False | The agent implemented most of the module-aware bytecode path and preserved all baseline behavior, but failed five new tests: global constants are not visible through `global::` from compiled functions, loop-body imports leak across iterations, and reading a module-bearing artifact can panic. |
| 5 | Nova #5 | Nova | Nova | PASS_LEGITIMATE | 334 | 13 | 1545 | True | Agent passed all baseline and new tests with a substantive module-aware Grain bytecode implementation. |
| 6 | Nova #4 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 503 | 14 | 1517 | False | The agent implemented most module compilation behavior and passed all baseline tests plus 59 of 60 new tests, but the VM permits a nested write through a module constant instead of raising the walker-matching constant-assignment error. |

Passing runs: 2 of 6.
