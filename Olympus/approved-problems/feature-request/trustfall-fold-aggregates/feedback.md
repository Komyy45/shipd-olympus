# trustfall-fold-aggregates — feedback / attempt history

## Task summary
- Repo: obi1kenobi/trustfall @ f909e5c8f957ed7f7b58dd1a167ba3554ece13c1 (MIT/Apache-2.0, 2.7k+ stars, active)
- Tier: Olympus. Category: feature-request (net-new `@transform` operators + `target` argument).
- Shape: O-Composite-add — new feature spanning query-directive parsing, frontend/IR lowering, and interpreter execution. Target pass band 15-20% (user mandate: <=20%).
- Feature: 16 value-aggregation operators (`sum`...`midrange`) on `@fold @transform`, each with a `target` argument naming an integer property of the folded vertex.

## Engineering surfaces (why this is hard)
1. Cross-layer plumbing: `TransformationKind` (query AST) -> `FoldSpecificFieldKind` (IR, gains `ContextField` payload, loses `Copy`, needs manual `Ord` because `Type` is not `Ord` and `FieldRef`'s `Ord` delegates to the kind) -> execution.
2. Adapter-reachability trap: aggregate values need `resolve_property` over the folded elements, but the fold-specific compute path (`compute_fold_specific_field_with_separate_value`) and its call sites (sibling-tag filters in filtering.rs) have no owned adapter. Correct architecture computes aggregates at fold-collection time and caches them on `DataContext` (new `folded_aggregates` field threaded through all 10 constructors/serde).
3. Discovery completeness: cached aggregates must cover outputs + post-filters + tags referenced by parent-component vertex filters AND sibling folds' imported tags, or execution panics.
4. Optimization interaction: the partial-fold-expansion fast path (`get_min_fold_count_limit` guard) silently truncates folds; any aggregate observer must disable it or aggregates are computed over truncated elements.
5. Divergent empty/nonexistent semantics: empty fold -> per-operator identity defaults (sum 0, product 1, counts 0, rest null); nonexistent `@optional` fold -> null for ALL (mirrors existing count-transform comment in execution.rs).
6. Statistics edge semantics: population vs sample variance, Bessel correction, mode tie -> smallest, even-median mean, null-skipping everywhere, Float vs Int result typing.

## Why this is not a duplicate
Closest approved problems: `dasel-aggregation-functions` (Go, dasel query language aggregation funcs) and `expr-capture`/`expr-string-interpolation` (expr-lang reference engine). This task differs at the feature AND repo level: trustfall is a graph query engine; the work is not a registry of standalone functions but a directive-system extension that must thread a typed target reference through three compiler-ish layers (parse -> IR -> lazy interpreter) and interact with fold materialization, tag import/export, post-filtering, and a fold-truncation optimization. No approved problem uses trustfall or extends a query-directive IR.

## Pre-flight: existing-PR check (2026-06-12)
- GitHub search `repo:obi1kenobi/trustfall transform in:title` + keyword sweeps (`transform aggregate`, `fold sum`, `aggregation`, `median`, `variance`).
- Open issue #748 "Transform operations" literally requests "max/min, sum, average etc" — the real feature request this task is grounded in. It contains NO design spec beyond op-name suggestions, so meta.md remains the binding spec.
- Open issue #372 "Support additional @transform()'s" — same request class, no solution.
- NO PR implements fold value-aggregation. #617 (open) and #622-#628 (closed) are the separate "transform on properties" subsystem; #113 (merged, in base) is `@tag` on `@fold @transform`. Verdict: feature is unsolved publicly -> check PASSES.

## Validation log
- 2026-06-12: Reconstructed full solution (the original working diff was partially lost); all 53 new tests pass, all 871 base lib tests pass, full workspace compiles. solution.patch: 5 files, raw +551, hook human-effective 419 (above the 400 hard floor, BELOW the ~430 comfort margin — margin risk flagged; the breadth-heavy match arms amortize under the human re-count; the depth core is execution.rs at 157 eff).
- meta.md: 198 words (<=200 cap), ASCII-only, frontmatter complete. Description<->test alignment walked both directions; null-skipping, empty-fold identity defaults, nonexistent-optional nulls, Float/Int result split, emission-order first/last, Bessel/population split, and mode tie-break are all described AND tested.
- Known borderline-fairness items (accepted, documented): tests assert rejection is NOT `UnrecognizedDirectiveArgument` / NOT `UnsupportedTransformOperator` (negative assertions on error class). Defensible because meta declares `target` a recognized argument of `@transform` and declares the operator set; flagged for reviewer attention.

- 2026-06-12 Docker 4-cell matrix (fresh `git archive $BASE` contexts, `--network none --user 1000:1000`): tf-base base 871/871 PASS exit 0; tf-base new 53/53 FAIL exit 101; tf-sol base 871/871 PASS exit 0; tf-sol new 53/53 PASS exit 0. Both patches apply cleanly in both orders and reverse-unapply cleanly. JUnit XML emitted with testcase counts > 1 in all cells.

## Calibration result (2026-06-12, 10 local solver runs: 5 Sonnet + 5 Opus)
- **Pass rate 1/10 = 10%** (mandate <= 20% MET; solvability >= 1 MET). Median of successful runs: 6 files / 271 messages / 450 effective LOC (mandates >= 5 / >= 100 / >= 450 all MET).
- Dominant fair miss (8/10): tag-on-aggregate consumed by a sibling filter — agents compute aggregates for outputs/post-filters but fail to deliver the value through the imported-tag/filter machinery (the adapter-reachability surface). Near-miss scores 51-52/53. Surface is described in meta ("can be output, tagged, and filtered") -> fair, not a hidden requirement; not a 0%-trap (one pass). Per playbook this is the desired near-miss calibration; no de-trap needed at 10%.
- Secondary scatter: null-skipping/custom-adapter generality (solver-3, 14/53).
- No unfair fails (zero FAIL_TEST_MISMATCH; no base regressions in any run).

## Review record (olympus-review, 2026-06-12)
- Stage 0: issue #748 open requesting exactly these ops; NO PR implements fold value-aggregation (#617/#622-628 are the separate property-transform subsystem). No trustfall problem in approved-problems/ or in-flight problems/; closest approved feature dasel-aggregation-functions is a different repo AND different mechanism (standalone funcs vs directive-IR plumbing). Not a duplicate.
- Stage 1: full understanding; DESIGN.md absent (submission arrived as finished deliverables; noted, not blocking). Implemented fully, in scope, philosophy-aligned (maintainer invited the feature in #748), not trivial.
- Stage 2: no hard-reject reason fires (Rust, MIT/Apache, 2.7k+ stars, active, original, unsolved, above tier floor).
- Stage 3: meta.md 198 words, ASCII, frontmatter complete, plain prose, no headers/labels, backticks only on new API names, bidirectional alignment verified, <=1 codebase-inferable requirement (nonexistent-optional null mirrors existing count comment).
- Stage 4: Docker 4-cell (offline, non-root): base 871 PASS both states; new 53 FAIL pre / 53 PASS post. No tricks in test.sh; per-test synthetic fallback keeps F2P node IDs aligned; no weak assertions; no comments in test bodies; filename collision-proof.
- Stage 5: 5 source files (floor 3), raw +551, hook human-effective 419 (above 400 floor, below 430 comfort margin - flagged advisory); helpers extracted; conventions matched; no dead code/debug/AI markers; patch against BASE_COMMIT; source-only.
- Stage 6: all verification boxes ticked; category feature-request correct; solvability 1/10 = 10% (>=1 pass, <=20% mandate).
- VERDICT: ACCEPT. Quality 2, Difficulty 3 (genuine design decision: aggregates need the adapter where consumers have none -> fold-time computation + context cache; 8/10 strong agents near-missed its tag delivery path).
- Advisories (non-blocking): (1) effective LOC 419 margin is thin against a strict human re-count - if a human reviewer lands under 400, expand with an orthogonal surface rather than breadth; (2) negative error-class assertions (NOT UnrecognizedDirectiveArgument / NOT UnsupportedTransformOperator) are unusual but empirically harmless (0/10 runs tripped them) and defensible from the meta wording; (3) canonical Schema::ALL_DIRECTIVE_DEFINITIONS deliberately not extended (would force fixture churn; untested either way).

## Fairness verification (2026-06-12, adversarial 3-lens pass + empirical cross-check)
- Three independent adversarial verifier agents (hidden-requirement hunter, alternative-implementation attacker, error-class attacker) audited all 53 tests against meta.md and the pristine base commit. Verdicts: fair / fair-with-notes / fair-with-notes. ZERO violations.
- All exact numerics independently recomputed (divisors/multiples/bag families) - all correct. Integer asserts use lenient as_i64 (Int64 or Uint64 both pass); all float expectations dyadic-exact EXCEPT one (fixed below).
- FIXED: bag_average_divides_by_non_null_count pinned Float64(1.6) (non-dyadic; a Welford running-mean lands 1 ulp off and would unfairly fail). Switched the query to NullPair -> expected 3.0, dyadic-exact under any formulation, still proves divide-by-non-null-count. test.patch regenerated; changed test re-verified FAIL on base / PASS with solution; full suite 53/53.
- KEPT (documented borderlines): (a) six missing-target tests forbid UnsupportedTransformOperator - inferable from base convention (MissingRequiredDirectiveArgument used for missing `op` in the very function solvers edit); empirically 10/10 solver runs passed them across 4 distinct error-design vocabularies. (b) unknown_transform_op_is_rejected forbids UnrecognizedDirectiveArgument - cannot be relaxed (base emits exactly that class for this query, so a relaxed test would pass on base = vacuous); base's op-independent arg-name loop steers solvers correctly (9/10 passed; the 1 trip used per-op arg whitelisting). This is the submission's single codebase-inferable requirement (within the <=1 allowance).
- Adapter-generality (BAG_SCHEMA tests) confirmed fair: Schema::parse stores directive definitions uncritically on base, so the bag schema parses under any implementation; no schema-side change is required or rewarded.

## Assumptions / decisions
- Did NOT update `Schema::ALL_DIRECTIVE_DEFINITIONS` (would force edits to every valid_schemas test fixture; schema parsing stores directive definitions without validating against the canonical text, so the hidden tests pass without it).
- `@transform(op: "count", target: ...)` rejected as `UnrecognizedDirectiveArgument` (untested either way; count takes no target).
- Aggregate cache key: `(fold Eid, "suffix:target_field")`.
