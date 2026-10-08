# feedback.md - biome-incremental-json-reparsing-that-reuses

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh7cd8ckvs82b8kk68h0r517ds89gfa3`
- Title: Incremental JSON reparsing that reuses the previous syntax tree
- Repo: biomejs/biome @ `d97fffe0aba04cddec66943d6bff3e99d440b451`
- Language: rust
- Category: feature_request
- Status: accepted (version 6, review state `accepted_as_final`)
- Submitted: 2026-07-02
- Accepted: 2026-07-12
- Payout breakdown: `{"amount":371,"combinedScore":0.9629629629629629,"computedAt":1783857031327,"max":375,"medians":{"files":5,"loc":1458,"messages":271},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":260,"passRate":0.1,"passRateDefault":false,"passRateScore":1,"rubricScore":0.8888888888888888,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 2, solution 1, tests 1

Problem Description: - P4: The problem does not specify which crate the shared infrastructure should reside in. Given Biome's crate layout, there are several plausible candidates (biome_parser, a new crate, etc.), and an incorrect placement would prevent the tests from compiling even if the logic is correct.
- P6: The problem names the exact ReparseStrategy enum variants (Unchanged, Token, Node, Full) and their is_incremental() contract. Because the tests hard-check these variant names, the description prescribes the implementation rather than the behavior. Describing the strategies functionally (e.g., "no change", "single token rebuilt", "enclosing node rebuilt", "full document rebuilt") without fixing the identifiers would be less prescriptive while remaining testable.

Tests: - Remove the entire long opening comments in both the tests.
- Remove all the comments in the code as they don't match repo at all.
- T5: The test nested_edit_reuses_the_smallest_enclosing_structure asserts changed.len() < doc.len(), requiring the changed range to be strictly smaller than the whole document for a localized edit. The problem implies this through the word "localized" but never states it as an explicit contract on the changed_range return value. Consider either stating the changed_range semantics explicitly in the problem, or relaxing this assertion to only verify non-emptiness, leaving the upper bound to the correctness check already performed by dump_tree comparison.
- T8: Both the Python and awk report generators emit only `<failure message="assertion failed">failed</failure>` for each failing test, dropping the actual Rust assertion message and panic location. The raw output is printed via `cat "$RAW"` before the report is generated, so the details are not lost for interactive runs, but automated consumers that parse only the JUnit XML will see no actionable failure information. Consider capturing the raw output around each failing test name and including it in the failure element body, or at minimum piping the relevant libtest output into the element.

Solution & Code: - S2: shifted() on ParseDiagnostic shifts both advice_offset and each Detail span by delta. When advice_offset is Some (set by set_location_offset, used for embedded-language diagnostics), the displayed detail location becomes detail.span + advice_offset + 2*delta instead of the correct detail.span + advice_offset + delta. The test suite does not exercise this path (all test diagnostics come from top-level parsing where advice_offset is always None), so the bug passes the tests but is a latent correctness defect for embedded-language diagnostics.
- S3: Reparse<L>::into_root() is a public method that is never called by anything in the patch. JsonReparse::into_parse() and GraphqlReparse::into_parts() are also public methods outside the specified API surface with no callers. These add unnecessary public API without serving the task.
- S4: In shifted(), the advice_offset is shifted by constructing a zero-length TextRange (TextRange::at(offset, TextSize::from(0))) and calling shift(...).start(). A direct numeric shift of the TextSize value would be simpler and clearer.
- S4: reparse_sequence with an empty edits slice performs a full reparse of the unchanged text and reports ReparseStrategy::Full. reparse_multi with an empty slice returns Unchanged. The behavioral inconsistency is unexplained, and returning Full for a zero-edit sequence is counterintuitive.

### Review 2

Bands: description 3, solution 3, tests 2

Tests: - T8: The JUnit failure elements in test.sh still emit only `<failure message="assertion failed">failed</failure>`, dropping the actual Rust panic message. The raw output is printed to stdout before report generation so interactive runs preserve context, but automated consumers reading only the XML lose the specific assertion details. This was flagged in the previous review and has not been addressed.
- The GraphQL Reparser implementation does not override is_relexable_token, so all GraphQL edits that would be token-level in JSON instead go through the node strategy. The new test strategy_distinguishes_no_change_reuse_and_full_reparse verifies that three strategies are distinct without naming them. However, there is no test that verifies a string edit inside a GraphQL field name goes through the node path (rather than silently falling back to full). Adding a test that asserts reused() is true for such an edit and that changed_range is smaller than the document would close this gap without requiring variant names.

Other notes: While making the changes, do address suggestions in Test fairness check if they are valid

### Review 3

Bands: description 3, solution 3, tests 2

Tests: T4 (GraphQL batch-edit diagnostics): The GraphQL `multi_edits_reuse_the_untouched_definition_between_them` and `a_sequence_of_edits_matches_a_full_reparse_of_the_final_text` tests assert text and token-dump equivalence but do not compare `diagnostics()` against a fresh parse. The equivalent JSON batch tests (`multi_edits_at_both_ends_match_a_full_reparse`) do perform this check. Since "diagnostics identical to a fresh parse" is a stated requirement for all helpers, this is a gap in coverage for the GraphQL `_multi` and `_sequence` paths.
- The no-op assertions in `no_op_edit_leaves_the_tree_unchanged` (JSON) and `a_no_op_edit_leaves_the_tree_unchanged` (GraphQL) previously checked `changed_range().len() == 0` and this was removed. A no-op edit rebuilds nothing; asserting the rebuilt range is zero-length is a direct behavioral check that flows from the problem description's statement that the result "reports... the rebuilt range". Similarly, `an_empty_sequence_returns_the_previous_tree_unchanged` no longer asserts a zero-length changed range. These should be restored.
-

Other notes: Address above things carefully and this should be good to go.

### Review 4

Bands: description 3, solution 3, tests 2

Tests: - Every JSON test uses JsonParserOptions::default(). JsonParserOptions has allow_comments, allow_trailing_commas, and allow_metavariables fields that materially affect parsing. The solution's relex_single_token creates a Lexer via Lexer::from_str without applying the stored options, meaning a comment token inside a JSONC file with allow_comments enabled would fail to relex correctly while a full reparse would succeed. This is a real correctness risk for a feature the problem explicitly names ("the JSON helpers also accept parser options"). At minimum one test with allow_comments or allow_trailing_commas enabled should verify that the incremental result equals a fresh parse, and that the token dump and diagnostics match. This is blocking.
- The existing GraphQL tests only edit tokens inside existing definitions. Inserting or removing an entire definition (e.g., appending a new query operation, or deleting one of several) is structurally analogous to the JSON member/element tests and is implied by the problem's statement that "a GraphQL definition" is a self-contained localized unit. That said, the dump-tree equivalence check in check() ensures any such edit produces a tree identical to a fresh parse, so correctness is not at risk. Adding these cases would strengthen test coverage

Other notes: You've addressed most of the comments, address above things with tests and these are from test fairness suggestions, so next time while working look at the suggestions and work on them if they are valid.

### Review 5

Bands: description 3, solution 3, tests 2

Tests: Minor nit is to add a test to cover a JSON and GraphQL `_multi` no-op case. Non blocking.
