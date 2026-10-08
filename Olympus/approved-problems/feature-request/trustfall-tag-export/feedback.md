# trustfall-tag-export — feedback / decision log

## Origin
Third trustfall feature. Prior two: fold-aggregates (DEAD: plagiarism/derivative), filter-lint (complete+fair+solvable but blocked by the necessary-info structural conflict, bypass unavailable). User chose "stay in trustfall, EXTEND-feature" to dodge the necessary-info wall (extend-style descriptions are codebase-inferable -> terse -> pass the check).

## Feature
Export @tag values across @fold boundaries (issues #341 + #130, OPEN, no PR). A @tag inside a @fold becomes usable in the enclosing/sibling scope as the LIST of tagged values (one list level per fold boundary crossed), mirroring a fold @output. Extends frontend TagHandler (lifts TagDefinedInsideFold for the export case) + interpreter folded_values (collects the tag's property as a list) + IR (represents the exported ref).

## Status (2026-06-12)
- Step 0-1 done. DESIGN.md written (14 sections), feasibility CONFIRMED by line-by-line read of frontend/tags.rs, frontend/mod.rs, ir/mod.rs, interpreter/execution.rs (compute_fold 415-719). Clean base clone at worktrees/trustfall-tags @ f909e5c8.
- Existing-PR check: #14 reverse direction (done), #113 tag-on-fold-transform, #257/#258 optional-fold-tag; none export inner->outer. #341/#130 open, no PR. NOT a duplicate of the two dead/blocked siblings (different subsystem: tag scope/lifetime).
- Description planned EXTEND-STYLE ("like a fold @output") to survive the necessary-info check.
- Tests planned via the FieldValue execution oracle (run queries, assert outputs) - NOT constructing internal types - to avoid the statically-typed API-shape compile trap that bit filter-lint.

## TOP RISK (flagged at design gate)
LOC floor. The core logic sketches at ~290 raw / under the 400-effective Olympus floor. Mitigation is to fully implement multi-level nested-fold export + the @transform(count)-on-exported and @optional interactions (genuine orthogonal depth, not padding). If after the real frontend+interpreter wiring the effective count is still under floor, this feature is too small for Olympus -> escalate, do not pad. To be validated DURING the build (measure effective LOC after the wiring lands).

## Assumptions
- No new public Rust types (surface via the query language) - deliberate, to avoid the API-shape trap.
- Reuse trustfall-filter-lint test.sh/Dockerfile harness (Pattern A, lib-only build, __private feature, synthetic fallback).

## Implementation complete (2026-06-12)
- Built in worktrees/trustfall-tags @ f909e5c8. O-Composite-extend across frontend + IR + interpreter.
- IR: new FieldRef::ExportedFoldField variant + ExportedTag struct; IRFold.exported_tags. All 8 cross-crate match sites handled, no dead code (verified: fold_root_vid read via defined_at; clippy clean).
- Frontend: TagHandler tracks fold-internal property tags; reference_tag turns a cross-fold reference into an ExportedFoldField (lazy: only referenced tags collected, via record_available_exports/used_exports + a recursive finalize_exported_tags pass over the built IRQuery so references from any depth are known). Keeps TagDefinedInsideFold for parallel folds; added TagUsedBeforeDefinition for use on the fold's own source vertex (before the fold runs).
- Interpreter: compute_fold collects each exported tag's property across elements into folded_values under a `%`-prefixed key (stripped from user output); apply_filter reads it as a FieldValue::List; optimizer dynamic.rs narrows against the exported list (not a stub); #423 min_fold_size optimization disabled when a fold exports a tag.
- CORRECTNESS BUGS found+fixed during testing: (1) using an exported tag on the fold's source vertex gave a vacuous pass (value not yet collected) -> now rejected as TagUsedBeforeDefinition; (2) empty fold now correctly exports [] (excludes), verified via the oracle.
- 2 existing repo fixtures legitimately change (tag_from_inside_fold, duplicate_tag_with_parent_after_fold): those queries use `>` on what is now a list -> type error instead of the old "outside fold" error. Updated in solution.patch. All 871 lib tests pass.
- Tests: 15 oracle-based tests (run queries via interpret_ir on the numbers adapter, assert FieldValue outputs -> no internal-type construction, dodges the statically-typed API-shape trap). Cover basic export, list semantics/order, empty->[], multiple tags/folds, all three rejection cases (source-vertex, parallel, scalar-op type error), imported-tag regression. On BASE the tests compile (public API only) and fail naturally (export queries error) -> clean F2P.
- meta.md: 180 words, extend-style ("like a fold @output"), ASCII -> designed to pass the necessary-info check (behavior is codebase-inferable from fold outputs, not a novel rule matrix). Only describes tested behavior (no multi-level/optional claims that aren't tested).

## LOC reality (HONEST, flagged at design + confirmed)
- Solution: ~314 raw / 181 human-effective across 9 files. UNDER the 400 effective floor. Maximized legitimately (optimizer narrowing, recursive finalize, multi-level support) - tag-export is irreducibly compact (no new directive to register, unlike the @take/@skip example whose schema-registration bumped it over 400). User accepted submitting as Mars knowing this; expect a LOC revision request (the cited @take/@skip review got Revision, not reject, at 323 effective).
