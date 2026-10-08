# eval-results.md - simpeg-mapping-property-bounds

Tier: Olympus | Difficulty mode: STANDARD (<= 50% pass ceiling, design target 3-4/10)

No agent batch has been run yet. The table below is filled in per run, one row per agent, while the
platform run view is open. Every passing agent's solution diff is saved to
`agent-runs/<batch>-<run>.patch` at that time, together with the one or two most instructive failures.

| Batch | Agent | Evaluator | Verdict | Msgs | Files | LOC | Failed test names | Failure reason | Approach note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| - | - | - | - | - | - | - | - | - | - |

## Local pre-batch measurements

| Measurement | Value |
| --- | --- |
| Base suite, Linux, tests only applied | 668 passed, 2 deselected, 3 xfailed, 0 failed |
| Base suite, Linux, both patches applied | 668 passed, 2 deselected, 3 xfailed, 0 failed |
| New tests on base, Linux | 251 failed (every one an `AttributeError` for the missing method) |
| New tests with solution, Linux | 251 passed |
| Base suite, Windows | 2 failures, both platform artifacts that pass on Linux (see below) |
| Apply order | clean in both orders, and both patches reverse cleanly to an empty tree |
| Determinism | new mode 5x on Windows and 3x on Linux, base mode 3x on Linux, identical every run |
| human-effective LOC | 741 (raw 1547 across 10 files) |
| Mutation probes killed | 81 of 81, none survived, none skipped (measured at round 59; the battery was lost with the tooling directory and not rebuilt) |
| Dockerfile guidelines check | error cleared (no `test.sh` handling, verified the patch alone leaves it executable); all versions pinned; editable install replaced by a generated version file plus `PYTHONPATH` |
| Offline run | the whole four-cell matrix passes with every proxy variable pointed at a dead port; `test.sh base` on the base repo gives 668 passed, 2 deselected, 3 xfailed, exit 0 |
| Dockerfile RUN block replayed | in a clean Python 3.12 venv: all 17 pins install (exit 0, every one resolving to the requested version, `pymatsolver==0.4.0` included), editable install exit 0, chmod exit 0, then `test.sh new` and `test.sh base` both green (replayed when the suite stood at 105 tests; the image has not been rebuilt since, see the container-gate blocker) |
| Naive-agent benchmark | 106 of 141 pass (75%), inside the calibrated 70-85% band |
| Alignment revision (round 8) | re-verified after it: four-cell matrix green in both apply orders, patches reverse clean, 105 pass, mutation battery still 13 of 13, naive benchmark still 76% |
| Comprehensiveness revision (round 18) | re-verified after it: four-cell matrix green in both apply orders, patches reverse clean, 124 pass, mutation battery 26 of 26, naive benchmark 73% |

## Mutation battery

Each row is a deliberate break of the reference, run against the suite to prove the discriminator bites.

| Mutation | Tests failed | First failure |
| --- | --- | --- |
| combo traversal reversed | 9 | test_combo_exp_of_projection |
| orientation global instead of per element | 4 | test_weighting_mixed_sign_swaps_only_negative_rows |
| affine offset dropped | 1 | test_inject_active_cells_inactive_value_outside_bounds_raises |
| gather aggregation last write wins | 7 | test_projection_conflicting_bounds_raise |
| affine aggregation last write wins | 1 | test_surject_units_intersects_within_unit |
| unreferenced parameters zero instead of infinite | 33 | test_identity_scalar_bounds_pass_through |
| reciprocal endpoints not swapped | 9 | test_reciprocal_swaps_endpoints |
| simulation ignores reciprocal derived mapping | 2 | test_simulation_bounds_through_reciprocal_mapping |
| simulation skips cross property intersection | 1 | test_simulation_infeasible_intersection_raises |
| rows with several parameters accepted | 4 | test_surject_units_cell_in_two_units_is_unsupported |
| directive skips reference models | 1 | test_directive_projects_reference_models |
| directive ignores existing optimizer bounds | 1 | test_directive_combines_with_existing_optimizer_bounds |
| directive gives every property to every simulation | 1 | test_directive_routes_each_property_to_the_simulations_that_have_it |
| directive `endIter` made a no-op | 1 | test_directive_end_iter_reprojects_without_bounded_optimizer |
| directive ignores an existing optimizer upper bound | 1 | test_directive_combines_with_existing_optimizer_upper_bound |
| directive always projects reference models | 1 | test_directive_reports_reference_model_outside |
| bounds indexed by produced value instead of by model parameter | 17 | test_projection_slice_index |
| directive keeps only the first simulation's bounds per property | 2 | test_directive_routes_each_property_to_the_simulations_that_have_it |
| fixed property values never checked | 1 | test_carrier_mixes_a_mapped_and_a_violated_fixed_property |
| fixed property names always rejected | 1 | test_carrier_mixes_a_mapped_and_a_satisfied_fixed_property |
| directive skips feasibility after combining | 1 | test_directive_optimizer_bounds_disjoint_from_derived_raises |
| objective walk only one level deep | 3 | test_directive_projects_reference_models |
| directive ignores unmatched property names | 1 | test_directive_partly_unmatched_property_raises |

