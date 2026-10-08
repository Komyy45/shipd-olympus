# feedback.md - polars-value-aware-json-schema-inference

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh7fnsc1ym75f95ts950pw73498a31r2`
- Title: Value-aware JSON schema inference with a type-reconciliation lattice
- Repo: pola-rs/polars @ `8a078c3f2b5bf0d451a5ce6474d39ac99d4eae73`
- Language: rust
- Category: feature_request
- Status: accepted (version 6, review state `accepted_as_final`)
- Submitted: 2026-07-10
- Accepted: 2026-07-21
- Payout breakdown: `{"amount":375,"combinedScore":1,"computedAt":1784667103148,"max":375,"medians":{"files":6,"loc":1643,"messages":170},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":260,"passRate":0.07692307692307693,"passRateDefault":false,"passRateScore":1,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 2, solution 1, tests 1

Problem Description: 1. Clarify numeric joining because "never a lossy float" conflicts with requiring every integer-plus-float pair, including Float16 and Float32, to become a float. State the intended float exception and width rule. (P2)

2. Rework the dense API and edge-case checklist into natural Polars issue prose. Keep the necessary behavior, but group the signatures, lattice semantics, parsing options, and reader integration more clearly. (P3, P7)

Tests: 1. Broaden base mode to run existing regression tests for the changed `polars-json` inference and `polars-io` JSON/NDJSON paths; the current four filtered CSV tests do not cover the touched blast radius. (T1, T5)

2. Make the pre-solution compile-failure path write a failing or error JUnit testcase with its diagnostic output. It currently records one skipped testcase with zero failures and errors. (T1, T5)

3. Add end-to-end Date, Time, and Datetime reader coverage under the exact advertised feature set; the reference currently cannot materialize those inferred columns there. (T4)

4. Remove assessment wording such as "problem description," "adversarial trap," and lattice "problem" from repo-facing test comments. (T5)

Solution & Code: 1. Make temporal reader deserialization work under the exact advertised feature set, or revise the feature contract consistently. The reference fails Date32, Time, and Timestamp materialization unless extra temporal dtype features are enabled. (S1, S2)

2. Reduce the public API to the requested functions, `InferOptions`, and reader method. Keep incremental inferrers, stats, classifiers, deserialization helpers, stream helpers, modules, and convenience builders private unless they are intentionally part of the public ticket. (S5)

### Review 2

Bands: description 2, solution 3, tests 1

Problem Description: State the integer-plus-float width rule explicitly, including when `Float16` or `Float32` is preserved or widened, so the revised wording fully resolves the prior promotion conflict. (P2)

Tests: 1. Add a public `coerce_pair` or `common_supertype` discriminator for integer joins with `Float16` and `Float32`; the current tests exercise only `Float64`, so the revised width rule is not closure-tested. (T4)

2. Run existing `polars-json` inference regressions in base mode. V3 still reports only four `polars-io` CSV tests; compiling the dependency does not exercise its existing behavior. (T1, T5)

3. Make the no-report compile-failure path emit a failing or error testcase. It still writes one skipped testcase with zero failures and zero errors. (T1, T5)

4. Remove the remaining assessment wording `lattice problem` and `adversarial suites` from root `test.sh`. (T5)

Other notes: Some of the previous requirements are stil unfixed and introduced some regressions as well

### Review 3

Bands: description 2, solution 1, tests 1

Problem Description: 1. Make the new pair-width rule consistent with the promised associativity and order independence. For `Int8`, `UInt16`, and `Float16`, the current rules/reference yield `Float64` in one grouping and `Float32` in the other. Revise the contract or rule so one satisfiable result exists. (P2)

Tests: 1. Remove `crates/polars-json/Cargo.toml` from `test.patch`; the test patch may contain only tests and root `test.sh`. (T5)

2. Run existing `polars-json` and `polars-io` JSON regressions in base mode. The current base mode runs only three newly added challenge tests. (T1, T5)

3. Emit a failing or error testcase when pre-solution compilation produces no report. Remote execution still records one skipped testcase with zero failures and zero errors. (T1)

4. Add a public law discriminator covering `Int8`, `UInt16`, and `Float16`, then verify the corrected reference passes it. The current associativity samples omit narrow floats. (T3, T4)

5. Restore end-to-end reader coverage for Date, Time, and Timestamp materialization under `try_parse_dates`. (T4, T6)

Solution & Code: 1. Keep `parse_numeric_strings`, `parse_bool_strings`, and `parse_null_strings` independent in reader deserialization. The current implementation ORs them into one `parse_strings` flag, enabling unrelated coercions and breaking mixed inferred columns. (S1, S2)

2. Keep `deserialize_with_options` private. V4 publicly exports this helper even though the requested surface is the four inference functions, `InferOptions`, and the reader method. (S5)

3. Make the reference satisfy the final narrow-float associativity contract; it currently fails the same reproduced direct-public-API triple as the passing agent. (S1)

Other notes: Some of the prior feedback are unfixed, and there are regression as well again, please work on the listed feedbacks.

### Review 4

Bands: description 3, solution 2, tests 2

Tests: 1. Run existing `polars-json` inference regressions and `polars-io` JSON/NDJSON regressions in base mode. V5 still reports only four `polars-io` CSV tests, so none of the touched JSON paths has pass-to-pass coverage. (T1, T5)

2. Make the no-report compilation path emit a failing or error testcase. `write_failure_report` still writes one skipped testcase with zero failures and zero errors, which the current pre-solution run reproduces. (T1)

Solution & Code: 1. Keep boolean and numeric string coercion independent after mixed-type inference, not only while choosing the schema. With both switches enabled, records containing `"true"` and `"1"` infer a numeric column, but deserialization skips boolean conversion because the final dtype is numeric and then cannot parse `"true"` as a number. Make each enabled switch materialize its matching strings in a mixed inferred column. (S1, S2)

Other notes: The three listed items are the remaining prior requirements, the other v4 requests are closed.

### Review 5

Bands: description 3, solution 3, tests 3

Other notes: Looks good to me now
