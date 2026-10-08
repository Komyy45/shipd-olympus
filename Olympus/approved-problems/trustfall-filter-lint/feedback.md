# trustfall-filter-lint — feedback / decision log

## Origin
Replacement for trustfall-fold-aggregates (flagged derivative of an older platform submission, 2026-06-12). Feature pivot within the same repo per explicit user choice ("#375 filter lint"). Repo reuse is allowed; the FEATURE is new (static satisfiability analysis vs runtime aggregation).

## Assumptions / decisions (autonomous one-shot mode)
- Workspace layout: kept this workspace's established layout (worktree at Instructions/worktrees/trustfall, problems at Instructions/problems/) matching the prior reviewed problem, instead of creating a parallel root-level tree.
- BASE_COMMIT reused: f909e5c8f957ed7f7b58dd1a167ba3554ece13c1 (same as prior problem; repo active, commit recent).
- Shape: O-Algorithm-correctness (8% band) — the satisfiability matrix + engine-semantics grounding is a correctness trap, not a pipeline or composite feature.
- Feature scope: value-free symbolic analysis only (same-operand pairs + operand-independent null rules). Issue #375's literal "= $foo vs = $foo2" example needs variable VALUES and is undecidable symbolically — out of scope by design; issue is inspiration, not binding spec. #347's fold-count-on-mandatory-edge rule also needs values — dropped.
- Oracle: the engine itself (filtering.rs/execution.rs). Key oracle-derived facts locked before design: equals(null,null)=true; orderings/string-ops/contains reject null on either side; one_of can match null via null-in-list; not_* ops are exact complements (not!(...) dispatch); tagged filters pass vacuously on TaggedValue::NonexistentOptional (filtering.rs apply_filter_op_with_tagged_argument); unary filters pass vacuously within nonexistent optionals.
- Diagnostics: one per conflicting pair, query-order pairing, unsatisfiable-before-redundant precedence, full deterministic ordering documented.
- Exemption rule E1 (optional-scope tag operands never reported) is the architectural depth surface — requires cross-component optional-reachability analysis.
- Test filename: filter_satisfiability_lint_4b8e1f.rs (collision pre-check passed).
- Dockerfile/test.sh: reuse prior validated trustfall harness (Pattern A, bash-regex JUnit runner with per-test build-failure fallback).

## Why this is not a duplicate
See DESIGN.md final section. Closest: dead same-repo sibling trustfall-fold-aggregates (runtime directive feature; zero rule overlap) and dasel-aggregation-functions (different repo/mechanism). No approved or in-flight problem does query satisfiability analysis.

## Attempt history
- 2026-06-12: Design phase complete (DESIGN.md, 14 sections, self-audit green). Deliverables next.

## Build log (2026-06-12)
- Implemented in fresh clone worktrees/trustfall-lint (original worktree left untouched; destructive reset declined by permission policy - logged, clone used instead).
- LOC discipline: first cut (symbolic tier only) measured 255 human-effective vs 400 floor -> expanded with the value-aware tier (lint_query_with_variables / lint_with_variables) per the mandate (orthogonal surface, not padding): equality-decides rule, disjoint one_of, integer-gap-aware bound emptiness, domination (tighter bounds, one_of subsets, prefix/suffix/substring extension), single-filter always-empty checks. This is also the literal ask of issue #375 (its examples need variable values). Final: 774 raw / 471 human-effective / 8 files (hook-measured).
- Engine-soundness decision: interpreter/filtering.rs comparison helpers widened pub(super) -> pub(crate) and module exposed pub(crate) so the lint evaluates values EXACTLY as the engine does (equals coercion, null behavior). Every lint rule oracle-derived from filtering.rs/execution.rs semantics; key facts: equals(null,null)=true, orderings/string/contains reject null on either side, one_of matches null via null-in-list, not_* are exact complements, tagged filters pass vacuously on NonexistentOptional.
- Soundness subtleties encoded (and tested): = implies <=/>= only for non-nullable operand types (null operand satisfies = but fails orderings); <=+>= satisfiable; self-comparison not_has_prefix satisfiable via null; bound implication at equal values only strict->inclusive; one_of overlap vs subset distinction.
- meta.md: 392 words - API-heavy band per DESCRIPTION.md "API-heavy / spec-like 200-450 (hard ceiling ~450)"; the 200-word Olympus figure applies to non-API-heavy features. Logged as a decision since the prior problem used 198.
- test.sh: same validated bash-regex JUnit runner; no __private feature needed (lint tests are schema+parse only); 101-name synthetic fallback for compile-fail-on-base.
- Local 4-cell matrix: base-base PASS (871), base-new FAIL (ec=1, 101 synthetic failures), sol-base PASS, sol-new PASS (101); both apply orders + clean unapply verified from pristine archive clone.

