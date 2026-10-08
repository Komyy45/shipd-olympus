# DESIGN.md — simpeg-mapping-property-bounds

Repo: `simpeg/simpeg` (MIT, 673 stars, last source commit 2026-09-06)
BASE_COMMIT: `33949ef18d2737f26510a4cd77e544b53b47d4f3`
Language: Python 3 · Tier: **Olympus** · Difficulty mode: **STANDARD** (user selected it by name at intake)

## 1. Title

Derive model bounds from physical property bounds through mappings

Verb-led, 8 words, names the subsystem (mappings) and the behaviour (deriving model bounds).

## 2. Shape classification

- Shape: **O-Composite-add** (`SHAPES.md` / `PLAYBOOK § Pattern 12`) — a net-new capability spanning the
  mapping algebra (`simpeg/maps/*`) and the physical-property descriptor layer (`simpeg/props.py`) that
  every simulation inherits.
- Pass-rate cap (STANDARD mode): **<= 50%**, design target **3-4/10**. 0% = redesign.
- Best agent: Vega / Orion (multi-file, one shared kernel, several call sites).
- Dominant predicted verdict: MISSED_REQUIREMENT (a derivable consequence of the stated rule is missed).

## 3. Public API surface

Exactly the names the hidden tests assert.

- `IdentityMap.model_bounds(lower, upper)` -> `(numpy.ndarray, numpy.ndarray)` — two float arrays of
  length `nP` describing the largest box of model values whose image stays inside the property bounds.
  Inherited by every mapping class, so it exists on `ExpMap`, `ComboMap`, `Projection` and the rest.
- `HasModel.model_bounds(**property_bounds)` -> `(numpy.ndarray, numpy.ndarray)` — the same pair for a
  simulation or regularization object, given keyword arguments named after physical properties whose
  values are `(lower, upper)` pairs. Inherited by every simulation in the package.
- `ValueError` — malformed bounds (wrong length, a lower above its upper), property bounds no model can
  satisfy, an unknown property name, and a property that has no mapping.
- `NotImplementedError` — the mapping admits no well-defined largest box.

No other new public names. Both methods keep the repo's snake_case convention and the numpydoc style used
by every neighbouring method in `simpeg/maps/_base.py`.

## 4. Canonical output form

Tests use `assert_allclose` and `assert_array_equal` on the returned arrays, so the form is pinned:

- Return order `(lower, upper)`, both `numpy.ndarray`, dtype float, length `nP`.
- A scalar `lower`/`upper` broadcasts to the mapping's output length; an array must have exactly that
  length.
- `-inf` and `+inf` are legal inputs and legal outputs and mean unconstrained on that side.
- A model parameter that no output depends on returns `(-inf, +inf)`.
- Aggregation for a parameter several outputs depend on: the tightest interval, that is the maximum of
  the candidate lower bounds and the minimum of the candidate upper bounds.
- Composition: bounds travel from the outermost mapping inwards, the reverse of the order in which
  `ComboMap` applies its members.
- Empty result (a lower above an upper after aggregation): `ValueError`.
- No sorting or dedup is involved; element order is the model's own parameter order.

## 5. Blind-spot pre-empts (`DESCRIPTION.md § Blind-Spot Pre-Empt Sentence Bank`)

Applied in the description draft:

- Result ordering / index space: both arrays are indexed by model parameter (result-list-ordering).
- Falsy-on-invalid: a parameter that no output depends on is unbounded on both sides.
- Pipeline placement: bounds travel from the outermost mapping inwards.
- Dedup/aggregation analogue: for a shared parameter, the tightest of the candidate intervals.

Codebase-inferable requirements: **1** — a physical property whose own mapping is unset but whose
reciprocal is mapped still resolves to a mapping (`simpeg/props.py`, `Mapping.get_property` returns
`ReciprocalMap() * reciprocal`). Everything else is stated in the description.

## 6. Description draft (meta.md)