The last row started as a survivor: the description promises that each property goes to the simulations
that have it, and nothing forced it. Two joint-inversion tests were added to close that hole before the
patches were finalised.

## Naive-agent failures

The naive solution (built from the description alone: copies the traversal order of the forward
transform, one orientation for the whole mapping, scatter instead of tightest, no constant offset,
inverse applied to both endpoints unchanged, only directly-set mappings, every property handed to every
simulation, reference models untouched) fails 25 tests spread across all five trap families rather than
clustering in one place, which is the calibrated signal.

## Pre-existing failures on Windows only

Both pass on Linux, so neither is excluded in `test.sh`.

| Test | Cause |
| --- | --- |
| `tests/base/test_stub.py::test_SimPEG_import` | asserts a path ending in `simpeg/data.py`, which cannot match a Windows path separator |
| `tests/base/test_data_misfit.py::DataMisfitTest::test_real_valued` | strict array equality on a value that differs by 1e-10 under the Windows BLAS |

## Deselected in base mode

| Test | Reason |
| --- | --- |
| `tests/base/regularizations/test_cross_gradient.py::CrossGradientTensor2D::test_cross_grad_calc` | takes a two dimensional cross product, which numpy 2 removed, so it fails on every numpy this project installs today, before and after the change alike |

## Platform quality checks (challenge kh7enkv0ymc0g85vxk75ef3wy18dvpar)

227 cases from 191 test functions, nine source files, 779 human-effective LOC, a 499 word
description.

### Measured band

A real four-run batch against the earlier 246-case bundle: **0 of 4**. Every verdict
FAIL_MISSED_REQUIREMENT, every grader recording the description clear, the tests deterministic, the
difficulty challenging and no environment blocker, `agent_blame_unfair` false throughout.

| Run | As run | After the round 92 trim | After rounds 93 and 94 | Left once the stated rules are read |
| --- | --- | --- | --- | --- |
| Nova_Nova_1 | 11 | 7 | 8 | 4 |
| Nova_Nova_2 | 9 | 6 | 6 | **0** |
| Nova_Nova_3 | 10 | 7 | 8 | 4 |
| Nova_Nova_4 | 30 | 26 | 27 | 21, it never built the physical-property interface |

Columns two to four are mechanical and measured by replay. The last is a PROJECTION: those patches
were written against the old prose and cannot read the new rules, so only a fresh batch confirms it.
The rate to quote today is **0 of 4 measured, 1 of 4 projected**.

The 1 of 4 recorded in rounds 87 to 91 was circular and is withdrawn: the suite had been cut to
exactly the tests the stored Nova_1 patch failed, so replaying that patch could only return a pass.

### What the batch bought

| Universal failure | What it was | Answer |
| --- | --- | --- |
| `linear_map_over_an_operator`, `linear_operator_bounds_over_many_parameters` | a `LinearMap` built on a `scipy` operator, a shape the description never names | both tests cut |
| `sum_of_wildcard_identities_takes_its_size_from_the_bounds` | all four raised "requires a mapping with known dimensions" | the sizing rule is now stated |
| `directive_skips_a_simulation_holding_the_property_fixed` | all four raised instead of skipping | the fixed-only rule is now stated |

Two further rules came from non-universal failures: a sum member may copy rather than scale the
parameter it reads, which two runs quoted the old wording back at, and a value held fixed that is
`nan` satisfies no bounds, which cost four failures across three runs.

### What the new rules then cost

| Fairness suggestion | Price against the batch | Action |
| --- | --- | --- |
| reject non-1D bound shapes | all four runs already refuse them; the reference did not | reference fixed, test added, no run pays |
| `Wires` with nothing named | reference and three runs agree, Nova_3 raises | test added, Nova_3 pays |
| a `nan` produced by a mapped value | Nova_2 returns a pair, Nova_1 raises the wrong class | NOT pinned; the clause narrowed to the fixed-value cases |

A fourth suggestion, sums of non-unit scales beyond two members, was closed in round 94 with a
three-arrangement test. Two runs match the reference on all three, including the one within reach of
a pass, so it cost nothing that mattered. Fairness suggestions across the two rounds: three, then
one, then none.

### Local gates

| Gate | Result |
| --- | --- |
| four-cell matrix, both apply orders | GREEN, 227 new tests fail on base and pass with the solution, both patches reverse to BASE |
| repo suites, base mode | 673 passed, 2 deselected, 3 xfailed; the 2 failures are Windows-only and fail on a bare BASE clone |
| flakiness | three identical runs, 227 passed each |
| every added description clause | verified against the reference, nine assertions over five rules |
| black, flake8 | clean under the repo's own configuration |
| effective LOC | 921 human-effective, six files |
| parity | IDENTICAL on all four artifacts, 0 metadata lines on the platform |

### Checks

Re-running against the round 116 bundle. All seven were green and fresh together on the round 90
bundle, before the trim; the comprehensiveness check has driven every round since.

