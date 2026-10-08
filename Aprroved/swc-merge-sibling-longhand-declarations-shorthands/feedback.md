# feedback.md - swc-merge-sibling-longhand-declarations-shorthands

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh7apw13rqbbj6aq8pc66ps69s89vt3x`
- Title: Merge sibling longhand declarations into shorthands in the CSS minifier
- Repo: swc-project/swc @ `9c8e6f3c74afc28141d3cf5ff3f50bc15a972825`
- Language: rust
- Category: feature_request
- Status: accepted (version 5, review state `accepted_as_final`)
- Submitted: 2026-07-05
- Accepted: 2026-07-16
- Payout breakdown: `{"amount":375,"combinedScore":1,"computedAt":1784174014626,"max":375,"medians":{"files":21,"loc":1459,"messages":290},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":260,"passRate":0.1,"passRateDefault":false,"passRateScore":1,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 2, solution 1, tests 1

Problem Description: - Remove all the comments in the test file. They don't match repo style at all.
- - P4: The dead-resetter sentence is too dense. "If a declaration that resets the whole shorthand
  ... appears among the longhands or anywhere after the first of them, the block is left untouched;
  only an earlier such shorthand that the complete following set fully overrides is dropped as
  dead." This bundles two distinct rules into one sentence and the phrase "such shorthand" is
  ambiguous when it refers back to both the shorthand and `all`. Splitting into two explicit rules
  (block the merge vs. drop the dead predecessor) would remove the ambiguity.
-

Tests: - T4: The user suggestion about `all` as a dead resetter before a full set is valid and the gap
  is real. `trap_dead_shorthand_before_full_set_is_dropped` tests the margin shorthand appearing
  before a complete margin longhand set, and that redundant shorthand is expected to be dropped.
  The problem states the same rule applies to `all`. There is no corresponding test for `all`
  appearing before a complete longhand set being dropped. A case such as
  `.a{all:unset;margin-top:1px;margin-right:2px;margin-bottom:3px;margin-left:4px}` is needed.

- T4: The user suggestion about additional CSS-wide keywords is valid. The repo's
  `is_css_wide_keyword` function (lib.rs:19-30) recognizes `initial`, `default`, and `revert-layer`
  in addition to the three that are tested (`inherit`, `unset`, `revert`). Uniform sets of each
  of those missing keywords should merge identically to the tested ones, but there are no tests
  for them. At minimum `initial` and `revert-layer` cases should be added; `default` is also in
  the repo's recognized set and should be covered too.

- T8: In the fallback branch of test.sh (when cargo-nextest is absent), the command
  `cargo test ... -- --skip smoke_` runs and its exit code is checked, but all output, including
  compiler errors, linker failures, and assertion messages from individual test cases, is silently
  discarded. The synthesized JUnit report carries only the string "cargo test reported failures",
  which gives no actionable information. The fallback should capture and include the full output
  of `cargo test` in the failure report so the complete error context is preserved.

Solution & Code: - S3: The solution introduces a local `is_css_wide_keyword(value: &ComponentValue)` function in
  `merge_longhand.rs` that duplicates the concept of the existing `is_css_wide_keyword(ident:
  &Atom)` in `lib.rs`. Worse, the two definitions are inconsistent: the lib.rs version includes
  `default` in the keyword set while the merge-longhand version does not. A uniform set of
  `default` values would therefore not be recognized as a uniform CSS-wide keyword by the merger
  and would be folded through the ordinary equality path instead. While `default` is arguably not
  a true CSS-wide keyword by spec, the divergence between the two functions in the same crate is a
  maintenance hazard.
- S3: `block_has_property_prefix` allocates a temporary `String` via `format!("{prefix}-")` on
  every declaration it inspects. This is unnecessary; a direct byte-level prefix and delimiter
  check avoids the allocation.
- S1: The behavior when `all` appears before a complete longhand set is that `all` is kept in
  place while the longhands are still merged. This is a reasonable interpretation of the
  description but, as noted in the T4 feedback, there is no test covering this case. If the
  graders add such a test expecting `all` to be dropped like the exact shorthand is, the solution
  would fail.

### Review 2

Bands: description 2, solution 2, tests 2

Problem Description: -
- P4: The grid clause "paired grid lines join into grid-column, grid-row or grid-area with a solidus" fixes no precedence for the case where all four grid-line longhands are present - folding them into a single `grid-area` and folding each fully-specified axis into separate `grid-column`/`grid-row` shorthands both literally satisfy the wording (the prompt's "shortest equivalent" mandate is scoped only to four-sided box properties, not grid), yet the suite requires `grid-area:1/2/3/4` and will fail solutions that emit `grid-column`+`grid-row`. Fix: add a sentence stating that a complete set of all four grid-line longhands folds into a single `grid-area`, and only a single fully-specified axis (its start and end) folds into `grid-column` or `grid-row`.

Tests: -
- T4: The `var()` block rule is only tested with lowercase `var()` (`trap_var_blocks_merge`); no test exercises an uppercase/mixed-case `VAR(--x)`, so a solution using a case-sensitive function-name comparison (as the author's `f.name == "var"` does) merges it despite the value being a `var()` reference, and the suite accepts it. Fix: add a trap asserting `.a{margin-top:VAR(--x);margin-right:2px;margin-bottom:3px;margin-left:4px}` is left unmerged.
- T4: The "foreign property blocks font/text-decoration" rule is only tested with lowercase extras (`trap_font_with_foreign_font_property_is_not_merged`, `trap_text_decoration_with_thickness_is_not_merged`); no test uses an uppercase property, so a solution matching the guard with case-sensitive `starts_with("font-")`/`starts_with("text-decoration-")` merges despite e.g. `FONT-SIZE-ADJUST`/`TEXT-DECORATION-THICKNESS` and still passes. Fix: add a trap with an uppercase foreign property (e.g. `FONT-SIZE-ADJUST:.5;` ahead of the font longhands) asserting no merge.
- T4: The prompt-listed CSS-wide keyword `initial` has no test (only `inherit`, `unset`, `revert`, `revert-layer`, `default` are covered), so a solution that fails to treat `initial` as CSS-wide is not rejected - a uniform set collapses via ordinary equality regardless, but a mixed set like `margin-top:initial;margin-right:2px;margin-bottom:3px;margin-left:4px` would be wrongly merged into an invalid shorthand and nothing catches it. Fix: add a uniform `initial` merge case and a mixed `initial`+ordinary trap.
- T8: `test.sh` runs only the two injected targets (`merge_longhand_ca1f67`, `merge_css_longhands_1371e8`) and never runs the crates' existing `tests/fixture.rs` suites, so regressions a solution introduces in shared symbols it edits (`visit_mut_simple_block`, `compress_simple_block`, `declaration.rs`, `minify`, `is_css_wide_keyword`, HTML `minify_css`/`minify_document`) to pre-existing minification are unobservable - no existing test can flip green->red because none is executed. Fix: have the harness also run the pre-existing `swc_css_minifier` and `swc_html_minifier` fixture suites (e.g. `cargo test -p swc_css_minifier -p swc_html_minifier`) so shared-symbol regressions are caught.
- T4: The comma-list zip for `transition`/`animation` is only tested where the count-driving longhand (`transition-property` / `animation-name`) is the longest list - every list test (`merge_transition_multiple`, `merge_transition_cycles_shorter_lists`, `merge_animation_multiple_with_cycling`) has driver length == max length, so no test exercises a NON-driver longhand longer than the driver. A solution that sizes the merged list by the MAX longhand length instead of the driver's length is therefore not rejected even though it produces non-equivalent, behavior-changing CSS (e.g. `transition-property:opacity;transition-duration:1s,2s;transition-timing-function:ease;transition-delay:0s` must fold to `transition:opacity 1s ease 0s`, but a max-length fold emits `opacity 1s ease 0s,opacity 2s ease 0s`, making opacity transition at 2s) - violating "It merges a full set only when the shorthand is equivalent". All three passing agents use `max()` for the item count and exhibit exactly this; the reference correctly uses `lists[driver].len()`. Fix: add a fixture where a non-driver longhand is longer than `transition-property` (and an `animation-name` analog), asserting only the driver-count items are kept (`.a{transition:opacity 1s ease 0s}`).

- The new test files and harness still carry comments that do not match the repo's fixture-test style (which uses no such narration) - `merge_longhand_ca1f67.rs` has a 3-line comment above `trap_uniform_default_keyword_merges`, `merge_css_longhands_1371e8.rs` has a 3-line comment inside `minify_html`, and `test.sh` is extensively commented throughout. Fix: strip all the comments from both new test files and from `test.sh`. (Carried over from prior review; still unresolved.)

Solution & Code: -
- S1: The author's `var()` guard `matches!(value, ComponentValue::Function(f) if f.name == "var")` compares the function name case-sensitively, but the CSS parser preserves function-name case (`syntax/mod.rs` does not lowercase) and CSS names are case-insensitive, so a value like `VAR(--x)` or `Var(--x)` is not recognized as a `var()` reference and the longhands are merged, violating the requirement that a `var()` value blocks the fold and producing cascade-altering output. Fix: match the function name with `f.name.as_str().eq_ignore_ascii_case("var")` (as the crate's own `is_css_wide_keyword` already does for keywords).
- S4: `crates/swc_css_minifier/src/compressor/merge_longhand.rs` carries a ~35-line module essay plus a doc comment on every fn/struct and inline rationale/ordering narration (e.g. "The order matters: ... folded first so that ...", "`grid-area` is tried first: when all four grid lines are present it is the shortest form"), a documentation density well above the terse sibling compressor modules (`length.rs`, `angle.rs`, `color.rs`, etc.). Fix: trim to the repo's compressor-module convention - keep only contract-level docs on public entry points and drop the author-rationale/ordering narration following the repo convention.

Other notes: -
- test.patch is not applying on the latest commit, resolve this issue.. test.patch must get applied on the latest commit. Also update the base commit to the latest for this problem.
- remove all the comments from the new tests and test.sh file

### Review 3

Bands: description 2, solution 2, tests 2

Problem Description: - P4: The prompt says the shorthand is written "taking each property's last value," but never states that a property's contributing value follows the cascade rather than pure source order - an `!important` declaration beats a *later* normal one of the same property (so `margin-top:1px!important;margin-top:2px` contributes `1px!important`, making the set mixed and unfoldable), while a literal "last value" reading takes the normal `2px` and wrongly folds a uniform-normal set; this exact case is graded (an important value overridden by a later normal one must not merge). Fix: add a sentence that each property's contributing value/importance is its cascade winner - an important declaration wins over a later normal one, and among equally-weighted declarations the last one wins.

Tests: - T4: The mixed CSS-wide-keyword trap uses only `inherit`; no test rejects merging a set that mixes `initial` with ordinary values (e.g. `margin-top:initial;margin-right:2px;margin-bottom:3px;margin-left:4px`), even though the exact-equivalence and mixed-keyword rules require it to stay unfolded - a solution whose CSS-wide keyword set omits `initial` folds it into the invalid `margin:initial 2px 3px 4px` and still passes. Fix: add a trap asserting a mixed `initial`+ordinary set is left unmerged (and, for parity, a uniform-`initial` case on a property where `initial` is not rewritten by another pass).
- T4: The "text-decoration is produced only when no other text-decoration property the form cannot represent is set" carve-out is tested only for `text-decoration-thickness`; `text-decoration-skip-ink` and `text-decoration-skip` are unenforced, so a solution that guards only `-thickness` merges `text-decoration-skip-ink:none;text-decoration-line:underline;text-decoration-style:solid;text-decoration-color:red` into `text-decoration:underline solid red` (dropping skip-ink) and passes. Fix: add traps with `text-decoration-skip-ink` and `text-decoration-skip` present asserting no merge.
- T4: The border-image blocker is tested only with the `border-image` shorthand (`trap_border_with_border_image`); no test covers a border-image longhand, so a solution guarding only the exact `border-image` name merges `border-image-source:url(x);border-width:1px;border-style:solid;border-color:red` into `border:1px solid red` (dropping the border image) and still passes. Fix: add a trap with `border-image-source` (or another `border-image-*` longhand) present asserting the `border` fold is skipped.
- T8: The pre-existing `swc_html_minifier` fixture suite runs in neither `test.sh` mode (base mode runs only `swc_css_minifier --test fixture`; new mode runs only the two injected targets), and the graded new mode runs neither crate's existing fixture suite, so regressions the solution's edits to `DefaultCssMinifier`/`minify_document`/HTML `MinifyOptions` (and the shared CSS symbols `compressor`/`visit_mut_simple_block`/`minify`/`is_css_wide_keyword`) introduce into existing HTML or CSS minification go unobserved. Fix: have the graded path also run `cargo test -p swc_css_minifier -p swc_html_minifier` (the existing fixture suites), not just the two injected targets.

Solution & Code: - S4: `merge_longhand.rs` is still over-documented relative to repo convention (the prior 35-line module essay, per-fn docs, and "order matters"/"grid-area is tried first" ordering narration are gone, but residual over-documentation remains): the module carries a `//!` module doc, 7 `///` doc comments, and 6 lines of inline cascade rationale (the "CSS cascade inside a block…" and "Importance is decided by the effective (winning) declaration…" comments), and the added `merge_longhands`/`merge_css_longhands`/`DefaultCssMinifier` option fields carry a further ~15 `///` doc lines, whereas every sibling compressor module (`length.rs`, `angle.rs`, `color.rs`, `time.rs`, `declaration.rs`, …) and the adjacent option fields carry zero `//!`/`///` docs. Fix: strip the module doc, the per-fn/field doc comments, and the inline rationale down to the terse contract-only style of the sibling modules.
- S3: the merge helpers (`merge_longhands`, `merge_four_sides`, `analyze`, `apply`, `build_box_value`, `reduce_all`, `uniform_css_wide_keyword`, etc.) are declared as `impl Compressor` methods taking `&self` but never read any `Compressor` state (the `options` gate is checked in `visit_mut_simple_block` before the call), so the receiver is dead threading. Fix: make them free functions in the module (drop the unused `&self`).

### Review 4

Bands: description 3, solution 3, tests 3

Other notes: Approved.