See `meta.md`. Plain prose, no headers, one general rule plus its guard rails. The per-mapping behaviour
is deliberately NOT enumerated (Rule 7 de-enumeration, `HARDENING.md § 3b`) so solvers must derive
consequences such as endpoint swapping, aggregation and infeasibility themselves.

## 7. File footprint (sketched against real source files)

| Action | Path | Current LOC | Raw delta | Meaningful | Reason |
| --- | --- | --- | --- | --- | --- |
| NEW | `simpeg/maps/_bounds.py` | — | +250 | ~190 | shared kernel: validation, affine pullback, monotone pullback, aggregation |
| MODIFY | `simpeg/maps/_base.py` | 1332 | +190 | ~120 | base `model_bounds`, `ComboMap`, `Projection`, `LinearMap`, `SumMap`, `TileMap` |
| MODIFY | `simpeg/maps/_property_maps.py` | 1526 | +230 | ~140 | Exp, Log, Reciprocal, LogisticSigmoid, Chi, MuRelative, EffectiveSusceptibility, Weighting |
| MODIFY | `simpeg/maps/_surjection.py` | 568 | +150 | ~95 | SurjectFull, SurjectVertical1D, Surject2Dto3D, SurjectUnits |
| MODIFY | `simpeg/maps/_injection.py` | 342 | +70 | ~45 | InjectActiveCells (affine offset from `value_inactive`) |
| MODIFY | `simpeg/props.py` | 485 | +150 | ~95 | `HasModel.model_bounds`, property and mapping resolution, cross-property intersection |
| MODIFY | `simpeg/maps/__init__.py` | 36 | +2 | ~2 | export the kernel helper if needed |

TOTAL: ~1042 raw / ~687 meaningful across 1 new and 6 modified files.

Tier band check (Olympus): floor 250 effective, DESIGN target >= 450 human-effective; the sketch is ~687,
leaving room for the reviewer's stricter strip. Files: 7, above the 2-file floor.

LOC discipline: the two hardest files (`_bounds.py`, `_base.py`) were sketched against the real
`ComboMap.maps` ordering and the real `Projection.P` and `InjectActiveCells.P` sparse structures, not from
file-walk maxima.

## 8. Solution outline — pure-function helpers

One shared kernel drives every surface (corpus lever 1: one interdependent core kernel).

Helpers in `simpeg/maps/_bounds.py`:

- `_validate_bounds(lower, upper, n)` -> `(lo, hi)` — requirement: scalars broadcast, arrays must match
  the output length, a lower above its upper is an error.
- `_affine_model_bounds(A, b, lo, hi, n_param)` -> `(L, U)` — the whole affine family. For `y = A m + b`
  with at most one nonzero per row: a row with no nonzero is a constant and must satisfy the bound; a row
  with one nonzero `a` in column `j` contributes `(lo - b) / a <= m_j <= (hi - b) / a`, endpoints swapped
  when `a < 0`; a row with two or more nonzeros raises `NotImplementedError`.
- `_monotone_model_bounds(lo, hi, inverse, increasing, image)` -> `(L, U)` — the elementwise nonlinear
  family; applies the mapping's own inverse to each endpoint, swaps when decreasing, and folds the image
  limits (for instance a strictly positive image) into infinite bounds or infeasibility.
- `_intersect(L1, U1, L2, U2)` -> `(L, U)` — the tightest of them; reused by aggregation inside a single
  mapping and by the cross-property intersection in `props.py`.
- `_check_feasible(L, U)` — raises `ValueError` when any lower exceeds its upper.

No fixpoint loop is needed. `ComboMap.model_bounds` is an explicit walk over `self.maps` in index order
(outermost first), which is the reverse of `_transform`'s `reversed(self.maps)`.

## 9. Test file outline

Path: `tests/base/test_model_bounds_<hash>.py`; `tests/base/test_maps.py` is the formatting template.

