# DESIGN.md — trustfall-edge-params

## 1. Title
Resolve tagged and variable values as `@fold`/edge parameters

## 2. Shape classification
- Shape: **O-Composite-add** (PLAYBOOK Pattern 12: "new feature spanning parser/compiler/VM/runtime"). Edge parameters are constants today; this threads variable- and tag-valued parameters through GraphQL parsing -> IR -> frontend type-check -> interpreter edge resolution.
- Pass-rate target: 15-20% band, tuned toward <=10% via the per-context grouping algorithm.
- Best agent: Vega/Mixed. Dominant verdict: MISSED_REQUIREMENT (grouping / per-context resolution) + INTEGRATION_ERROR (cross-subsystem wiring).

## 3. Public surface (query-language level; no new public Rust types except a directive name)
- New `@fromTag` directive usable on a query variable definition: `query Q($k: T @fromTag) { ... a @tag(name: "k") ... edge(param: $k) { ... } }`. The variable named `k` takes its value from the tag named `k`.
- Edge parameters accept `$variable` references (resolved from query arguments), not only literals.
- An edge parameter that resolves to a tag is evaluated per source vertex (the tag's value at that vertex), so the same edge can expand with different parameters for different vertices.
- Tag names and variable names share one namespace; `@fromTag` on a variable whose tag does not exist is an error; a non-`@fromTag` variable used where a tag exists with that name stays a normal variable.
- Behavior surfaces through the existing execution path (run a query, observe FieldValue outputs) -> tests assert outputs, no internal-type construction (no API-shape trap).

## 4. Canonical behavior
- Literal/variable parameters are constant across the query (variable resolved once from query args).
- `@fromTag` parameters are resolved per source-vertex from the tag; the public `Adapter::resolve_neighbors` is NOT changed (it still takes one constant `EdgeParameters`). Instead the executor groups source vertices by their resolved parameter values and calls `resolve_neighbors` once per distinct parameter set, then merges the neighbor streams back. This is the load-bearing algorithm and the difficulty source.
- A `@fromTag` tag from a non-existent `@optional` -> that source vertex expands as if the edge had no match (empty neighbors), consistent with optional-tag filter semantics.
- Type-check: the parameter's schema type must accept the variable/tag's type.

## 5. Blind-spot pre-empts (meta sentences)
- Per-context: "a parameter that comes from a tag is evaluated separately for each source vertex, so one edge can expand with different parameter values."
- Namespace: "a `@fromTag` variable and the tag it reads share a name; marking a variable `@fromTag` with no such tag is an error."
- Optional: "a tag from a non-existent `@optional` makes the edge produce no neighbors for that vertex."
- Codebase-inferable (<=1): variable resolution reuses the existing query-arguments map.

## 6. Description draft (meta, extend-style, <=200 words)
Lean on "edge parameters currently must be literals; allow `$variables` and, via `@fromTag`, tagged values; a tagged parameter is per-vertex." Frame as extending the existing parameter machinery. Drafted in Step 5.

## 7. File footprint (against real source)
| Action | Path | Raw delta | Reason |
|---|---|---|---|
| MODIFY | graphql_query/{query,directives}.rs | +90 | parse `$var` in edge arguments; parse `@fromTag` on variable definitions |
| MODIFY | ir/mod.rs | +70 | IREdge/IRFold gain `parameter_tags: BTreeMap<Arc<str>, FieldRef>` (and variable params resolved into EdgeParameters); serde/accessors |
| MODIFY | frontend/mod.rs + tags.rs | +150 | make_edge_parameters: resolve `$var` to a value or record a `@fromTag` -> tag mapping; type-check param vs tag/variable type; namespace + missing-tag errors; reference the tag via TagHandler |
| MODIFY | frontend/error.rs | +30 | new FrontendError variants (FromTagWithoutTag, edge-param type mismatch for tags) |
| MODIFY | interpreter/execution.rs | +140 | expand_non_recursive_edge + fold: when parameter_tags present, resolve per-context, group source vertices by resolved EdgeParameters, call resolve_neighbors per group, merge |
| MODIFY | interpreter/mod.rs | +20 | plumbing for the grouped resolution |
TOTAL est: ~500 raw / ~330-380 effective across 6-7 files. Olympus floor 400 effective is the RISK; mitigation = the grouping algorithm + per-context resolution + type-check are genuine distinct logic. Re-measure after the interpreter lands; if under, the @recurse-with-tag-param interaction and the variable/tag namespace edge cases add real depth (not padding).

## 8. Solution outline (helpers)
- parse_edge_argument(arg) -> EdgeArgument::{Literal(FieldValue) | Variable(name)} <- parser
- resolve_variable_param(name, query_args) -> FieldValue <- constant variable resolution
- register_fromtag_variable(var, tag_name, tags) -> FieldRef <- @fromTag -> tag reference + namespace/missing checks
- type_check_param(param_type, value_or_ref_type) <- frontend
- resolve_parameter_tags(ctx, parameter_tags) -> EdgeParameters <- per-context, executor
- group_contexts_by_parameters(contexts) -> per-group resolve_neighbors + merge <- the core algorithm

## 9. Test outline (oracle = numbers adapter, assert FieldValue outputs)
Path: trustfall_core/tests/edge_parameter_resolution_8c1f2a.rs. ~60 tests:
- variable as edge param (constant): multiple(max: $n) with $n supplied (8)
- @fromTag param: a tag feeds multiple(max: %tag) so different vertices expand differently (12)
- per-vertex distinctness: two source vertices with different tag values -> different neighbor sets (6)
- namespace + errors: @fromTag without a tag, type mismatch, tag-before-definition (8)
- optional tag param -> empty neighbors (4)
- grouping correctness: many vertices sharing/ not sharing param values, output order preserved (8)
- @recurse / @fold with a tagged param (6)
- existing literal params unaffected (regression) (6)

## 10. Forced bounds
EdgeParameters must be groupable (Ord on FieldValue exists). Tests run queries -> no closure bounds. IR parameter_tags needs serde/Ord like FieldRef.

## 11. Trap matrix
| # | Trap | Why hit | Pre-empt | Test |
|---|---|---|---|---|
| 1 | Treat @fromTag param as constant (resolve once) | agents reuse the variable path | "evaluated separately for each source vertex" | per-vertex distinctness tests |
| 2 | Break Adapter::resolve_neighbors signature | obvious but wrong | (left to the implementer; grouping is the intended path) | base adapters must still compile/pass |
| 3 | Optional tag param -> wrong (crash vs empty) | optional subtlety | optional sentence | optional-param test |
| 4 | Variable vs tag namespace confusion | shared namespace | namespace sentence | namespace/error tests |

Wrong Logic expected >=25% (the grouping is a real algorithmic correctness surface) -> O-Composite-add toward the hard end.

## 12. Tier + category
Olympus, **feature_request** (introduces a new `@fromTag` directive and a new parameter-resolution capability - edge parameters could only be literals before). NOTE: the platform category check OSCILLATES on this borderline feature - when feature_request is selected it suggests enhancement, and when enhancement is selected it suggests feature_request (it sees both the "extends edge params" and "new directive/capability" aspects). It is un-satisfiable by selection; the new-directive + new-capability nature makes feature_request the stronger fit. Bypass the category check (non-solvability, bypass-eligible).

## 13. Predicted pass rate
- Predicted: 5-12%. Cross-subsystem + the per-context grouping algorithm + namespace/type rules. Not 0% (variable params + the tag machinery are visible patterns); not >20% (grouping + per-vertex resolution are real misses).

## 14. Quality gate
- [x] Repo understanding 5/5 (4th trustfall feature)
- [x] Existing-PR check: #371 OPEN, no implementing PR (#12/#61/#396/#428/#598 are edge-param type-check/defaults/docs, NOT tag/variable values AS params). Not a duplicate of aggregates/lint/tag-export.
- [x] Shape O-Composite-add cited
- [x] Surface is query-language-level (no API-shape trap; no breaking Adapter change)
- [x] <=1 codebase-inferable (variable resolution from query args)
- [ ] meta <=200 words (Step 5)
- [~] LOC: ~500 raw sketched -> RISK on the 400-effective floor; the grouping algorithm is the distinct depth; re-measure and expand with @recurse-param + namespace depth if short
- [x] 4 traps with pre-empts + tests
- [x] category = feature_request (new @fromTag directive + new capability); platform category check oscillates feature_request<->enhancement, so bypass it
- [x] not pattern-followable (edge params are constants everywhere; making them resolvable is novel) / not in RULES used-features

## Why not a duplicate
Same-repo siblings: aggregates (dead), filter-lint (blocked), tag-export (compact). This is a distinct subsystem (edge-parameter resolution + a new directive + per-context grouping), reusing only the tag-reference machinery. No approved/in-flight trustfall problem touches edge parameters as tags/variables.

Predicted iteration cycles: 2-3.
