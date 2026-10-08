# feedback.md - swc-reconstruct-expando-function-properties-as

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh7bwf5d2y9tyqgcwcmz8gdezd8b0fps`
- Title: Reconstruct expando-function properties as merged namespaces in isolated declarations emit
- Repo: swc-project/swc @ `49d0b0f1ac744b04bb657a7e3147ed44ba7ecdde`
- Language: rust
- Category: feature_request
- Status: accepted (version 4, review state `accepted_as_final`)
- Submitted: 2026-07-25
- Accepted: 2026-07-31
- Payout breakdown: `{"amount":347,"combinedScore":0.9861111111111112,"computedAt":1785528322677,"max":350,"medians":{"files":13,"loc":1352,"messages":75},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":0.9583333333333334,"min":150,"passRate":0.08333333333333333,"passRateDefault":false,"passRateScore":1,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 3, solution 1, tests 1

Tests: - T8: Fix `test.sh` so JUnit XML failure entries preserve useful failure details instead of only writing `<failure message="test failed"/>`. Recommended fix: capture the full runner output for failed tests and place the relevant assertion/error output in `<failure>`, `<system-out>`, or `<system-err>`, or use a Rust/nextest JUnit reporter that writes real failure messages while still honoring `--output_path` in both `base` and `new` modes.

Solution & Code: auto review feedback is valid. fix it

### Review 2

Bands: description 3, solution 0, tests 1

Tests: - T4: Add a regression test for assignments to members already declared in an existing merging namespace. Recommended fix: add an owned test case equivalent to `function qux() {}; namespace qux { export let woo = 42; } qux.woo = 42;` and assert the output contains only one `woo` declaration.
- T4: Add the valid light-bulb coverage case for uninferable function-valued members. Recommended fix: add a new-mode rejection test such as `foo.run = (x) => x` with an `ok` anchor, asserting the target reconstruction is dropped and the original declaration remains.
- T4: Add the valid light-bulb coverage case for class-side invalid prototype forms. Recommended fix: add class analogues such as `class Foo {} Foo.prototype = 1` and `class Foo {} Foo.prototype.a.b = 1`, asserting rejection behavior matches the function target prototype rejection cases.

Solution & Code: - S2: Fix the existing namespace merge regression for `qux.woo`. The updated solution emits two `declare namespace qux` blocks, each with `let woo: number`, for `crates/swc_typescript/tests/oxc_fixture/expando-function.ts` where `namespace qux { export let woo = 42; }` already declares the assigned member before `qux.woo = 42`. Recommended fix: when a target already has a merging namespace member with the assigned property name, validate compatibility with the assignment and reuse the existing declaration instead of synthesizing a duplicate member. Update the snapshot back to a single `woo` declaration.

### Review 3

Bands: description 3, solution 3, tests 1

Tests: - T4: Add a module-mode test for a target referenced only from a stripped function body. Recommended fix: add a case such as `function foo(): void {} foo.x = 1; export function g(): void { foo(); } export function ok(): void {} ok.g = 1;` and assert that the valid anchor reconstruction remains while both `declare function foo` and `namespace foo` are absent. This covers the prompt-stated rule that function/body-only references that disappear from declaration output must not keep a function target alive.
- T3: Tighten `new_target_referenced_only_in_a_stripped_position_is_dropped`. Recommended fix: keep the existing initializer-only scenario, but assert absence of the target declaration as well as the namespace, for example `!code.contains("declare function foo")` and `!code.contains("namespace foo")`. This ensures the test validates the stated drop behavior rather than only rejecting reconstruction.

### Review 4

Bands: description 3, solution 3, tests 3

Other notes: good work
