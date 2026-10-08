# eval-results.md — parry-shape-containment

Tier: Olympus · Target band: solvable through <= 40% pass, designed for the corpus mode of ~1/10.

## Agent runs

No platform agent runs have been executed yet. The table below is the recording format for every
batch; the empirical pass-rate gate, the solvability gate (>= 1 pass) and the FP check are all still
outstanding.

| Batch | Agent | Evaluator | Verdict | Msgs | Files touched | LOC | Failed test names | Failure reason | Approach note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| - | - | - | *not yet run* | - | - | - | - | - | - |

Reminder for the first batch: save every passing agent's diff to
`problems/parry-shape-containment/agent-runs/<batch>-<run>.patch`, plus the one or two most
instructive failures, while the run view is still open.

## Local verification (stands in for nothing, but recorded)

### Reference-solution test results

| Suite | Tests | Result |
| --- | --- | --- |
| `crates/parry2d/tests/containment_0261bd.rs` | 119 | all pass |
| `crates/parry3d/tests/containment_0261bd.rs` | 126 | all pass |
| `crates/parry2d-f64/tests/containment_0261bd.rs` | 12 | all pass |
| `crates/parry3d-f64/tests/containment_0261bd.rs` | 12 | all pass |
| base mode (39 pre-existing integration targets + unit tests of all four crate variants) | 435 individual tests | all pass |

### Oracle agreement (brute-force sampling, independent of the implementation)

| Harness | Configurations compared | Mismatches |
| --- | --- | --- |
| 3D containment (4 container kinds x 7 contained shapes) | ~2500 | 0 |
| 3D containment, compound contained shapes | 179 | 0 |
| 2D containment (4 container kinds x 5 contained shapes) | ~3400 | 0 |
| 2D containment, compound contained shapes | ~560 | 0 |
| Placement solver: sufficiency / minimality / infeasibility | 1500 | 0 |

An earlier 3D run reported 12 mismatches; all 12 were traced to the oracle's own sampling missing thin
corner slivers, and disappeared once the oracle sampled convex combinations of support points and the
intersection of the two AABBs. The implementation was not changed for them.

### Determinism

| Mode | Runs | Outcome |
| --- | --- | --- |
| base (rewritten single-invocation harness) | 4 | identical every run: 435 cases, 0 failures, exit 0, ~14s |
| new | 3 | identical every run: 269 cases, 0 failures, exit 0 |

No timing, randomness, ordering, network, clock or thread-scheduling dependence exists in either
suite: every test is a pure geometric assertion on fixed inputs. The oracle harnesses used a fixed-seed
LCG and were deleted before patch generation.

### Patch validation matrix (both orders)

| Cell | Expected | Result |
| --- | --- | --- |
| test.patch only, `base` | pass | exit 0, 435 cases, 0 failures |
| test.patch only, `new` | fail | exit 1, 269 cases, 269 failures (`unresolved imports parry2d::query::containment`, `no method named containment`) |
| test.patch + solution.patch, `base` | pass | exit 0, 435 cases, 0 failures (no regressions) |
| test.patch + solution.patch, `new` | pass | exit 0, 269 cases, 0 failures |
| solution.patch then test.patch, `base` | pass | exit 0, 435 cases, 0 failures |
| solution.patch then test.patch, `new` | pass | exit 0, 269 cases, 0 failures |
| `git apply -R` both patches | clean | both reverse cleanly |

The host runs mirror the image by applying the same `kiss3d` dev-dependency removal the Dockerfile
performs. The whole matrix was re-run end to end with the rewritten single-invocation base harness,
which is roughly 30x faster than the original per-target loop and reports per-test rather than
per-target results.

### Size

| Metric | Value | Gate |
| --- | --- | --- |
| human-effective LOC | 449 | >= 250 sprint floor, >= 430 hook target: clears both |
| raw added LOC | 925 | >= 500: clears |
| files changed | 10 (6 new, 4 modified) | >= 2: clears |
| new tests | 269 | corpus median 69 |


## Nova batch 1 (2026-08-19) — 3 runs, replayed after the `fitting_bounds` cut

| agent | verdict before cut | verdict after cut | failed after cut | blocker |
|---|---|---|---|---|
| Nova 1 | fail (4/277) | fail | `shape_spanning_the_notch_of_a_concave_container_is_crossing` x2, `a_rotated_bar_reaching_into_a_notch_is_crossing` x2 | concave boundary container |
| Nova 2 | fail (5/277) | fail | `a_contained_shape_is_judged_by_its_geometry_not_its_pose_origin` x2, `a_rotated_bar_reaching_into_a_notch_is_crossing` x2, `shape_resting_against_the_inside_of_an_oriented_mesh_is_inside` | oriented boundary container, classified from pose origin |
| Nova 3 | fail (5/277) | **PASS 250/250** | none | was `fitting_bounds` placements-vs-range |

