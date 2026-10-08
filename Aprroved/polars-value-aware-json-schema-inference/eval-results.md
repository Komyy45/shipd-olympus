# eval-results.md - polars-value-aware-json-schema-inference

Latest agent batch recorded on the platform for the accepted version (, 3 runs, 2026-07-21).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Orion #1 | Orion | Nova | FAIL_REGRESSION | 138 | 5 | 1664 | False | The agent implemented a substantial, mostly working value-aware inference system, but failed both suites: it regressed legacy default inference for native u128 values and left two explicit end-to-end behaviors incorrect (nested list range shrinking and decimal-string materialization after widening to Float64). |
| 2 | Orion #2 | Orion | Nova | PASS_LEGITIMATE | 170 | 6 | 1643 | True | Agent passed all 14 baseline tests and all 98 new tests with a substantive, source-only implementation of value-aware JSON inference, type reconciliation, deserialization coercion, and JSON-array reader wiring. |
| 3 | Orion #3 | Orion | Nova | FAIL_REGRESSION | 113 | 5 | 1680 | False | The agent completed a substantial, mostly functional implementation, but failed both test groups: it regressed default native U128 inference from the pre-existing Int128 behavior to UInt128, and the JSON-array reader could not deserialize a decimal string after decimal inference widened the column to Float64. |

Passing runs: 1 of 3.