Block 1 — imports: numpy, pytest, discretize, `simpeg.maps`, `scipy.constants.mu_0`.
Block 2 — builder helpers (one-liners): `_tensor_mesh(n)`, `_active(mesh, k)`, `_combo(...)`,
  `_weighting(signs)`, `_sim(**maps)`.
Block 3 — assertion helpers: `_assert_bounds(got, lo, hi)` (inf-safe allclose) and
  `_assert_sound_and_tight(mapping, lo, hi, L, U)` (the oracle, below).
Block 4 — tests grouped by requirement bucket:

- identity, scalar broadcast, array length mismatch (6)
- monotone increasing family: Exp, Log, LogisticSigmoid, Chi, MuRelative (12)
- monotone decreasing: Reciprocal, negative EffectiveSusceptibility, mixed-sign Weighting (9)
- many-to-one aggregation: Projection with repeats, SurjectFull, SurjectVertical1D, Surject2Dto3D,
  SurjectUnits (12)
- affine offset: InjectActiveCells feasible and infeasible inactive value, ChiMap offset (7)
- composition: ComboMap two and three deep, order-sensitive pairs, Wires blocks (11)
- unsupported mappings raise: SumMap, ComplexMap, SphericalSystem, parametric, Mesh2Mesh (7)
- infeasibility and malformed input raise (6)
- simulation level: single property, two properties intersecting, reciprocal-derived mapping, unknown
  property, unmapped property (9)
- infinities: infinite input bounds, unreferenced parameters (5)

Target ~84 tests, inside the corpus 50-95 band.

**Oracle (corpus lever 2).** `_assert_sound_and_tight` is a differential oracle built from the repo's own
untouched forward path: for the returned box it (a) evaluates a deterministic lattice of models inside the
box and asserts `mapping * m` lands inside the property bounds (soundness), and (b) nudges each finite
endpoint outward by a fixed epsilon and asserts the image leaves the property bounds (tightness). It never
hardcodes expected numbers, so it cannot drift from `_transform`.

5-axis coverage: every described behaviour, every new public name, every kernel branch (single nonzero,
zero nonzeros, many nonzeros, negative coefficient, infinite endpoint, empty result), the standard edge
cases (empty active set, single parameter, boundary equality, infinities), and the stated inverse (an
unsupported mapping raises rather than returning a wrong box).

## 10. Forced kwargs / return shape (test-first discovery)

Python, so the forced surface is keyword and return shape rather than trait bounds:

- `model_bounds(lower, upper)` is positional on the mapping and keyword-only on `HasModel`; the hidden
  tests construct both forms, so both are pinned in the description.
- The return is a 2-tuple, unpacked as `lower, upper = mapping.model_bounds(...)` in every test.
- dtype must be float even when the inputs are integers, because infinities have to be representable.
- No test calls a helper the solution introduces, so an alternative internal factoring still passes
  (pre-submit section T).

## 11. Predicted trap matrix

| # | Trap | Why agents hit it | Pre-empt sentence in §6 | Test that catches it |
| --- | --- | --- | --- | --- |
| 1 | `ComboMap` traversal direction | `_transform` walks `reversed(self.maps)`, so the obvious loop copies that order; the pullback needs the opposite | bounds travel from the outermost mapping inwards | `combo_exp_of_projection_*` (order-sensitive pair) |
| 2 | Endpoint swap is per element, not global | `Weighting` may hold mixed-sign weights and `EffectiveSusceptibilityMap` a negative field; one orientation flag passes every single-sign test | the general largest-box rule (deliberately not enumerated) | `weighting_mixed_sign_swaps_only_negative_rows` |
| 3 | Affine offset dropped | `InjectActiveCells` reads naturally as its projection `P`; the constant `value_inactive` rows vanish and the infeasible case stops raising | every value the mapping can produce | `inject_active_cells_inactive_value_outside_bounds_raises` |
| 4 | Aggregation takes the last write instead of the tightest | scatter-style code overwrites; only a repeated index or a surjection exposes it | the tightest of them | `projection_repeated_index_takes_tightest` |
| 5 | Reciprocal-derived mapping missed at simulation level | `_act_map_names` does not list `sigmaMap` when only `rhoMap` is set | codebase-inferable (the one allowed) | `simulation_bounds_through_reciprocal_mapping` |

