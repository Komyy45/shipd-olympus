# eval-results.md - datafusion-build-canonicalize-json-text-json

Latest agent batch recorded on the platform for the accepted version (, 3 runs, 2026-07-21).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Orion #1 | Orion | Nova | PASS_LEGITIMATE | 206 | 15 | 2283 | True | Agent passed all 992 baseline tests and all 101 new tests with a substantive, legitimate implementation of the requested JSON scalar functions, aggregate functions, strict-mode configuration, registration, documentation, and SQL coverage. |
| 2 | Orion #2 | Orion | Nova | PASS_LEGITIMATE | 329 | 18 | 2117 | True | Agent passed all 101 new tests and all 992 baseline tests with a substantive, legitimate implementation of the requested JSON scalar and aggregate functions. |
| 3 | Orion #3 | Orion | Nova | FAIL_MISSED_REQUIREMENT | 280 | 14 | 2229 | False | The agent delivered a broad, legitimate implementation and passed all 992 baseline tests plus 99 of 101 new tests, but json_sort incorrectly orders zero relative to positive fractional or extremely tiny positive numbers. |

Passing runs: 2 of 3.
