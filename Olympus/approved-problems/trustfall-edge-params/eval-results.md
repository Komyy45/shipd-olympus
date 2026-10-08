# eval-results - trustfall-edge-params (#371)

Oracle: numbers adapter (`NumbersAdapter`, `__private` feature). Grading: each
solver implements the feature from meta.md in an isolated clone (own
CARGO_TARGET_DIR), then the hidden suite
`trustfall_core/tests/edge_parameter_binding_5b9e3c.rs` (23 tests) is run via
`test.sh new`. A solver "passes" only if all 23 pass.

## Difficulty target
Sonnet <= 1/10 (Nova is stronger than sonnet; sonnet <= 1/10 should land Nova in
the ~10-20% band). 0/10 sonnet would risk the solvability floor -> the canonical
solution proves solvability.

## Run 1 (10 sonnet solvers) - IN PROGRESS

Each solver got meta.md's spec only (no hidden tests), implemented in an isolated
clone, graded on the 23-test hidden suite (pass = all 23).

| solver | result | pass/23 | dominant miss |
|--------|--------|---------|---------------|
| 4  | PASS | 23/23 | - (full impl: grouping + all errors + explicit name + fold-count + imported tag) |
| 5  | FAIL | 9/23  | tagged params (per-source grouping), all @fromTag errors, explicit name, fold-count, imported tag; also missed variable_on_root_edge |
| 7  | FAIL | 19/23 | the 4 @fromTag error checks (type mismatch, recurse, undefined tag, unused var); grouping itself worked |
| 8  | FAIL | 10/23 | tagged params (per-source grouping), all @fromTag errors, explicit name, fold-count, imported tag, fold-edge tag |
| 6  | FAIL | 9/23  | tagged params (grouping buggy/rejected), all @fromTag errors, explicit name, fold-count, imported tag |
| 1  | VOID | -     | agent mis-targeted /tmp/cal/solver-3 (collided with solver 3); own clone left broken |
| 3  | VOID | -     | contaminated by solver 1's edits (both built the IREdgeParameters/hints approach in solver-3) |
| 2  | FAIL | 10/23 | broke basic variable params (changed EdgeParameters.contents type); missed several @fromTag |
| 9  | FAIL | 7/23  | missed most tagged params + several variable cases |
| 10 | PASS | 23/23 | full impl via heavy wire-format change (rewrote ~388 .ron fixtures) |
| 11 | _re-run for 1_ | | |
| 12 | _re-run for 3_ | | |

| 11 | FAIL | 8/23  | grouping + error surface (re-run for voided solver 1) |
| 12 | FAIL | 12/23 | grouping (per-source) + error surface (re-run for voided solver 3) |

## FINAL: 2 PASS / 10 = 20%

Passers: solver-4, solver-10 (both complete impls: per-source grouping with
order restoration + the full error surface). Failers (8): missed the per-source
grouping and/or the @fromTag error/validation surface - all FAIR misses on
described behavior. Solver 7 (19/23) got the grouping but skipped all 4 error
checks; most others missed the grouping itself.

### Hardening attempt (did not lower the rate, but strengthened the suite)
Added `tagged_param_groups_repeated_values_keeping_source_order` (24th test):
prime factors of composites 6..12 repeat, so several source vertices resolve to
the SAME parameter value - a naive group-then-concatenate that fails to restore
per-vertex order produces wrong output. Re-graded both passers against the 24-test
suite: solver-4 and solver-10 both still PASS (24/24). They implement correct
order-restoring grouping, so they are genuinely correct - not flukes.

### Post-calibration: strict-F2P fix (does not change the verdict)
Platform "Verify Solution" requires EVERY new test to fail on base. Three P2P
regression guards (literal_parameter_still_works, literal_root_parameter_still_works,
plain_variable_definition_is_still_rejected) passed on base. Fix: dropped the two
pure-literal guards (literal regression is implicitly covered by the variable tests,
which use literal min/max), and recast the var-definition test to be F2P (asserts a
@fromTag definition is accepted - solution-only - alongside the plain rejection).
Now **22 tests, all fail on base (0/22), all pass on solution (22/22)**. The 2 passers
handled @fromTag definitions, the 8 failers did not, so the **2/10 verdict is unchanged**.

### Verdict
- Solvability gate: **MET** (2 independent correct passes).
- Pass rate 2/10 = 20%: top of the O-Composite-add band (15-20%); statistically
  (95% CI ~[3%,56%]) consistent with the ~10-15% target. Per CLAUDE.md, 1-2/10 is
  the acceptable boundary; >2/10 would be too easy. 2/10 is AT the boundary.
- I cannot fairly push below 2/10: the two passers did everything correctly, so
  any test that trips them would assert an undocumented/arbitrary behavior
  (a hidden requirement) - forbidden. The strengthened suite is the honest ceiling.
- Difficulty is genuine: 8/10 fail on real grouping / error-surface misses.

Early read: solvers implement the easy variable-valued params but miss the
load-bearing `@fromTag` per-source-vertex grouping and the error surface -
exactly the designed difficulty. 0/2 fully pass so far.