Traps 1, 2 and 4 are interdependent: a composition of a decreasing mapping with a many-to-one mapping
gives a different answer depending on whether the swap happens before or after the aggregation, and
fixing the traversal direction alone re-exposes the aggregation error. Traps 2 and 3 are misdirecting:
both surface as a `ValueError` about unsatisfiable bounds raised from the validator, far from the mapping
whose orientation or offset was wrong.

Predicted Wrong Logic share: high (above 25%), expected for this shape and reflecting a genuine
correctness trap rather than an ambiguous spec — the rule is one sentence and its consequences are
mechanical.

## 12. Tier + category decision

- Tier: **Olympus**
- Difficulty mode: **STANDARD** — the user explicitly selected STANDARD at intake when asked to choose
  between HARD (default) and STANDARD. Not an autonomous downgrade.
- Sub-rank target: Olympus-Good
- Category at submit time: **feature-request** (net-new public methods and behaviour).

STANDARD relaxes exactly two things: the pass ceiling (50% instead of 40%) and the trap floor (2 instead
of 3 interdependent and misdirecting traps). This design carries 5 traps and every non-difficulty floor is
met in full: >= 450 designed human-effective LOC, 7 files, the meta word cap, the FP check, the flakiness
check, and both patch apply orders.

## 13. Predicted pass rate

- Predicted: 25% to 40% (STANDARD band, designed toward 3-4/10).
- Reasoning: corpus levers stacked — lever 1, one interdependent kernel driving seven mapping families
  plus the simulation surface; lever 5, de-training, since this mapping algebra is not a training
  saturated API and the pullback direction carries no textbook name; lever 6, multi-subsystem span across
  `maps/` and `props.py`. The oracle is a self-checking soundness and tightness harness rather than an
  external library, which is the documented STANDARD-mode substitute. Difficulty comes from deriving
  consequences of one stated rule, which the corpus shows agents do unreliably, while the rule itself
  keeps the task fair.
- Sanity: not 0% — a careful solver that writes the affine kernel once and walks `ComboMap` in the right
  order passes everything. Not above 50% — traps 1 to 4 each cost a distinct family of tests, and trap 2
  is invisible to any single-sign smoke test an agent writes for itself (`HARDENING.md` P3).

## 14. Quality-gate checklist

- [x] Repo understanding 5/5 (section 15)
- [x] Existing PR, issue and branch check run (section 16), 0 hits on the capability
- [x] Closest approved problems opened as scaffolding: `pvlib-loss-attribution`, `scikit-fem-hanging-nodes`
- [x] Difficulty mode declared in section 12 (STANDARD, user-requested)
- [x] STANDARD recipe: one interdependent kernel driving more than two surfaces; 5 interdependent and
      misdirecting traps including an obvious-code-is-wrong edge (trap 1); every new signature and return
      shape pinned in meta; canonical output form spelled out in section 4
- [x] Title verb-led, 8 words, names the subsystem
- [x] Shape declared with citation
- [x] Public API surface lists every asserted name
- [x] Canonical output form spelled out
- [x] At most 1 codebase-inferable requirement (exactly 1: reciprocal-derived mapping)
- [x] Description draft inside the word budget
- [x] Description draft: plain prose, no headers, no labels, no code-as-prose
- [x] File footprint sketched against real source files
- [x] Raw and meaningful LOC above the tier floor with margin
- [x] Solution outline: one helper per described behaviour
- [x] Test outline: 4-block layout, scenario-encoded names, ~84 tests
- [x] Forced kwargs and return shape documented
- [x] 5 named traps each with a pre-empt and a catching test
- [x] Predicted pass rate under the active ceiling with headroom
- [x] Tier and category match the description
- [x] Not pattern-followable: no existing method in the repo computes an inverse image
- [x] Feature not in `RULES.md § Features already used`

