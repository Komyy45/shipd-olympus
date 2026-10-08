# feedback.md - polars-sql-insert-update-delete-using

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh71qdj100wqmjqqk7t6q7r4718b3h55`
- Title: Add SQL INSERT, UPDATE, and DELETE ... USING data-modification statements
- Repo: pola-rs/polars @ `39fd098290f60a873779fb1e0f97de86efc2ef62`
- Language: rust
- Category: feature_request
- Status: accepted (version 7, review state `accepted_as_final`)
- Submitted: 2026-07-25
- Accepted: 2026-08-03
- Payout breakdown: `{"amount":350,"combinedScore":1,"computedAt":1785730628805,"max":350,"medians":{"files":4,"loc":1467,"messages":109},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.1,"passRateDefault":false,"passRateScore":1,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 1, solution 1, tests 1

Problem Description: - "A star, OLD.*, or NEW.* covers target columns; a correlated UPDATE/DELETE also exposes its source." reads two ways and `new_delete_using_returning_star` accepts one. I checked the other reading against Postgres 14: `DELETE FROM t USING s WHERE t.id = s.id RETURNING *` returns `id | val | id | sval`, both sides, and `UPDATE ... FROM` does the same. So a solver following Postgres fails a test the sentence does not rule out. Replace it with: "`*`, `OLD.*`, and `NEW.*` expand over target columns; in correlated UPDATE/DELETE, `RETURNING` can also reference source columns." (P4)

Tests: - Every failure comes out of test.sh as `<failure message="assertion failed"/>` with an empty body, so the XML never names the assertion that broke. I ran `test.sh new` on the clean tree with test.patch applied: 86 failures, 86 copies of that one string. The detail is already in the log the awk reads: after the `failures:` line libtest prints a `---- <name> stdout ----` block per failed test with the panic site and message. Buffer those blocks keyed by test name in the same awk pass and emit them as the `<failure>` body, escaping `&`, `<` and `>` first, since the `assert_same` message embeds a frame dump. Do the same for the runner-failure path so a compile error carries the compiler output instead of "runner produced no test results".

- Base mode runs only the three `base_*` tests this submission added to its own file ("3 passed; 86 filtered out"). polars-sql has 91 tests across 13 other files and none run, while solution.patch rewrites `execute_statement` and all of `execute_delete_from_table` in context.rs, turning DELETE from non-persistent into persistent. I ran those files with the solution applied and the 77 that build under default features all pass, so nothing is being masked, but this is not a regression check. Note the `base_` name filter is what excludes them, not the `--test` flag, since no existing polars-sql test is named `base_*` - so base needs two invocations: the existing targets with no name filter, then `--test dml_a7b160 -- base_`, with both merged into the report. (T1)

- The 28 `is_err()` checks are bare, so none of them says which error fired. The description lists six distinct error classes (multiple source matches, alias repeat or collision with the target, unknown or repeated column, non-target conflict key, wrong-width INSERT source, key proposed twice in a batch) and a solution that rejects the input for the wrong reason passes every one of these tests. Assert on a substring the description already plants, so the alias test looks for "alias" and the cardinality test for "more than one", which pins the right error without locking exact wording. (T3)

- The four gaps the verifier audit demonstrated are still open, and each lets a wrong implementation pass. Add one case each: a non-equi correlated UPDATE (`WHERE t.val > s.th`) with two source rows that both match one target row, expecting the cardinality error; two equi-joined source rows where the residual WHERE keeps only one, expecting success rather than an error; `UPDATE ... FROM s WHERE t.id = s.id ORDER BY id` with no LIMIT, expecting rejection, since both current negatives pair ORDER BY with LIMIT and LIMIT is refused on its own anyway; and one upsert asserted with `equals_missing` directly on the result instead of through `assert_same`, which sorts every column in `canon` and hides whether a fresh key was appended or prepended. (T3)

- The test file explains the review setup and comments far above this repo's norm. The header says "`base_*` tests exercise the statement-dispatch path the solution also touches" and "`new_*` tests ... fail on the clean tree" - that describes the base/new split, not the code. It also carries 166 comment lines and 26 `// ------` dividers; across all 13 existing polars-sql test files the highest is 10 comment lines (issues.rs) and none uses a divider. Drop the header block and the dividers outright: statements.rs, simple_exprs.rs and issues.rs all open straight into their `use` lines, and the test names already say what each case covers.

Solution & Code: - A correlated `UPDATE ... FROM` and an `INSERT ... ON CONFLICT DO UPDATE` both reorder the stored table, putting matched rows in front of untouched ones. I ran it: a table holding ids 1,2,3 updated on id=2 through `UPDATE t SET val = s.val FROM s WHERE t.id = s.id` comes back 2,1,3, and upserting id=2 plus a new id=9 comes back 2,1,3,9. The upsert case contradicts the description's own rule, since the new key is appended but rows 1 and 3 no longer stay ahead of the existing row 2. Both paths rebuild with `concat(vec![matched, unmatched, ...])`, so the matched block lands first; the `__dml_tid__` row index is already computed for the anti-join, so sorting on it before the write fixes both. No test catches this because `assert_same` sorts every column, which is the same blind spot as the append-order gap above, so the test and the fix need to land together. (S1)

- dml.rs opens with a 27 line module doc restating the task and narrating the join-and-rewrite design. The longest module doc in polars-sql/src is 7 lines (sql_expr.rs); subquery.rs has 4, function_registry.rs 1. Cut it to two or three lines naming the statements the module executes, matching subquery.rs, and move anything about the join-and-rewrite internals to a short comment on `correlated_pairs` where it applies. In the same pass, move `mod dml;` above `pub mod function_registry;` in lib.rs, where it belongs alphabetically. (S4)

Other notes: - The feature is much broader than what the maintainers said they would take. On issue #22185 ("Support MERGE and INSERT INTO ... ON CONFLICT for Polars SQL") alexander-beedie writes "DataFrames in general are not really designed for lots of row-wise inserts/modifications" and, on a SQL MERGE equivalent, "I don't see us covering much more than that". Cut the task down to the slice that issue actually asks for: INSERT with ON CONFLICT DO NOTHING / DO UPDATE and EXCLUDED, plus RETURNING over the written rows. Dropping correlated multi-source UPDATE/DELETE, the OLD/NEW images and bounded ORDER BY/LIMIT mutation still leaves enough work for the scope bar and lands much closer to something a maintainer merges.

### Review 2

Bands: description 1, solution 2, tests 1

Problem Description: - The error-token paragraph is the test matrix rather than a set of requirements. It lists the twelve exact substrings the suite's 32 token assertions match on, and eight rejection rules appear nowhere else in the description: batch duplicate keys, conflict key not a target column, source alias reuse, unknown written column, unknown assigned column, duplicate SET assignment, duplicate INSERT column, and tuple arity. A solver reading the first four paragraphs cannot tell those rejections are required and has to reverse-engineer them from error strings. "matched case-insensitively" also describes the checker rather than the engine, since nothing lowercases an error message anywhere in the implementation, only the test helper before its substring match. State the conditions that must be rejected in prose alongside the other requirements, and let the tests match a word that prose already plants. (P6)

- Two wording points in the opener. "Add data-modification statements INSERT, UPDATE, and DELETE with a USING clause" puts one clause on a list of three, but USING is only the correlated DELETE form and UPDATE uses FROM; name the forms instead. And "the result is the whole table" is only true without RETURNING, which the fifth paragraph then contradicts, so qualify it in place. (P4)

Tests: - The `"not supported"` assertion refuses the phrasing the repo already uses for this exact rejection. `execute_delete_from_table`, the function the solution replaces, says "DELETE does not support the USING clause" and "DELETE does not support the ORDER BY clause". Nova_7 and Nova_8 both wrote "does not support order by or limit" and each failed three tests on wording. Nova_8 passed the other 94 new tests and all 80 base tests, so a behaviorally complete solution was marked a failure by a substring. The token is named in the description, so it is derivable, but inverting the phrasing that sits in the function being replaced cost the closest run for nothing. Key the check on the clause names the statement rejects rather than on the negation wording. (T5)

- No test resolves an unqualified shared column inside a correlated WHERE, so the rule is only pinned on the SET side. Every correlated WHERE in the suite qualifies both sides (`t.id = s.id`, `t.val > s.th`, `dst.id = t.id + 1`), and `new_update_from_unqualified_prefers_target` puts the bare `val` in the SET expression while its WHERE stays fully qualified. An implementation that resolves target-first in SET and source-first in WHERE passes all 97 tests, though the description states the rule for the WHERE specifically: "The correlated WHERE can reference both target and source columns. An unqualified column resolves to the target if present, else a source". Add a correlated case where `t` and `s` share a column, the WHERE references it bare, and the two resolutions give different rows. (T4)

- Neither DELETE path has an order-sensitive assertion, though row order is now an explicit contract and the other three mutation families each got one (`assert_same_ordered` covers INSERT, correlated UPDATE and upsert). Separately, no plain UPDATE or DELETE uses a LIMIT larger than the number of qualifying rows, where the natural reading of "acting on its first n rows" is that all of them are affected without error. (T4)

- The test file comments about ten times as heavily as the repo's own: 139 comment lines across 1459, and 56 of the 100 tests open on an explanatory comment, where statements.rs has 5 comment lines total, simple_exprs.rs 5, issues.rs 10, and their tests open on none. Drop the ones that restate the assertion and keep the few explaining a non-obvious expected value.

Solution & Code: - The `"internal: missing affected rows"` guard cannot fire, since the branch reading it is entered only when RETURNING is present and both paths populate the value by then. `rewrite` also carries arms for `Rollup`, `Cube`, `GroupingSets`, `Lambda`, `Map`, `JsonAccess`, `InUnnest`, `Overlay` and `Convert`, none of which polars-sql handles at all (`sql_expr.rs` has no arm for any of them), so an expression containing one fails before the rewrite matters and the arms sit behind a catch-all that already covers them. And the write-back is silently skipped when the target is missing from the table map rather than reported. (S4)

- The two `.collect()` calls for the cardinality check run the correlated join eagerly and then again on the caller's collect, and polars-sql does not eagerly collect inside statement execution anywhere at HEAD. Materializing is probably unavoidable here, so a comment saying why would settle it. (S2)

### Review 3

Bands: description 1, solution 2, tests 0

Problem Description: - "Each rejection's message contains its condition's keyword above" does not say which words are the keyword or that they have to stay adjacent, and "keyword" reads as one word while fifteen of the twenty-four assertions need an exact multi-word phrase. The prompt's own vocabulary is also a wrong answer in one slot: paragraph 3 calls one condition "a written column unknown to the target" and the next "a key not a target column", and Nova_Nova_2 wrote "insert column 'nope' is not a target column" for the first, failing a test that wants "unknown" while a different test demands exactly "not a target column". State the required token beside each condition, or describe the conditions and let the tests match one distinctive word. (P4)

- Nothing says what a plain UPDATE or DELETE does with ORDER BY and no LIMIT. The reference silently ignores it while the correlated form errors, and no test pins the plain case, so both readings pass today. Say which is intended. (P5)

Tests: - `assert_err_mentions` does a plain substring match, so correct work fails on phrasing. "assigned more than once" took out eleven runs: the reference writes "column 'val' is assigned more than once" while every agent put the column name inside the phrase, for example "assigned column 'val' more than once". "unknown" caused all four failures in Nova_Nova_2 and "same conflict key" both in Orion_Nova_5, each raising the right error for the right reason. "named more than once", "not a target column" and the cardinality "more than one" are armed the same way. Match one distinctive word per condition, or allow an identifier inside the phrase, and fix all six in one pass. (T7)

- `new_delete_using_returning_empty_set` checks only the row count, so a zero-column frame passes, while its two siblings assert `out.column("id").is_ok() && out.column("val").is_ok()` and the description says an empty result keeps its columns. There is also no empty-RETURNING case for a plain DELETE. (T4)

- No DELETE path and neither bounded ORDER BY/LIMIT path has an order-sensitive assertion, though row order is an explicit contract and plain INSERT, correlated UPDATE and upsert each got one. Separately, the cast tests assert only `dtype().is_integer()` where the description says the value is cast to its target type, so the wrong integer width passes. (T3)

- One comment describes a form as one "the solution adds", framing this as a submission rather than a change to the repo, and the helpers carry six `///` doc comments where all thirteen existing polars-sql test files use none.

Solution & Code: - A plain `DELETE` against a CTE target silently fails to persist and returns Ok, because that path still uses `if let Some(slot)` with no else, while the same statement as an `UPDATE` errors "cannot persist UPDATE: '{}' is not a registered table". Alongside it, the plain DELETE path builds its `removed` frame even with no RETURNING, and `align_to_column`'s `None` branch is unreachable from all four call sites, since every caller passes a name already validated against the target schema. (S4)

Other notes: - Fixing the wording checks pushes this out of band: six runs fail on nothing but phrasing, and counting them with the existing pass gives 7 of 13, near 54 percent, above the 40 percent ceiling. The genuine difficulty is narrow, since the WITH-prelude dispatch separated the two solver families cleanly and the strict-cast cases caught a few more, so depth on that axis is the route back into band rather than difficulty from message text.

- Two items carried from earlier rounds are still open: the maintainer scope cap on issue #22185 ("I don't see us covering much more than that") and the unsettled overlap with kh71vyqnqfzpzjc3118cssvnw588sa0d on the upsert and RETURNING slice. Scope and harness are fine at 1502 added non-test lines loose and 1236 strict across 3 files, against 1283 and 1049 for the passing run.

### Review 4

Bands: description 3, solution 2, tests 1

Tests: The v4 suite is broad and fixes the previously reported brittle error assertions, empty RETURNING schemas, and several ordering cases. The reference passes the baseline, all 96 submitted tests, and six additional adversarial checks. However, T3/T4 still have concrete coverage gaps. There is no ON CONFLICT DO UPDATE case that verifies strict casting to the target type or rejection of an unconvertible assignment; every current upsert assignment is already target-typed, so removing the upsert cast path is not distinguished. Row-order coverage also misses unsorted plain UPDATE and DELETE targets and an upsert containing multiple fresh rows in non-sorted input order, allowing those paths to reorder rows despite the explicit contract. The target pre-mutation source rule is covered for UPDATE but not for DELETE FROM t AS dst USING t, leaving that DELETE-specific alias path unchecked. Please add direct cases for these behaviors. The compile/collection fallback in test.sh also reports compiler failures as <failure> with errors="0" instead of <error> with errors="1". Finally, the added Rust test file does not pass the repository’s cargo fmt --all --check gate. (T3, T4)

Solution & Code: The implementation is substantial, well-scoped, and passed the complete behavioral and adversarial reference matrix; I found no functional solution defect. However, the submitted context.rs and dml.rs changes do not pass Polars’ required cargo fmt --all --check CI step. Run rustfmt and regenerate the solution patch before resubmitting. (S2)

### Review 5

Bands: description 3, solution 2, tests 1

Tests: * Tighten `a_complete_tie_still_reports_both_alternatives` so the complete-tie case enforces deterministic tie ordering. The current test accepts either `find()` cause, allowing an implementation where `find()` disagrees with the reported or preferred alternative to pass. Assert the A-side/first cause according to branch order: `"first"` in forward order and `"second"` when reversed.

Solution & Code: * `preference_key` contains an unreachable `StatusCode::NOT_FOUND => 0` arm because `NotFound` is never a leaf. Remove it or document why it is retained as a defensive branch. This has no behavioral impact.

### Review 6

Bands: description 3, solution 2, tests 1

Tests: * Add a correlated `UPDATE ... FROM ... RETURNING *` test asserting that bare `*` returns exactly the target table's columns, with no source columns. Bare-star expansion is currently untested in the `FROM` context, so an implementation that includes source columns could pass despite the target-only contract.
* Add `ON CONFLICT (k) DO UPDATE SET` rejection tests for both an unknown assignment column and a duplicate assignment column. Assignment validation is covered for plain `UPDATE` but not the `DO UPDATE` path, allowing that path to accept invalid assignments undetected.

Solution & Code: * `align_to_column` contains a dead `None` branch because the column has already been validated against the target schema. Remove the branch or replace it with `unreachable!()` to reflect the established invariant.

Other notes: The tests are the major blocker as they are spec gaps.

### Review 7

Bands: description 3, solution 3, tests 3

