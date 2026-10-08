# feedback.md - gleam-stop-recompiling-dependents-when-module

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh7dr7e1crpx17gmk1hjwfeb6n8b88rt`
- Title: Stop recompiling dependents when a module's interface has not changed
- Repo: gleam-lang/gleam @ `5cfee9810268dab79281b7c66edb9331bc08b278`
- Language: rust
- Category: feature_request
- Status: accepted (version 2, review state `accepted_as_final`)
- Submitted: 2026-07-28
- Accepted: 2026-07-29
- Payout breakdown: `{"amount":298,"combinedScore":0.7407407407407408,"computedAt":1785350089454,"max":350,"medians":{"files":27,"loc":800,"messages":121},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.3,"passRateDefault":false,"passRateScore":0.33333333333333337,"rubricScore":0.8888888888888888,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 2, solution 2, tests 2

Problem Description: - P4/P6: "Leave the loader doing what it does today" names an internal compiler phase and constrains the implementation structure rather than the observable outcome. Restate this as a compatibility requirement on behavior: for example, that existing compiler tests must continue to pass, or that the stale-module-discovery behavior visible to those tests is unchanged. Do not require a specific internal phase to remain untouched.
- P4: "A module is built again only when the record of a module it imports has moved." is an absolute sentence that can be read as prohibiting a rebuild triggered by the module's own source change, new file status, or other direct stale condition. Qualify it so it explicitly describes only the cascading decision for modules that are candidates solely because an import is being recompiled, not for modules that are already stale on their own terms.

Tests: - T4 (high): No test changes only the function-name component of an external destination while holding the module path fixed. The existing external test changes the module part of `@external(erlang, "one_ffi", "now")` but never the function name alone. A digest that records the external module path but omits the function name would pass the full suite. Add Erlang and JavaScript coverage that keeps the external module/path unchanged, changes only the function name, and asserts that affected dependents recompile and that generated output names the new function.
- T4 (high): No test directly changes a public constructor's payload arity or payload type while keeping the constructor name and count fixed. Existing tests cover variant addition, opacity changes, and field label swaps, but none change, for instance, `Box(Int)` to `Box(String)` or adjust the number of fields on a constructor in isolation. A digest that captures constructor names and counts but omits payload type signatures could pass. Add cases that mutate payload type and arity and verify that affected dependents rebuild or fail type checking as appropriate.
- T9: Several section headers carry challenge-authoring language rather than product-behavior descriptions: "// --- Remedies landed from the adversarial hunt against the reduced suite ----", "// --- carried over from the gap hunt", "// --- Remedies landed from the fourth hunt ---", and "// --- Escalation coverage ---". Replace each with a heading that names the behavior or scenario the grouped tests cover, consistent with the style of the existing labeled sections in the file.

Solution & Code: - S3: `Layer` is imported in `package_loader.rs` but is not used anywhere in the modified or new code. The import should be removed.
- S2: `CacheFiles::delete` unconditionally calls `delete_file` on the new `interface_path`. The two pre-existing calls (`cache_path`, `meta_path`) are for files that are guaranteed to exist at deletion time, but `interface_path` will be absent for any build directory predating this feature. If `delete_file` returns an error on a non-existent path, module-removal builds will fail on old build directories. This should be guarded with an existence check or handled with an error-ignoring deletion, consistent with how `read_previous_record` silently skips a missing record.
- S4: A comment block was inserted immediately before the existing removed-module loop in `package_loader.rs` describing temporary-file sweeping ("A build that was interrupted... swept here"), but no sweeping code is present. The block that follows is the pre-existing removed-module cleanup unchanged. The comment misrepresents what the code does and should be removed.
- S4: In `module_interface_digest.rs`, the `qualified_value` method writes `name` once inside the `Some` arm and then again unconditionally after the match, causing `name` to be digested twice in the qualified case. The redundant write is harmless to collision safety but reads as an authoring error. Either the unconditional trailing `self.text(name)` or the write inside the `Some` arm is unintentional and should be removed.

### Review 2

Bands: description 3, solution 2, tests 3

Solution & Code: No dead code as such but could be solved with less LOC as agent did.