## 15. Phase 1 — repo understanding

**Architecture in one paragraph.** SimPEG is a geophysical simulation and inversion framework. A
`Simulation` owns a `Survey` of sources and receivers, evaluates fields on a `discretize` mesh, and turns a
model vector into physical properties through a `Mapping`. `props.py` implements that link as descriptors:
a `PhysicalProperty` such as `sigma` resolves either to a stored array, to a `Mapping` applied to
`self.model`, or to the reciprocal of its partner property. Inversion composes a `DataMisfit` and a
`Regularization` into an `InverseProblem`, driven by an `Optimization` and steered by `Directives`.

**Five top-level subsystems.** `maps/` (model parameterisation), `props.py` with `simulation.py` (physical
property plumbing and forward problems), `regularization/` with `objective_function.py` (the objective),
`optimization.py` with `inversion.py` and `directives/` (the solve loop), and the physics packages
(`electromagnetics/`, `potential_fields/`, `flow/`, `seismic/`).

**Three high-entanglement zones.** First, `maps/` — every physics package and the regularization consume
mappings, and `ComboMap` composition ordering is load-bearing. Second, the `props.py` descriptors — the
metaclass wires properties, mappings, derivatives and reciprocals for every simulation class. Third, the
`active_cells` convention, which threads through `InjectActiveCells`, the regularization and the meshes.

**Test framework and location.** pytest, tests live in `tests/<area>/`; base-level unit tests are in
`tests/base/`. `pyproject.toml` turns "pytest without a random seed" into an error, so the suite is
deterministic by policy.

**Formatting template.** `tests/base/test_maps.py` — 82 tests, plain `assert` and `numpy.testing`,
module-level pytest functions plus a few `unittest.TestCase` classes, no comments inside test bodies.

## 16. Phase 2 — exclusivity and maintainer philosophy

- Canonical org resolved: `gh api repos/simpeg/simpeg -q .full_name` -> `simpeg/simpeg`, no redirect.
- `gh pr list -R simpeg/simpeg --state all --search` over `bounds`, `lower upper`, `bound`, `constraint`:
  no pull request implements an inverse-image or bounds-propagation capability. The nearest hits add
  `LogisticSigmoidMap` (#1352, merged) and relax its own bound arguments (#1741, merged); those give a
  mapping its own bounds, they do not derive model bounds from property bounds.
- `gh issue list --state all`: no open or closed issue requests or declines this capability, so there is no
  maintainer philosophy against it. `ProjectedGNCG` already accepts model-space `lower` and `upper`, which
  is exactly the consumer this feature feeds.
- Branch enumeration run over all remote branches; none touches this ground.
- Sibling-project check (gate 7c): the capability is not a named mathematical object. It is the inverse
  image of a box under this repository's own mapping algebra, including its active-cell injection and
  surjection classes, so no sibling library supplies the machinery.
- Repo quota: 0 previous submissions of ours on simpeg across `problems/`, `rejected/` and the approved
  corpus; 673 stars keeps it far from the high-star globally saturated profile.
- Flakiness: `tests/base` determinism is recorded in `feedback.md`.

## Why this is not a duplicate

The closest neighbours in the corpus are `mathjs-interval-arithmetic` (in `problems/`) and
`agate-validity-interval-history` and `pendulum-interval-algebra` (approved). All three build an interval
or validity-range **value type** and define arithmetic, set operations or history over it. This problem
adds no numeric type and no arithmetic: it computes the inverse image of a box under a **composed linear
operator with index structure** — gathers, surjections, active-cell injection with a constant offset,
wires — where the difficulty lives in traversal order, per-element orientation and aggregation across a
shared parameter, and then intersects those boxes across the physical properties of a simulation.
Deliberately excluded to keep the distance: the forward direction, the image of a box, which is what
interval arithmetic actually is.

Predicted iteration cycles: 2