Measured pass rate after the cut: **1/3 = 33%** (solvable, under the 40% ceiling). Verdicts obtained by
applying each run's own `solution-patch.patch` to BASE plus the reduced `test.patch`.


## Nova batch 2 (2026-08-19) — 10 runs, replayed after removing custom support-map shapes

| agent | before cut | after cut | remaining failures |
|---|---|---|---|
| N1 | fail (4) | **PASS 246/246** | none |
| N2, N3, N4, N6, N7, N10 | fail (4) | fail (4) | concave notch, both dimensions |
| N8 | fail (5) | fail (5) | notch + convex polyhedron fit |
| N9 | fail (1) | fail (1) | `convex_polyhedron_container_rejects_a_shape_that_is_too_wide` |
| N5 | fail (22) | fail (20) | broadly broken |

Measured pass rate: **1/10 = 10%** (solvable, Good target). Verdicts obtained by applying each run's own
`solution-patch.patch` to BASE plus the reduced `test.patch`. Counterfactual measured at the same time:
dropping the notch tests instead yields 5/10 = 50%, a too-easy reject.

Post-advisory re-check (2026-08-19): after adding the six f64 fitting tests, N1 was replayed against the
regenerated `test.patch` and still passes **269/269**, so the measured rate stays **1/10 = 10%**.


## Difficulty re-measurement after the advisory + FP rounds (2026-08-20)

All ten stored Nova patches replayed against the current 269-test suite and compared with the 246-test
suite they were last measured on.

| agent | 246 tests | 269 tests | change | failures now |
|---|---|---|---|---|
| N1 | **pass** | **pass** | none | none |
| N2, N3, N4, N6, N7, N10 | 4 | 4 | none | the two notch tests, both dimensions |
| N8 | 5 | 5 | none | notch x4 + tetrahedron fit |
| N9 | 1 | 1 | none | `convex_polyhedron_container_rejects_a_shape_that_is_too_wide` |
| N5 | 20 | 25 | +5 | broadly broken already |

**Zero of the ten fail any test added since the 246-test suite** (f64 fitting breadth, transformed
half-space, `RoundCuboid`, `Voxels`, `HeightField`, 3D polyline fitting, reflex-vertex tangency, and the
unsupported-matrix assertions). Failure identities are unchanged, not merely failure counts: N9 still
fails exactly one test and it is the same one, and the six four-failure agents fail the same four.

Pass rate stays **1/10 = 10%**. N5's increase is extra coverage catching more of an already-broken
implementation, not a difficulty change.


## Nova batch 3 (2026-08-20) — fresh 10 runs, 269-test suite then reduced

Fresh batch on the 269-test suite: **0/10**. Top killers: `a_rotated_bar_reaching_into_a_notch_is_crossing`
(10 occurrences), `a_bar_filling_one_arm_of_a_concave_container_is_inside` (6, added by the reflex FP fix),
`fitting_translation_follows_a_container_that_is_both_moved_and_turned` (4).

After removing the two notch-Crossing tests (265-test suite), all ten replayed:

| agent | failures | verdict |
|---|---|---|
| N4 | 0 | **PASS** |
| N8 | 0 | **PASS** |
| N9 | 2 | fail |
| N2, N5 | 4 | fail |
| N1 | 5 | fail |
| N7 | 6 | fail |
| N3 | 12 | fail |
| N10 | 41 | fail |
| N6 | 45 | fail |

Measured pass rate **2/10 = 20%**. Counterfactuals measured on the same batch: removing the reflex tests
instead gives 1/10 but reinstates the closed FP; removing every concave test gives 5/10 = 50%, too easy.

FP-closure update (2026-08-20): after documenting the dispatcher backward-compatibility requirement and
making `RefusingDispatcher` rely on the trait default, N4 fails (required trait method breaks the
pre-existing dispatcher) and N8 passes. Measured pass rate **1/10 = 10%**.

Fairness-fix update (2026-08-20): unsupported-child policy stated in meta.md; `RoundTriangle` (2D) and
`RoundCylinder` (3D) coverage added. N8 re-verified at **267/267**, pass rate **1/10 = 10%**.

Dispatcher-override coverage added (2026-08-20): `AnsweringDispatcher` test in both dimensions.
N8 re-verified **269/269**, pass rate **1/10 = 10%**.


## Full 10-agent re-measurement on the 269-test suite (2026-08-20)

| agent | 265-suite | 269-suite | note |
|---|---|---|---|
| N1 | 5 | 5 | unchanged |
| N2 | 4 | **245** | build failure, declares the trait method required |
| N3 | 12 | 12 | unchanged |
| N4 | **PASS** | **245** | PASS -> FAIL, declares the trait method required |
| N5 | 4 | 4 | unchanged |
| N6 | 45 | 45 | unchanged |
| N7 | 6 | **245** | build failure, declares the trait method required |
| N8 | **PASS** | **PASS** | defaults the trait method |
| N9 | 2 | **245** | build failure, declares the trait method required |
| N10 | 41 | 41 | unchanged |