## Calibration + fairness resolution (2026-06-12)
- 20 local solver runs total (10 meta-only + 10 directed/probe). Solvability MET: solvers 17,18 both 104/104.
- Difficulty: HARD O-Algorithm-correctness. Meta-only 0/10 (opus 103/104 miss only the contains-null Wrong-Logic trap; sonnet 84/104 miss a broad fair swath). Careful agents pass (2/4). Lands in the 8% band, solvable.
- Two statically-typed API fairness pitfalls found via the solver runs and FIXED (would have caused unfair universal compile-fails):
  1. Test asserted by constructing LintDiagnostic literals -> pinned incidental field types (String vs &'static str) and broke under #[non_exhaustive]. Rewrote assertions to compare a PROJECTION via the public fields (Display tolerates String/&str/Arc<str>; field reads tolerate non_exhaustive). Logic + named LintKind variants still pinned. Added one fair meta clause: both types derive Debug/Clone/PartialEq/Eq.
  2. `lint`/`lint_with_variables` input type ambiguous ("already-parsed query" = IRQuery or IndexedQuery). 11/13 agents chose IRQuery; switched the public API to &IRQuery (consensus + simpler) and NAMED `IRQuery` in meta to close the ambiguity.
- Soundness: adversarial 3-lens audit found + fixed a real false positive (contains with a null operand: engine contains(x,null)=one_of(null,x) is true for a list holding null, so the filter is satisfiable - was wrongly reported always-empty). Split rejects_null_property (is_null pairing, keeps contains) from rejects_null_operand (always-empty path, excludes contains). Re-audit: SOUND, zero remaining issues.
- KEEP the contains trap: documented in meta, sound, fair, and demonstrably passable (solvers 17,18). It is the load-bearing O-Algorithm-correctness Wrong-Logic differentiator; removing it makes the problem too easy for strong agents.
- Final: 8 files, raw 786 / human-effective 475 (hook), 104 hidden tests, meta 413 words ASCII. Docker 4-cell green offline+non-root, both apply orders.

## Review record (olympus-review, 2026-06-12) — ACCEPT
- Stage 0: issue #375 OPEN, 0 comments, no linked PR. PR #429 ("impossible filter tests") is 1267 lines of .ron fixtures, ZERO .rs analysis code -> not a competing implementation. #423/#425/#134 unrelated (optimizer hint / negative tests / arg-name errors). No trustfall problem in approved-problems/. Sibling trustfall-fold-aggregates is a DIFFERENT feature (runtime aggregation directives vs static analysis), dead/never-approved. Repo reuse allowed. Not a duplicate.
- Stage 1: fully implemented, in scope, philosophy-aligned (maintainer-opened feature request), not trivial. DESIGN.md removed from folder for compliance (approved problems carry only 5 deliverables + 2 tracking files); design record retained in this feedback.
- Stage 2: no hard-reject reason (Rust, MIT/Apache, 2.7k stars, active, original, unsolved, above floor).
- Stage 3: meta 413 words (API-heavy band, hard ceiling 450), ASCII, full frontmatter, 3 plain paragraphs, no headers/labels, backticks only on API/operator tokens. Bidirectional alignment verified by the completeness audit (every rule tested; every test traces to a meta sentence). <=1 codebase-inferable (operator-name strings <-> operation_name()).
- Stage 4: Docker 4-cell green offline+non-root: base PASS 871 both states; new 104 FAIL pre (ec=1, 101 synthetic) / PASS post. Repo framework (cargo test), conventional tests/ location, per-test synthetic fallback keeps F2P aligned, no test.sh tricks, no weak assertions (is_err() on parse-error is the correct non-over-specified check), no comments in test bodies. Projection-based assertions avoid the statically-typed API-shape hidden-requirement trap.
- Stage 5: 8 source files (3 modified, 5 new), 786 raw / 475 human-effective LOC (hook) - above 400 floor with margin. No dead code (audit: every rule used+tested), no debug, no AI markers, 124 doc-comments (///,//!) matching trustfall convention, zero inline // slop. Source-only patch vs BASE_COMMIT. Adversarial 3-lens soundness audit + re-audit: SOUND, zero false positives.
- Stage 6: category feature-request (net-new public module/types/fns) correct. Solvability MET (solvers 17,18 -> 104/104). Solution is a real analysis, not a workaround.
- VERDICT: ACCEPT. Quality 3, Difficulty 3 (genuine design decision: satisfiability matrix grounded in the engine's exact null/coercion/vacuous-pass semantics + cross-component optional-reachability; the contains-null Wrong-Logic trap is a real correctness subtlety, documented and demonstrably passable).
- Advisory (non-blocking): meta is dense/spec-like, but within the allowed API-heavy band for an O-Algorithm-correctness correctness-matrix feature; every sentence names a tested rule, no fluff.

## Platform alignment-check fix (2026-06-12)
- Platform "Problem and tests are aligned" AI check: 1 WARNING + 1 OK-advisory. Both addressed (meta.md only; no test/solution/Docker change):
  1. WARNING (interface): meta said value-aware fns "take a map of variable values" without the concrete type; tests use `&BTreeMap<Arc<str>, FieldValue>`. Same statically-typed API-shape cliff class as the earlier fixes. FIX: named `BTreeMap<Arc<str>, FieldValue>` in meta (fair API spec). Matches test helper exactly.
  2. OK/advisory (dedup): added clause "Each pair yields at most one diagnostic: a value-based verdict applies only when no value-independent rule already covers the pair." Accurate to walk.rs (pair_verdict().or_else(value_pair_verdict)).
- meta now 436 words (band 200-450), ASCII. Behaviors section was already OK per the check.

## Platform check round 2 + harness fix (2026-06-12)
- "Problem and tests are good quality" check returned ERROR + warnings. Fixes:
  - ERROR (lint_with_variables never tested -> a solution could omit it): added lint_with_variables_reports_value_conflicts_on_pre_parsed_queries + lint_with_variables_still_applies_value_independent_rules (both call lint_with_variables on a parse_to_ir IRQuery + BTreeMap). Both passing solvers (17,18) already implement it.
  - WARNING (parse propagation only is_err): parse_errors_propagate_unchanged now asserts the lint_query error equals the direct frontend::parse_to_ir error (Debug-equal) -> verifies "unchanged" without pinning a specific FrontendError variant (stays fair).
  - WARNING (Int64/Uint64 coercion unstated): removed equality_coerces_across_integer_representations test (was an unstated engine-coercion requirement). identical_equality_values_redundant keeps same-type coverage.
  - WARNING (exact Vid values): added one meta clause documenting that a vertex's vid is its query position numbered from 1 -> converts the assumption from inferable to stated.
- "only necessary information" check (medium/low, non-blocking): trimmed meta - removed the derive clause, "mapping variable names to values", and "the operation named in both fields". Kept "parse errors propagate unchanged" (it is a described+tested contract).
- Test count 104 -> 105. meta 437 words ASCII (band 200-450).
- HARNESS BUG (mine, not the problem's): the solver-grading script shared one CARGO_TARGET_DIR across clones -> cargo linked cached libs across different solver solutions -> contaminated grades (the inflated "104/104" for 17,18 earlier). Fixed to per-clone target dirs; clean re-grade in eval-results.md Round 4. Clean result: solver-17 = 105/105 (solvability MET), opus reliably 104/105, ~8% full-pass. Conclusion unchanged.

## Description-quality check (over_specification) — resolved by trimming meta (2026-06-12)
- Check FAILed with 4 over_specification comments. Verified all 4 against the test file: GENUINELY untested (the solution does each, but no test asserts it). So contesting would concede; trimmed meta to match tests (meta.md only, no test/solution/Docker change):
  1. "float and string bounds are dense" -> "string bounds are dense" (no Float64 bound test; string density IS tested).
  2. "has_prefix/has_suffix/has_substring operands extending another" -> "has_prefix or has_substring operand extending another" (has_suffix dominance untested; prefix+substring tested).
  3. "null operand on an ordering or string operator" -> "null operand on an ordering operator" (string-op null-alone untested; ordering tested; contains-satisfiable clause kept, it IS tested).
  4. "(is_null/is_not_null included)" -> "(including is_null)" (value-eq with is_not_null untested; with is_null tested).
- Solution still performs the trimmed behaviors (sound, harmless) but they are now neither described nor tested -> compliant with bidirectional alignment ("neither pins nor describes an untested nuance"). Reference solution still 105/105; meta 436 words ASCII. Contest NOT used (findings were correct).

## Solution-quality check (FAIL: comprehensiveness 1/3 + robustness) — fixed (2026-06-12)
Two gaps the reviewer found, both addressed at the code level:
1. Fold-count self-tags not handled (only property self-tags were). FIX: introduced `SelfKey { Property(vid, name) | FoldCount(eid) }` threaded through the walk, so `is_self_comparison` recognizes a fold-count filter whose operand is a tag of that same fold's count, symmetric with property self-tags. The FoldCount arm IS live - exercised by valid cross-fold count-tag comparisons (verified it parses), where it correctly returns false (different folds are not self). The self-TRUE case is currently unreachable because trustfall's parser rejects tagging a fold's count and filtering it by that tag in the same scope (UndefinedTagInFilter), so it has no direct test; the cross-fold test `cross_fold_count_tag_is_not_self_comparison` covers the reachable path and guards against conflating different fold counts.
2. Value-aware API not defensive against invalid variable values (raw FieldValues fed to runtime comparison helpers could hit unreachable!() and panic). FIX: `operand_value` now validates each supplied value against the variable's declared type via `Type::is_valid_value`, ignoring a wrong-category value (treated like an unspecified variable) so it never reaches a comparison helper. Null is explicitly allowed regardless of the variable's nullability, because the helpers handle null and a null operand is itself a reportable always-empty case (keeps the documented null-operand rule working). No hidden-requirement TEST was added for the invalid-value behavior (it is not in meta and a naive solver would panic on it -> unfair); the fix is defensive code the reviewer asked for, and the valid path is exercised by every value-mode test.
- Result: 106 tests (105 + cross-fold), all pass; lib 871/871 unchanged; solution 809 raw / 487 effective LOC across 8 files.
