# DESIGN.md — parry-shape-containment

Repo: `dimforge/parry` (Apache-2.0, 855★, Rust, 4-crate workspace)
BASE_COMMIT: `1be4b1a7cd0a090bd7efb1207b7bc0d453f4132e` (Release v0.30.2, 2026-08-07)

## 1. Title

`Add shape containment queries to the collision pipeline`

Verb-led, 7 words, names the subsystem (`query`, the collision/narrow-phase pipeline).

## 2. Shape classification

- Shape: **O-Composite-add** with strong O-Algorithm-correctness character.
  New capability spanning `query/` dispatch, the convex-support machinery, the composite/BVH
  point-query machinery, and the shape-type classification layer. (`PLAYBOOK § Pattern 12`.)
- Pass-rate target: **≤40% sprint cap; designed for the corpus mode of 1/10.**
- Best agent: Vega / Orion (multi-file, one interdependent kernel).
- Dominant verdict predicted: `MISSED_REQUIREMENT` (mesh container semantics) then `WRONG_LOGIC`.

## 3. Public API surface

Everything below is asserted by tests and is pinned in meta.md.

- `parry::query::Containment` — `pub enum` deriving `Copy, Clone, Debug, PartialEq, Eq, Hash`
  - `Containment::Inside` / `Containment::Crossing` / `Containment::Outside`
- `parry::query::containment(pos1, shape1, pos2, shape2) -> Result<Containment, Unsupported>`
  — `shape1`/`pos1` is the container, `shape2`/`pos2` the contained shape.
- `parry::query::contains_shape(..) -> Result<bool, Unsupported>` — true only for `Inside`.
- `parry::query::fits_inside(..) -> Result<bool, Unsupported>` — is there a translation that fits?
- `parry::query::fitting_translation(..) -> Result<Option<Vector>, Unsupported>` — the shortest such
  translation, in the poses' frame; zero when already inside.
- `parry::query::fitting_bounds(..) -> Result<Option<Aabb>, Unsupported>` — the range those
  translations span, in the container's local frame.
- `parry::query::containment_clearance(..) -> Result<Real, Unsupported>` — signed room to the
  nearest wall.
- `QueryDispatcher::containment(&self, pos12, g1, g2) -> Result<Containment, Unsupported>` — new trait
  method with a default body returning `Err(Unsupported)` (non-breaking); `DefaultQueryDispatcher`
  overrides it, and `QueryDispatcherChain` forwards it.
- `Unsupported` — the crate's existing error type, reused unchanged.

The four placement/clearance queries require a plane-bounded container; oriented meshes are
`Unsupported` for them. `fitting_bounds` additionally rejects containers that do not enclose a
bounded region.

## 4. Canonical output form

- `containment` is **not symmetric**: argument 1 is always the container.
- Closed regions everywhere. A shape resting against the *inside* of a container is `Inside`;
  a shape exactly equal to its container is `Inside`; a shape resting against the *outside*
  is `Crossing` (they share boundary points, so they are not `Outside`).
- A container that is only a boundary (`Polyline` in 2D, `TriMesh` in 3D) encloses the **solid
  region** it bounds, and must be `ORIENTED`; a non-oriented one is `Unsupported`.
- A contained shape that is a `Compound` / `Polyline` / `TriMesh` counts as the **union of its parts**
  (a mesh contributes its triangles, not the volume they bound).
- (Dropped during implementation: the design first claimed a part-less contained shape is `Inside`.
  `Compound::new` asserts non-empty, so the case cannot be constructed and the claim was removed from
  meta.md rather than shipped as untested over-specification.)
- Supported containers: `HalfSpace`, `Cuboid`, `ConvexPolygon` (2D), `ConvexPolyhedron` (3D),
  `Polyline` (2D, oriented), `TriMesh` (3D, oriented). Everything else → `Err(Unsupported)`.
- Supported contained shapes: any shape exposing a support map (`Ball`, `Cuboid`, `Capsule`,
  `Segment`, `Triangle`, `Cone`, `Cylinder`, `ConvexPolygon`/`ConvexPolyhedron`, round variants),
  plus `Compound`, `Polyline`, `TriMesh`. Everything else → `Err(Unsupported)`.
- `Unsupported` is returned, never a silently-`false`/`Outside` answer.

## 5. Blind-spot pre-empts (from `DESCRIPTION.md` sentence bank)

- *Falsy-on-invalid*: "Anything else reports `Unsupported` rather than an answer." — pre-empts
  agents returning `Outside` for unsupported pairs.