Pass rate **2/10 -> 1/10**. The dispatcher backward-compatibility requirement is violated by **four of
ten** agents (N2, N4, N7, N9), not one; only N4 changed the rate because the other three were already
failing. N9, previously the closest non-passer at 2 failures, is now blocked by it.


## After removing concave boundary containers (2026-08-20)

| agent | before | after | note |
|---|---|---|---|
| N1 | 5 | 1 | only the moved-and-turned 3D fitting case left |
| N5 | 4 | **PASS** | all four failures were concave |
| N8 | **PASS** | **PASS** | |
| N2, N4, N7, N9 | 245 | 235-241 | still fail: trait method declared required |
| N3 | 12 | 12 | |
| N6 | 45 | 45 | |
| N10 | 41 | 241 | |

Pass rate **1/10 -> 2/10 (20%)**. 259 tests.

Convex-container equality coverage added (2026-08-21). N5 and N8 re-verified **261/261**; rate **2/10**.

f64 boundary breadth added (2026-08-21). N5 and N8 re-verified **263/263**; rate **2/10**.

Orientation-independence fitting coverage added (2026-08-21); harness hardened against unfinished runs.
N5 and N8 re-verified **265/265**; rate **2/10**. One transient N8 reading of 116 failures was traced to
a lost cargo log and did not reproduce.

Dispatcher relative-pose coverage added (2026-08-21). N5 and N8 re-verified **267/267**; rate **2/10**.

Degenerate-shape and f64 breadth coverage added (2026-08-21). N5 and N8 re-verified **271/271**; rate **2/10**.

f64 unsupported-child assertion completed (2026-08-21). N5 and N8 re-verified **271/271**; rate **2/10**.

Zero-extent cuboid assertions removed as unfair (2026-08-21). N5 and N8 re-verified **271/271**; rate **2/10**.

Turned-shape fitting round trip added (2026-08-21). N5 and N8 re-verified **273/273**; rate **2/10**.

Reference bug fixed (boundary containment via face planes) + T8 harness diagnostic (2026-08-21).
N5 and N8 re-verified **275/275**; rate **2/10**; effective LOC 404 -> 426.

Wrapper/dispatcher consistency test added (2026-08-21). N5 and N8 re-verified **277/277**; rate **2/10**.


## Easing round (2026-08-21)

| suite state | pass rate |
|---|---|
| before | 2/10 |
| dispatcher requirement removed | 5/10 (too easy, reverted) |
| dispatcher removed + N1 fix | 6/10 (too easy, reverted) |
| **dispatcher kept + N1 fix** | **3/10 = 30%** |

Passing: N1, N5, N8. The moved-and-turned fitting test's exact-verdict assertion was removed as unfair
(1e-3 tolerance granted on the shift, zero tolerance demanded on its consequence); the clearance check
and the shift assertion remain.

Slanted boundary containers added (2026-08-21): oriented triangle in 2D, oriented tetrahedron in 3D,
including a position past the slanted face but inside the bounding box. N1, N5, N8 re-verified
**279/279**; rate **3/10**.

Mixed-chain fallback for an unsupported pair added (2026-08-22). N1, N5, N8 re-verified **281/281**;
rate **3/10**.

Indexed-face centroid fix + enclosing-solid coverage (2026-08-22). N1, N5, N8 re-verified **285/285**;
rate **3/10**; effective LOC 426 -> 436.

Custom-shape gate + fitting-feasibility fix (2026-08-22). N1, N5, N8 re-verified **287/287**; rate
**3/10**; effective LOC 444. The sub-tolerance oversized-fit test was measured and dropped: it fails N5
and N8, so it would have cost two of three passers.

FP round (2026-08-22): large-coordinate classification and 3D two-axis shortest translation added.
N1 and N8 pass **290/290**; N5 now fails the large-coordinate pair. Rate **3/10 -> 2/10**. The
empty-oriented-boundary finding was measured at 0/10 and left out.

Auto Review fixes (2026-08-22): scaled feasibility slack replaces the absolute `FIT_TOLERANCE`;
oversize regression test added; `cargo fmt` applied. **292 tests.** N1 passes 292/292; N8 now fails
only the new oversize test and N5 fails that plus the large-coordinate pair. Rate **2/10 -> 1/10**.

Union representation-independence test added (2026-08-22). **294 tests.** N1 passes 294/294; rate **1/10**.

Feasibility split from candidate validation + pose-independence test (2026-08-23). **296 tests.**
N1 passes 296/296; rate **1/10**. Differential sweep: 1138 configurations, 0 wrongly refused, 0 leaked.
