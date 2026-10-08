# DESIGN.md — trustfall-tag-export

## 1. Title
Export `@tag` values across `@fold` boundaries in the query frontend and interpreter

(Verb "Export", names subsystems: frontend tag resolution + interpreter fold execution.)

## 2. Shape classification
- Shape: **O-Composite-extend** (PLAYBOOK § Pattern 12: "refactor/extend existing aggregation across packages"). Extends the existing fold-output (`folded_values`) + tag (`imported_tags`, `TagHandler`) machinery to flow a tag the OTHER direction (inner fold -> enclosing/sibling scope) as a list.
- Pass-rate target: 25-30% band; tuned down toward ~10-15% via the list-nesting + optional + empty-fold edge cases.
- Best agent: Orion / Mixed.
- Dominant verdict: MISSED_REQUIREMENT (list-nesting depth, empty-fold default, @optional null) / INTEGRATION_ERROR (cross-component wiring).

## 3. Public API surface
No NEW public Rust types — behavior surfaces entirely through the existing query language + execution path (this is the fairness/anti-API-shape-trap choice). Observable surface:
- A `@tag` on a property inside a `@fold` may be referenced (via `%name`) by filters in any scope that ENCLOSES the fold's parent (currently rejected with `TagDefinedInsideFold`).
- At the use site the tag's value is the LIST of that property's values across the fold's elements; type gains one list level per `@fold` boundary crossed (inside the fold: `T`; one fold out: `[T]`).
- Empty fold -> empty list `[]`. Fold inside a non-existent `@optional` -> `null` (mirrors fold outputs).
- Usable in `one_of`/`contains` (and any operator) exactly like a variable of that list type.
- Frontend still REJECTS a fold-internal tag used INSIDE its own fold or a parallel (non-enclosing) fold (the existing `TagDefinedInsideFold` stays for the genuinely-illegal cases).

## 4. Canonical output form
- Exported list preserves the fold's element emission order (same order as a sibling `@output` on the same property).
- Empty fold -> `[]`; non-existent `@optional` fold -> `null`; both mirror `@output` exactly.
- Nesting: N enclosing `@fold` boundaries between definition and use -> N list levels.
- The tag value is computed once per fold (reuses `folded_values`), shared by all uses.

## 5. Blind-spot pre-empts (canonical sentences for meta)
- List-nesting: "the tag's value is the list of those values, gaining one list level for each `@fold` it is used outside of, exactly as a `@output` of the same property would."
- Empty/optional: "an empty fold exports an empty list, and a fold inside a non-existent `@optional` exports `null`, the same defaults `@output` uses."
- Iteration/order: "the exported values are in the fold's element order."
- Codebase-inferable (<=1): the #423 partial-fold optimization must be disabled when a tag is exported (visible in compute_fold's has_tag_on_fold_count guard) -- left inferable.

## 6. Description draft (meta.md) -- EXTEND-STYLE, lean on fold @output
Target 150-200 words. 3 short paragraphs: (1) the capability + that it mirrors a fold `@output` list; (2) list-nesting per fold boundary + empty/optional defaults; (3) what stays rejected. Frame everything as "like `@output`" to survive the necessary-info check (behavior is codebase-inferable from fold outputs, NOT a novel rule matrix).

## 7. File footprint (sketched against real source)
| Action | Path | Cur LOC | Raw delta | Reason |
|---|---|---|---|---|
| MODIFY | frontend/tags.rs | 111 | +70 | TagHandler: register fold-internal tags with their ComponentPath; on cross-fold reference, instead of TagDefinedInsideFold, record an EXPORT (fold eid chain + property) and return a list-typed ref |
| MODIFY | frontend/mod.rs | ~1300 | +90 | wire exported tags into the fold's component outputs (so folded_values collects them); compute the nested-list Type; thread through make_component/fold construction |
| MODIFY | ir/mod.rs | ~990 | +45 | represent an exported tag (e.g. ContextField carrying the fold eid chain + list-nested Type, or a new FieldRef variant `ExportedFoldField`); manual Ord/serde |
| MODIFY | interpreter/execution.rs | ~1300 | +70 | at filter resolution, read the exported tag's value from ctx.folded_values as a FieldValue::List (ValueOrVec->FieldValue); disable min_fold_size optimization when a tag is exported (extend has_tag_on_fold_count) |
| MODIFY | interpreter/mod.rs | ~700 | +15 | TaggedValue / DataContext plumbing if needed for the exported value lookup |
TOTAL est: ~290 raw / ~500-600 with the serde/Ord/type-inference boilerplate the change forces. NOTE: this is the RISK area -- must hit 400+ effective. If the sketch lands under floor, expand: support nested-fold export (2+ levels) fully + the @transform(count)-of-exported interaction. 5 files (>=3 floor).

## 8. Solution outline -- helpers (1+ per behavior)
- `register_fold_tag(name, field, path)` <- a @tag inside a fold records its defining ComponentPath
- `reference_exported_tag(name, use_path) -> (ExportedRef, levels)` <- cross-fold ref: compute list-nesting depth = use_path vs def_path fold-boundary count; lift TagDefinedInsideFold
- `nest_type(base: Type, levels: usize) -> Type` <- T -> [T] per level
- `add_tag_as_fold_output(fold, property)` <- ensure the tagged property is collected into folded_values (synthetic output name keyed by the tag)
- `resolve_exported_tag_value(ctx, fold_eid_chain, name) -> FieldValue` <- read folded_values, ValueOrVec::Vec -> FieldValue::List, null/empty defaults
- `fold_exports_a_tag(fold) -> bool` <- gate for disabling the #423 partial-fold optimization