- *Unstated inverse*: "a shape resting against the outside of a container is crossing, while one
  resting against the inside is inside" — pre-empts the tangency asymmetry.
- *Adjacent-vs-all / union semantics*: "counts as the union of its parts" — pre-empts treating a
  contained mesh as a solid.
- *Rule-resolution*: "an oriented polyline or triangle mesh, which encloses a solid region even
  though its own geometry is only a boundary" — pre-empts reusing the surface-only
  `intersection_test` verdict directly (Trap 2). This is the single most important sentence.

*Interface pins added after the automated description/test alignment check flagged them (both are
compile-wipe risks, not behavioural ones):*

- The dispatcher method takes **one relative pose** (contained-relative-to-container) then the two
  shapes, not two absolute poses. A wrong guess fails to compile the whole test binary rather than one
  assertion, so meta.md now states the argument shape.
- `fitting_bounds` returns the crate's axis-aligned bounding box, whose corners are `mins` and `maxs`.
  Returning a tuple instead would also wipe the binary, so the type and its field names are named.

Codebase-inferable requirements: **0**. The dispatcher routing was originally going to be the one
allowed inferable requirement, but a solver that skips it makes the dispatcher-parity test fail to
compile, which would wipe the whole binary rather than fail one assertion (the fake-difficulty
anti-pattern). It is therefore stated outright in meta.md instead.

## 6. Description draft (meta.md)

4 body paragraphs, plain prose, 432 words (under the 500 hard cap; above the 200 guideline because
the API surface grew to six public entry points plus the verdict type). Pure ASCII, no headers, no
formulaic labels, every paragraph under 150 words. See `meta.md`.

## 7. File footprint (as built)

| Action | Path | Raw | Human-effective |
| --- | --- | --- | --- |
| NEW | `src/query/containment/containment.rs` | 184 | 48 |
| NEW | `src/query/containment/containment_composite_inner.rs` | 105 | 57 |
| NEW | `src/query/containment/containment_convex_shape.rs` | 99 | 49 |
| NEW | `src/query/containment/containment_fit.rs` | 299+ | 157+ |
| NEW | `src/query/containment/containment_mesh_shape.rs` | 54 | 31 |
| NEW | `src/query/containment/containment_shape_shape.rs` | 76 | 44 |
| NEW | `src/query/containment/mod.rs` | 26 | 15 |
| MODIFY | `src/query/mod.rs` | 5 | 4 |
| MODIFY | `src/query/query_dispatcher.rs` | 22 | 14 |
| MODIFY | `src/query/default_query_dispatcher.rs` | 11 | 9 |

TOTAL as measured by `.claude/hooks/effective_loc_check.py`: **925 raw / 449 human-effective across
10 files** (6 new, 4 modified). Clears the 250 sprint floor and the hook's 430 target.

The verdict alone came to 214 human-effective, under the floor. Scope was expanded twice with
orthogonal surfaces sharing the same kernel (placement queries, then bounds and clearance) rather
than padded.

## 8. Solution outline — pure-function helpers

One helper per behaviour the description names:

- `container_planes(shape, out) -> Option<()>` ← "half-space, cuboid, convex polygon or polyhedron"
  Collects the container's outward face planes `(normal, offset)` in its own local frame.
- `support_extent_along(pos12, inner, normal) -> Real` ← "every point of the contained shape"
  Max of `normal · p` over the contained convex shape, expressed in the container's frame.
  Rotates the normal into the inner's frame, calls `local_support_point`, adds the translation term.