Outstanding, all UI only and in this order: Scope Gate (stale, and it returns a server error from
the CLI rather than a refusal), the 10-Nova rollout, the false-positive panel, then Auto Review,
which states outright that it is the last step and waits on the Scope Gate.

## Round 126 bundle (current)

### The first real ten-run batch

| run (zip) | platform verdict | replay against the current suite |
| --- | --- | --- |
| Nova_Nova_6 | PASS_LEGITIMATE | pass, all 189 |
| Nova_Nova_7 | PASS_LEGITIMATE | **fail** - the false positive, on exactly the three stored-zero tests |
| Nova_Nova_1 | FAIL_MISSED_REQUIREMENT | fail, 6 tests |
| Nova_Nova_2 | FAIL_MISSED_REQUIREMENT | fail, 5 tests |
| Nova_Nova_3 | FAIL_MISSED_REQUIREMENT | fail, 2 tests |
| Nova_Nova_4 | FAIL_MISSED_REQUIREMENT | fail, 1 test |
| Nova_Nova_5 | FAIL_MISSED_REQUIREMENT | fail, 3 tests |
| Nova_Nova_8 | FAIL_MISSED_REQUIREMENT | fail, 1 test |
| Nova_Nova_9 | FAIL_MISSED_REQUIREMENT | fail, 1 test |
| Nova_Nova_10 | FAIL_MISSED_REQUIREMENT | fail, 1 test |

The platform said two legitimate passes in ten. Replaying the same ten patches against the same
bundle also said two, run for run, which is the first check of this harness against the platform's
own verdicts. Adding the effective-medium tests left it at two. Adding the false-positive
discriminators leaves **one in ten, ten per cent**, and the false positive is eliminated rather than
concealed.

The most-shared failure is `test_sum_of_several_non_unit_scales`, in five of the ten.

### Gates

| gate | result |
| --- | --- |
| new tests on base | 189 failed, as required |
| new tests with the solution | 189 passed |
| base suite | 666 passed, 2 failed (both Windows only and present at BASE), 2 deselected, 3 xfailed |
| apply matrix | green in both orders, and the tree reverses cleanly |
| determinism | three identical runs of the new suite |
| black, flake8 | clean under the repo's own pyproject configuration |
| effective LOC | 1126 human-effective, six files |
| tests | 156 functions giving 189 cases |
| meta.md | 348 words, five paragraphs, longest 122, ASCII, no headers |
| patches | ASCII, test.sh at mode 100755, no banned markers |
| soundness sweep | 31154 cases over ten sections, clean |
| replay | RATE 1/10 |

### The sweep

Ten sections now: every public mapping at the extremes of the representable numbers, three and four
member chains, mixed gathers with sums and injections and surjections, gathers between the nonlinear
maps, sums of two to five members, the effective medium refused everywhere, coefficients stored as
zero, wires, and a carrier of physical properties. For each interval answered it checks that the
endpoints and the inside map within the request, that each finite endpoint that BINDS is the last
model admitted, and that a parameter no value reads came back unbounded. For each request refused it
searches for a model that satisfies it.

### The correction that mattered

The first version of the effective-medium exclusion said the mapping had no inverse to take. That is
false: `inverse` is closed form, it returns the concentration algebraically, and the endpoints it
gives are sound. What iterates is the FORWARD transform, to `rel_tol` 1e-3 and `tol` 1e-4, with
about 2e-5 of error at an endpoint, some five orders coarser than the last-place tightness the rest
of the contract works to. Same exclusion, accurate ground, and the description, the test name, the
sweep and this file all say the measured thing now. It was caught before the platform saw it.

A third stored-zero test was then added, one zero row beside a live row, which also forces the fixed
row to free its OWN parameter while the live row still binds. The sole passer survives it and the
false positive fails on all three and nothing else.

### Platform state, round 130: ALL SEVEN GREEN AND FRESH TOGETHER

`run_chain.sh` exited 0 with DONE-GREEN, which is the final sweep proving all seven hold at the same
time rather than one at a time.

| check | verdict |
| --- | --- |
| verifyFairness | GREEN, 16 requirements, none unmet, no suggestion, nothing unfair, 0 of 156 tests flagged |
| solutionQuality | GREEN, code_quality 3, comprehensiveness 3, issues none |
| descriptionQuality | GREEN, 0 blocking, 0 majors, 0 minors, 0 unanchored |
| taskQuality | GREEN, 8 pass, 0 fail, 0 uncertain |
| verifyTests | GREEN, 195 new tests fail on the clean repo, harness valid |
| verifySolution | GREEN, p2p 668, f2p 195, Harbor oracle passed |
| verifyFlakiness | GREEN, 6 runs each way, consistent, no flaky tests |

Bundle: 195 cases from 156 functions, 1133 human-effective LOC over six files, meta.md 348 words,
replay 1 of 10, parity identical on all four artifacts.

Remaining, and UI only: prechecks, the Scope Gate, the 10-Nova rollout, the false-positive panel,
then Auto Review, which waits on the Scope Gate. Auto Review reads rollout data, so its findings are
meaningless until a fresh batch exists, and a stale one describes the old bundle: check its
`createdAt` against this push before acting on anything it says.