## 9. Test file outline
Path: `trustfall_core/tests/exported_fold_tags_7d4e2a.rs` (collision-proof). Oracle = run queries through the numbers adapter (`__private`), assert `FieldValue` outputs (NOT internal types -> dodges the API-shape compile trap).
- Block 2: numbers-schema query helpers (execute_query -> sorted results).
- Buckets (~70 tests):
  - basic export: tag inside fold used in enclosing scope filter (one_of/contains) -> correct list (10)
  - list-nesting: 1 level [T], 2 levels [[T]] via nested folds (8)
  - empty fold -> [] ; fold in non-existent @optional -> null (8)
  - element order preserved; multiple uses of same tag; tag also @output (6)
  - filter semantics with the exported list (one_of, contains, =, is_null) (10)
  - still-rejected cases: tag used inside its own fold / parallel fold -> TagDefinedInsideFold/parse error (8)
  - #423 optimization disabled when tag exported (count-only fold still computes the tag list) (4)
  - base-regression sentinels: existing imported_tags (outer->inner) unaffected (6)
  - nested-fold + @transform(count) interaction (6)
- 5-axis: every meta sentence, the language-level surface, every solution branch (nesting/empty/optional/rejected), edge cases, the stated inverse (still-rejected).

## 10. Forced trait bounds
Tests run queries and assert FieldValue (no closures/generics forced). The risk is internal: the exported-tag IR representation must implement Ord/Serialize/Deserialize consistently (trustfall serializes IR for its .ron fixtures) -- forced by the existing FieldRef enum. Pre-empt: implement manual Ord like the existing FoldSpecificField.

## 11. Predicted trap matrix
| # | Trap | Why hit | Pre-empt (in meta) | Test |
|---|---|---|---|---|
| 1 | Export as scalar not list (forget nesting) | agents treat it like imported_tags (scalar) | "the value is the list..., gaining one list level per @fold" | list-nesting tests |
| 2 | Empty fold -> null instead of [] (or vice versa for @optional) | mirrors fold output subtlety | empty/optional sentence | empty + optional tests |
| 3 | #423 optimization drops the tag list (count-only fold) | the partial-fold opt skips output collection | inferable (leave) | optimization-disabled test |
| 4 | Lift TagDefinedInsideFold too broadly (allow illegal inner/parallel use) | over-broad fix | "stays rejected when used inside its own or a parallel fold" | still-rejected tests |

Wrong Logic expected moderate (list-nesting + defaults are MISSED_REQUIREMENT, not algorithmic).

## 12. Tier + category
- Tier: Olympus, sub-rank Good (target 600 raw). Category: **feature-request** (net-new query-language capability; "Export...").

## 13. Predicted Nova pass rate
- Predicted: 12-20%. O-Composite-extend is normally 25-30%, pulled down by the list-nesting depth + empty/optional defaults + the cross-component wiring. Sanity: not 0% (mirrors a visible pattern), not >30% (the nesting + optional defaults + #423 interaction are real misses).

## 14. Quality-gate checklist
- [x] Repo understanding 5/5 (3rd trustfall problem; architecture/subsystems/entanglement/test-framework/template all known)
- [x] Existing-PR check: `gh pr list -R obi1kenobi/trustfall --search "tag fold/tag outside/imported_tags"` -> #14 is the REVERSE (outer->inner, done), #113 is tag-on-fold-transform, #257/#258 optional-fold-tag fixes; NONE export an inner tag outward. Issues #341 + #130 OPEN, no linked PR.
- [x] Closest approved scaffolding: reuse trustfall-filter-lint harness (test.sh/Dockerfile); dasel-aggregation-functions for shape.
- [x] Title verb-led, subsystem-named
- [x] Shape O-Composite-extend cited
- [x] API surface = language-level (no new Rust public types -> avoids API-shape trap)
- [x] Canonical form: order, empty/optional, nesting spelled out
- [x] <=1 codebase-inferable (#423 disable)
- [ ] meta <=200 words (draft in Step 5)
- [x] footprint vs real files (frontend/tags.rs, mod.rs, ir/mod.rs, execution.rs read line-by-line)
- [~] LOC: ~290 sketched raw is UNDER comfort -> MUST expand to nested-fold + count-interaction depth to clear 400 effective; FLAGGED as the top risk
- [x] helpers 1:1 with behaviors
- [x] no fixpoint needed
- [x] test outline 4-block, FieldValue-oracle (no internal-type construction)
- [x] 5-axis coverage
- [x] forced bounds (Ord/serde on IR) documented
- [x] 4 traps with pre-empts + tests
- [x] category feature-request honest
- [x] not pattern-followable (no existing inner->outer export to copy; it's the novel direction)
- [x] not in RULES "Features already used"

## Why this is not a duplicate
Same-repo siblings: trustfall-fold-aggregates (DEAD: runtime @transform aggregation operators) and trustfall-filter-lint (static satisfiability analysis). This is a THIRD distinct subsystem: tag SCOPE/lifetime across fold boundaries (frontend TagHandler + interpreter folded_values), no aggregation and no static analysis. Different feature, different code paths. No approved/in-flight trustfall problem touches tag export.

## Top risk + mitigation
LOC floor: the core logic is ~290 raw, UNDER the 400-effective floor. Mitigation BEFORE coding tests: fully implement multi-level nested-fold export (each level a real list dimension) + the @transform(count)-on-exported and @optional-fold interactions, which are genuine orthogonal depth (not padding). Re-measure effective LOC after the frontend+interpreter wiring; if still under, this feature is too small for Olympus and I escalate (do not pad).

Predicted iteration cycles: 2-3.