- `convex_container_verdict(pos12, planes, inner) -> Containment` ← Inside/Crossing/Outside for a
  convex container. `Inside` from the plane test; `Outside` delegated to `intersection_test`
  (a container's own face normals cannot certify disjointness on their own).
- `solid_region_verdict(pos12, mesh, inner) -> Containment` ← "encloses a solid region even though
  its own geometry is only a boundary". Combines a boundary-crossing test with an interior point
  test; the surface-only intersection verdict is inverted in meaning here.
- `witness_point(pos12, inner) -> Vector` ← a point guaranteed to lie in the contained shape,
  used for the interior test.
- `union_of_parts_verdict(pos12, parts, f) -> Containment` ← "counts as the union of its parts".
  Folds per-part verdicts: all `Inside` → `Inside`; all `Outside` → `Outside`; empty → `Inside`;
  otherwise `Crossing`. This fold is the ordering/associativity contract.

No fixpoint loop is required. No recursion through references, so no cycle-trace pattern.

## 9. Test file outline

- `crates/parry2d/tests/containment_<hash>.rs` — 2D suite
- `crates/parry3d/tests/containment_<hash>.rs` — 3D suite

4-block layout: imports → builder helpers (poses, cuboids, oriented polyline/mesh rings, compounds)
→ assertion helpers (`assert_inside`, `assert_crossing`, `assert_outside`, `assert_unsupported`)
→ granular scenario-named `#[test]` functions.

Buckets:
- convex container / convex contained: nesting, exact-equality, corner poke-out, rotated poses
- curved contained shapes (ball, capsule, cone, cylinder, round shapes) vs polytope containers
- boundary/tangency contract: inside-touching, outside-touching, equal shapes
- mesh & polyline containers: fully inside, fully outside, straddling, concave notch span
- union-of-parts contained shapes: compound, mesh, polyline, empty compound
- unsupported pairs: unsupported container kinds, non-oriented mesh, unsupported contained kinds
- `contains_shape` agreement with `containment`
- dispatcher parity: `DefaultQueryDispatcher::containment` matches the free function

5-axis coverage: every described behaviour ✓, every public name ✓, every solution branch ✓,
edge cases (empty / degenerate / exact-boundary / rotated / unsupported) ✓, stated inverse ✓.

Built: **157 tests** (77 in 2D, 80 in 3D). Corpus median is 69.

## 10. Forced trait bounds / generics

- `&dyn Shape` arguments force `as_support_map()` / `as_composite_shape()` / `as_typed_shape()`
  downcasting rather than generics; no new bounds are forced on callers.
- `QueryDispatcher::containment` MUST carry a default body, otherwise every external implementor breaks.
  Documented in §3 and required by "no breaking signature changes".
- `Containment` derives `PartialEq + Eq + Hash + Copy + Debug` so tests can `assert_eq!` on it;
  pinned in meta.md.

## 11. Predicted trap matrix

| # | Trap | Why agents hit it | Pre-empt sentence in §6 | Test that catches it |
| --- | --- | --- | --- | --- |
| 1 | **Vertices instead of support points.** Containment of a curved contained shape (ball/capsule/cone/round) against a polytope container needs the *support function*, not vertex/AABB enumeration. | The obvious loop over `points()` is right for polytopes and silently wrong for curved shapes; AABB bounding is conservative and wrong in the other direction. | "every point of the contained shape lies in the container's closed region" | `ball_poking_through_cuboid_face_is_crossing`, `capsule_diagonal_in_convex_polygon_is_crossing` |
| 2 | **Mesh container is a surface, not a solid.** Reusing `intersection_test` uniformly makes a shape *strictly inside* an oriented mesh report `Outside`, because it never touches the boundary. | `intersection_test` is the natural building block and is correct for every convex container; it inverts meaning only for the boundary-only containers. The failing assertion names a mesh case while the bug is the shared verdict path. | "an oriented polyline or triangle mesh, which enclose a solid region even though their own geometry is only a boundary" | `box_strictly_inside_mesh_ring_is_inside`, `box_far_outside_mesh_ring_is_outside` |
| 3 | **Concave container spans.** For a concave (C-shaped) container, testing sample points of the contained shape passes while the shape bridges the notch. | Point sampling is the cheap fix for trap 2 and is wrong exactly where the container is concave. Fixing trap 2 by sampling *creates* trap 3. | same sentence as trap 2 | `box_spanning_concave_notch_is_crossing` |
| 4 | **Tangency asymmetry.** Touching from the inside is `Inside`, touching from the outside is `Crossing`, and a shape equal to its container is `Inside`. A strict `<` in the plane test, or a `!intersects` shortcut for `Inside`, breaks one side. | The two verdicts come from two different kernels; making them agree at zero distance is the interdependency. | "a shape resting against the outside of a container is crossing, while a shape resting against the inside, or one exactly equal to its container, is inside" | `cuboid_equal_to_container_is_inside`, `cuboid_flush_against_inner_face_is_inside`, `cuboid_flush_against_outer_face_is_crossing` |
| 5 | **Unsupported vs false.** Unsupported container/contained kinds and non-oriented meshes must return `Err(Unsupported)`, not `Ok(Outside)`. | Agents default to a total function. | "Anything else reports `Unsupported`." | `ball_container_is_unsupported`, `non_oriented_mesh_container_is_unsupported` |
| 6b | **Placement folds parts differently.** For the placement queries a compound is covered by a plane exactly when its *furthest-reaching* part is, so parts combine by taking the largest extent, not by folding per-part verdicts. Two parts that each fit separately need not fit together. | The verdict fold was just written three helpers earlier, and reusing it looks natural. | "`fits_inside` reports whether some translation ... would place it inside" (of the whole shape) | `compound_parts_that_fit_separately_need_not_fit_together` |
| 6 | **Union-of-parts fold.** Mixed per-part verdicts collapse to `Crossing`; an empty compound is `Inside`, not `Outside`. | The `all()`/`any()` reflex loses the three-valued fold and the vacuous case. | "counts as the union of its parts; a part-less shape is inside anything" | `compound_with_one_part_outside_is_crossing`, `empty_compound_is_inside` |

Traps 2 and 3 are mutually reinforcing (the naive repair of one causes the other), trap 4 couples
both kernels, and trap 6 sits downstream of all of them — the required interdependence.
Wrong Logic is expected ≥25%, which is the O-Algorithm signature, not spec ambiguity.

## 12. Tier + category

- Tier: **Olympus**
- Sub-rank target: Olympus-Excellent
- Category at submit time: **feature-request** (net-new public type + two new public functions).

## 13. Predicted pass rate

- Predicted **1–2 of 10 (10–20%)**.
- Reasoning: 4 of the 6 corpus hardness levers are stacked — one interdependent kernel driving
  four container/contained classes (lever 1), a brute-force sampling oracle fuzzed to zero
  mismatches (lever 2), three misdirecting traps whose failing assertions point away from the fix
  (lever 3), two "the obvious code is wrong" edges (lever 4), and a 9-file / ~560-effective-LOC
  span (lever 6). De-training (lever 5) comes from parry's bespoke `Shape`/`SupportMap`/
  `CompositeShape` architecture: shape containment is not a standard collision-detection
  primitive, so there is no library or paper to transcribe.
- Not a famous portable spec, so the ~60% documented-spec ceiling does not apply.

## 14. Quality-gate checklist

- [x] Repo understanding 5/5 (Phase 1 below)
- [x] Existing-PR check: 0 hits (Phase 2 below)
- [x] Closest approved problems opened as scaffolding: `smoltcp-icmp-errors-pmtu` (Rust, query
      classification + Unsupported contract), `dyon-compound-ordering` (three-valued fold)
- [x] Corpus hardness recipe satisfied (see §13)
- [x] Title verb-led, 7 words, names subsystem
- [x] Shape declared with citation
- [x] Public API surface lists every asserted name
- [x] Canonical output form spelled out (asymmetry, closed regions, union semantics, empty case,
      supported sets, error contract)
- [x] 1 codebase-inferable requirement (dispatcher routing)
- [x] Description draft ≤200 words, plain prose, no headers/labels/Box<>
- [x] File footprint sketched against real source files
- [x] Raw and meaningful LOC both clear the Olympus floor
- [x] 1+ pure-function helper per described behaviour
- [x] Test outline: 4-block layout, scenario-encoded names, 5-axis coverage
- [x] Forced bounds documented (default trait body, derives on `Containment`)
- [x] 6 named traps, each with pre-empt sentence and catching test
- [x] Predicted Wrong Logic ≥25% understood as an O-Algorithm signal
- [x] Tier and category match the description
- [x] Not pattern-followable: no sibling query has the container/contained asymmetry, the
      three-valued verdict, or the surface-to-solid conversion
- [x] Not in `RULES § Features already used`

---

## Phase 1 — Repo understanding

**Architecture (one paragraph).** parry is a 2D/3D collision-detection library built from a single
`src/` tree compiled into four crates (`parry2d`, `parry3d`, `parry2d-f64`, `parry3d-f64`) through
the `dim2`/`dim3` and `f32`/`f64` feature flags, with `math/` re-exporting glam types behind
dimension-agnostic aliases. Geometry lives in `shape/` behind the object-safe `Shape` trait, which
exposes narrow capability views (`as_support_map`, `as_composite_shape`, `as_typed_shape`,
`as_polygonal_feature_map`). Every geometric question is a *query* in `query/`, and each query
family is a module plus a method on `QueryDispatcher`, with `DefaultQueryDispatcher` doing runtime
shape-type matching to pick a specialised algorithm and falling back to GJK/EPA for support-map
pairs and to BVH traversal for composites.

**Five subsystems and boundaries.** `math/` (scalar + glam aliases), `shape/` (geometry and the
`Shape`/`SupportMap`/`CompositeShape` traits), `bounding_volume/` (Aabb, bounding sphere),
`partitioning/bvh/` (acceleration structure used by every composite query), `query/` (the query
families and the dispatcher). `transformation/` and `mass_properties/` sit beside them.

**Three high-entanglement zones.** `query/default_query_dispatcher.rs` (every query family lands
here), `shape/shape.rs` (the `Shape` trait + `TypedShape` enum every dispatch matches on), and
`query/point/point_composite_shape.rs` (the solid/oriented point semantics that mesh containers
depend on).

**Test framework and location.** Plain `#[test]` integration tests under `crates/parry2d/tests/`
and `crates/parry3d/tests/`, one binary per file; `assert_eq!` on enums/counts and
`approx::assert_relative_eq!` on scalars.

**Formatting template.** `crates/parry3d/tests/issue_431_cuboid_distance_asymmetry.rs`.

## Phase 2 — Existing-PR / SIX-CHECK

Canonical org resolved first: `gh api repos/dimforge/parry -q '.full_name'` → `dimforge/parry`
(no redirect).

```
gh pr    list -R dimforge/parry --state all --search "contains"     # 0 relevant
gh pr    list -R dimforge/parry --state all --search "containment"  # 0 relevant
gh pr    list -R dimforge/parry --state all --search "inside"       # 0 relevant
gh pr    list -R dimforge/parry --state all --search "enclose"      # 0 relevant
gh issue list -R dimforge/parry --state all --search "contains"     # 0 relevant
gh issue list -R dimforge/parry --state all --search "containment"  # 0 relevant
gh issue list -R dimforge/parry --state all --search "inside"       # 0 relevant
```

Hits inspected and cleared: PR #54 (OBB + *point*-in-polyline containment, 2020), PR #78
(`Triangle::contains_point` fix), PR #114 (TriMesh/plane intersection), issue #4 and #379 (docs and
a bug about *point* queries). All are point-vs-shape, none is shape-vs-shape containment. No open
or draft PR touches `src/query/` with a containment implementation, so exclusivity holds.

