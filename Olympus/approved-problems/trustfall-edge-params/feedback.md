# trustfall-edge-params (issue #371) - strategic notes

## Feature
Resolve `$variable` and `@fromTag`-tagged values as edge parameters (today edge
parameters must be literals). Shape: O-Composite-add (parser -> IR -> frontend
type-check -> interpreter edge resolution). Load-bearing difficulty: a tagged
parameter is resolved **per source vertex**, so the executor must group source
vertices by their resolved `EdgeParameters` and call `resolve_neighbors` once per
distinct set, then merge in source order - WITHOUT changing the public `Adapter`
trait.

## Why this is not a duplicate
Same repo as trustfall-tag-export (#341, compact, separate submission) and the
dead aggregates / blocked filter-lint attempts. This is a distinct subsystem:
edge-parameter *binding* (variables + a new `@fromTag` directive + per-context
grouping in the interpreter), reusing only the tag-reference machinery. No
approved/in-flight trustfall problem touches edge parameters as tags/variables.
Existing-PR check: #371 is OPEN with no implementing PR; #12/#61/#396/#428/#598
are edge-param type-check/defaults/docs, NOT tag/variable values AS parameters.

## Design decisions (logged)
- **Zero fixture churn.** Parser keeps `arguments: BTreeMap<_, FieldValue>`
  (literals only) and adds a separate `variable_arguments` map, both
  `skip_serializing_if` empty. Changing the wire format of `arguments` broke 204
  fixtures; the two-map split keeps every existing `.ron` fixture byte-identical.
- **No Adapter-trait break.** `resolve_neighbors` still takes one constant
  `EdgeParameters`. Per-vertex tag values are handled by grouping source vertices
  in the executor (`resolve_neighbors_grouped_by_parameter_tags`).
- **Scope of tagged params.** Supported on plain and `@fold` edges (the grouped
  resolver is shared by both). Recursive edges with a tagged parameter are a
  frontend error: recursion output ordering across grouped roots is an
  implementation detail and would make any test of it unfair. Variable params are
  supported everywhere (root/edge/fold/recurse) since they are constant.
- **Type-check** uses `equal_ignoring_nullability` (a null/absent tag is handled
  at run time, not rejected at compile time).
- **`@fromTag(name:)`** decouples the variable name from the tag name; default is
  the variable's own name. Tag/variable share one namespace.

## LOC
604 raw / 418 human-effective across 7 files (effective_loc_check.py). Over the
400 floor; padding-floor 42 confirms genuine cross-subsystem logic, not breadth.

## Validation
- 871 lib tests pass on base and solution (zero regressions, zero fixture churn).
- 4-cell matrix green: base+base PASS(871), base+new FAIL(exit 101, 20/23 fail;
  3 passing are literal-param / plain-var-def regression guards), solution+new
  PASS(23), solution+base PASS(871).
- Tests assert `FieldValue` outputs through the public execution path (no
  API-shape trap; the test file compiles on base and fails at run time).

## Calibration
See eval-results.md. 2/10 sonnet (20%); solvability met; fair (cannot push lower
without an unfair trap - both passers are complete correct implementations).

## Platform AI-check results + fixes
- **Category check OSCILLATES** (non-deterministic on this borderline feature):
  selecting feature_request -> it suggests enhancement; selecting enhancement -> it
  suggests feature_request. Un-satisfiable by selection. Use **feature_request** (new
  `@fromTag` directive + new capability: edge params were literal-only before) and
  BYPASS the category check (non-solvability -> bypass-eligible).
- **Test-quality + alignment WARNINGs**: error tests originally asserted internal
  error-variant names (`UndefinedTagForEdgeParameter`, etc.) via Debug substring,
  which the meta does not name -> coupling/hidden-requirement risk. FIXED: rewrote
  all 6 error tests as behavioral reject/accept pairs (the malformed query is
  rejected while the otherwise-identical valid query is accepted) - no internal
  identifiers, still F2P (base 3 pass / 21 fail; solution 24 pass), not weak (the
  paired accept isolates the condition).
- **Dockerfile `COPY . .` warning**: precedent-accepted (tag-export used the same).
  test.patch/test.sh are injected after build, so they are absent from the build
  context; `.dockerignore` cannot help since only the 5 deliverables upload.
- No-test-leakage, coverage, sanity, base-image, deps, registry, security: all OK.