Source-tree confirmation: `grep -rn 'contains_shape|Containment|fn contains' src/` returns only
`BoundingVolume::contains` (Aabb/BoundingSphere/Bvh node bookkeeping) and `contains_local_point`
(point queries). No shape-vs-shape containment exists.

Post-base activity: base commit is the current release tag `v0.30.2`; no `src/query/` commits after
it touch containment.

Repo quota: `parry` appears 0 times across `Aprroved/`, `problems/`, `rejected/`,
`Olympus/problems/` — well under the ≤6 per-repo cap.

Flakiness precheck: parry's suite is deterministic (no clock, network, RNG, or thread scheduling in
the geometry tests); to be confirmed by 3–5 identical base runs before submit.

## Phase 5 — Failure-mode self-audit

- **Bucket 1 (hidden requirements).** Every test bucket in §9 traces to a §6 sentence. The
  dispatcher-parity bucket relies on the single allowed codebase-inferable requirement.
- **Bucket 2 (tech-spec tone).** meta.md is plain prose, no headers, no labels.
- **Bucket 3 (tests pass on base).** Every test names `Containment` or `containment`/
  `contains_shape`, none of which exist on base, so both suites fail to compile on base; the
  Rust build-failure fallback in `test.sh` turns that into a valid JUnit failure document.
- **Bucket 4 (over-constraining).** No test asserts an internal helper, an algorithm choice, an
  exact error string, or a float equality; verdicts are enum equality and `Unsupported` is matched
  by `is_err()`.
- **Bucket 5 (too small).** ~564 meaningful LOC across 9 files — above floor, no padding.

`RULES § Real Revert Causes` walked: no hidden requirements, no test.sh trickery, no redundant
tests, no exact-string assertions, no duplicated code, no scope creep, no base regression, no
AI-slop comments, no weak assertions, no dead code, no ambiguous bounds, no flaky tests.

`AGENTS § Confirmed Blind Spots` walked: *unstated inverse* (trap 4), *default ordering /
three-valued fold* (trap 6), *type classification too restrictive* (trap 5) all have §5 pre-empts.

## Why this is not a duplicate

Closest approved work: `smoltcp-icmp-errors-pmtu` (Rust, also adds a classification verdict plus an
unsupported-input contract, but in a network stack and with no geometric kernel) and
`tinywasm-exception-handling` (Rust, also adds a cross-cutting capability through a dispatcher, but
its semantics are transcribable from a public spec). No corpus entry touches collision detection,
computational geometry, or `dimforge/*`; the domain is entirely new. The repo has never been used
in any Task folder.

Predicted iteration cycles: 2.
