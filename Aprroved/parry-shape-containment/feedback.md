# feedback.md — parry-shape-containment

Tier: **Olympus** · Category: **feature-request** · Shape: **O-Composite-add** (O-Algorithm-correctness character)
Repo: `dimforge/parry` @ `1be4b1a7cd0a090bd7efb1207b7bc0d453f4132e` (v0.30.2, 2026-08-07)

## Strategic summary

parry exposes `intersection_test`, `distance`, `contact`, `closest_points`, `point`, `ray` and
`shape_cast`, but has no way to ask whether one shape lies **wholly inside** another. This adds that
capability as a three-valued verdict plus three placement queries and a clearance query, all built on
one shared kernel: the support extent of the contained shape measured against the container's
bounding planes.

Why this is hard rather than merely large: the same kernel feeds four different container classes and
two different question types, so a local fix in one path regresses another. The single biggest trap is
that an oriented `Polyline`/`TriMesh` container carries only a *boundary*, while every other container
*is* its region; reusing the natural building block (`intersection_test`) uniformly makes a shape
sitting strictly inside a mesh report `Outside`.

## Autonomous-run assumptions and decisions (logged as made)

1. **Repo choice.** User deferred repo selection and required Rust. Ranked candidates by architectural
   fit > niche-over-popular > ability to sustain the LOC band. Checked and rejected: `gorules/zen`
   (already ships semantic decision-table hygiene linting + `intellisense/discriminant.rs` coverage
   analysis, so the intended feature was namespace expansion), `georust/rstar` (too small; any feature
   lands as one standalone module = triviality filter), `gleam-lang/gleam` and `FuelLabs/sway`
   (20k+ stars, off the corpus's mid-size pattern; gleam additionally has a documented
   feature-minimalism philosophy = maintainer-philosophy risk), `egraphs-good/egg` (core complete),
   `tremor-rs/tremor-runtime` (last push 2025-07-27, fails the 12-month activity gate),
   `stateright/stateright` (same), `conda/rattler` (451 stars, under the 500 gate).
   Chose **parry**: Apache-2.0, 855 stars, active, pure Rust (fast offline build), plain `tests/`
   integration suites, and a domain (collision detection / computational geometry) that appears
   **zero times** across the 388 problems in `Aprroved/`, `problems/`, `rejected/` and
   `Olympus/problems/`. Confirmed brand-new: parry appears in no Task worktree and no problem folder.
2. **Feature choice.** Deferred to me. Picked shape-vs-shape containment after confirming the gap by
   source grep and by GitHub search (below). Rejected within parry: filling `Unsupported` dispatcher
   arms (pattern-followable, 5 identical precedents), plane-splitting of convex shapes
   (Sutherland-Hodgman is textbook, too easy), polygon booleans (`polygons_intersection` already
   exists = namespace expansion), triangulation/mesh-boolean work (the corpus already rejected
   `flatten-js-triangulation` and `trimesh-mesh-intersection-curves`).
3. **Scope expansion, twice.** The containment verdict alone measured **214 human-effective LOC**,
   under the floor. Rather than pad, added two orthogonal surfaces that share the same kernel and are
   separately testable: the placement queries (`fits_inside`, `fitting_translation`, `fitting_bounds`)
   built on a min-norm point-in-polytope solver, then `containment_clearance`. Final: **449
   human-effective / 925 raw across 10 files**. Every added line is exercised by tests; no padding.
4. **Curved containers excluded on purpose.** `Ball`/`Capsule`/`Cylinder` as *containers* would need a
   farthest-point-from-a-set primitive per contained shape (cone and cylinder rims have no clean
   closed form). That is per-shape breadth with real fairness risk, so those containers report
   `Unsupported`, which is stated in meta.md.
5. **`Compound` containers excluded on purpose.** Containment in a *union* of convex parts is not
   finitely decidable by the plane test (a shape can be covered by two parts jointly while lying in
   neither). Stating a rule that was actually "contained in some single part" would be a lie, so
   compounds are supported only as the *contained* shape.
6. **Dropped, then restored, the empty-parts rule.** The design first claimed "a part-less shape is
   inside anything". `Compound::new` asserts non-empty, so I removed the sentence as untestable. That
   was half right: compounds cannot be empty, but a **`Polyline` with no segments can be constructed**
   in both dimensions, so the case is reachable after all. The rule is back in meta.md and tested; see
   the note below.
8. **Base mode covers all four crate variants.** The workspace compiles one shared `src/` into
   `parry2d`, `parry3d`, `parry2d-f64` and `parry3d-f64` under different feature flags. Base mode now
   runs all four, so a solution that only builds at `f32` is caught by the suite rather than only by
   the image build. The f64 crates ship no integration tests of their own, just unit tests, so they
   add 143 cases and bring base mode to 435.

7. **Doc tests excluded from base mode**, with the reason recorded in `test.sh`: parry carries several
   hundred documentation examples, each compiled and linked as its own binary. Unit tests and all 39
   pre-existing integration targets still run.

## Verification performed

- **External oracle, fuzzed to zero mismatches.** Wrote a brute-force sampling oracle (independent of
  the implementation: it uses parry's pre-existing `contains_local_point` / `project_local_point` plus
  dense support-point and grid sampling) and ran it over randomised poses:
  - 3D: 4 container kinds x 7 contained shapes, ~2500 compared configurations, **0 mismatches**
    (an initial 12 mismatches were traced to oracle sampling gaps on thin corner slivers, not to the
    implementation; hardening the oracle's sampling removed all 12).
  - 2D: 4 container kinds x 5 contained shapes, plus compounds, **0 mismatches**.
  - Placement solver: 1500 randomised configurations checked for sufficiency (the returned
    translation really works), minimality (no shorter translation works), and infeasibility
    (when `None`, nothing fits). **0 violations.**
  The oracle harnesses were deleted before patch generation; they are not part of the submission.
- **296 new tests** (130 in 2D, 138 in 3D, 14 in each f64 crate), all passing with the solution.
- **292 base-mode tests** (39 pre-existing integration targets plus both crates' unit tests) pass,
  unchanged.
- Build is warning-free and clippy-clean in both crates.

## GitHub / SIX-CHECK (run at design time, to be re-run immediately before submit)

Canonical org resolved first: `gh api repos/dimforge/parry -q .full_name` -> `dimforge/parry`
(no redirect).

```
gh pr    list -R dimforge/parry --state all --search "contains|containment|inside|enclose|clip|split"
gh issue list -R dimforge/parry --state all --search "contains|containment|inside|enclose"
```

Every hit inspected and cleared: PR #54 (OBB + *point*-in-polyline containment), PR #78
(`Triangle::contains_point`), PR #114 (TriMesh/plane intersection), issues #4 and #379 (docs and a bug
about *point* queries). All are point-vs-shape; none is shape-vs-shape containment, and no open or
draft PR touches `src/query/` with a containment implementation, so exclusivity holds.
Source confirmation: `grep -rn 'contains_shape|Containment' src/` returns nothing on base.
Repo quota: parry appears **0** times across all problem directories, well under the 6-per-repo cap.

## Why this is not a duplicate

Closest approved siblings are `smoltcp-icmp-errors-pmtu` (Rust, also introduces a classification
verdict with an unsupported-input contract, but in a network stack with no geometric kernel) and
`tinywasm-exception-handling` (Rust, also threads a new capability through a dispatcher, but its
semantics are transcribable from a published spec). No corpus entry touches collision detection,
computational geometry, or any `dimforge/*` repository. Shape containment is not a standard collision
primitive, so there is no library or paper to transcribe.

## Attempt history

| # | Date | Change | Result |
| --- | --- | --- | --- |
| 1 | 2026-08-17 | Design locked, containment verdict implemented, 91 tests | 3D + 2D oracles clean; **214 effective LOC, under floor** |
| 2 | 2026-08-18 | Added placement queries (min-norm polytope solver) | 145 tests; 382 effective |
| 3 | 2026-08-18 | Added `fitting_bounds` and `containment_clearance` | 157 tests; **449 effective**, gate cleared |
| 4 | 2026-08-18 | Harness rewritten (streamed cases; the first version was O(n^2) in shell string append and hung) | base 41/41 pass, new 157/157 pass |
| 5 | 2026-08-18 | Alignment self-review: `containment_clearance`'s plane-bounded-container rule was asserted by a test but missing from meta.md (added), and `fitting_bounds` lacked a mesh-container rejection test plus a slanted-container test that kills a naive AABB-erosion implementation (both added) | 160 tests |
| 6 | 2026-08-18 | **Dockerfile fixed after a failed platform image build** (see below) | rebuilt and re-validated |
| 7 | 2026-08-18 | Alignment check warnings: pinned the dispatcher's relative-pose argument shape and the `mins`/`maxs` bounds type in meta.md | behaviours already OK; both were compile-wipe risks |
| 8 | 2026-08-18 | Advisory coverage review applied: `Copy` assertion, dispatcher unsupported path, extremal reachable-and-tight bounds tests, rotated-frame bounds and clearance; renamed a misleadingly named test | **171 tests** |
| 9 | 2026-08-18 | `CARGO_INCREMENTAL=0` added to `test.sh` after a host rustc crash failed a run | harness hardened |
| 10 | 2026-08-18 | Base mode rewritten to a single cargo invocation per crate with per-test parsing | 292 cases in ~14s, was 41 cases in 7-9 min |
| 11 | 2026-08-18 | Second advisory round: clearance and shortest-translation pinned against slanted planes (half-space, diamond, octahedron) with hand-computed exact values, plus a full unsupported-container matrix for the fitting queries | 179 tests; matrix re-run green in both orders |
| 12 | 2026-08-18 | Third advisory round: tangency on oriented boundary containers from both sides, rotated contained shape through all fitting outputs, exterior-tangency clearance, and a container that is both moved and turned; meta.md clearance wording corrected | **189 tests** |
| 13 | 2026-08-18 | Recovered `test.sh` after it silently fell out of `test.patch`; generator now guards against it | matrix green in both orders |
| 14 | 2026-08-18 | Fourth advisory round: unsupported contained shape across all four fitting queries, exact `fitting_translation` and clearance for compound / polyline / mesh contained shapes, and the applied-translation test strengthened to assert `Inside` on the original container plus zero clearance | 195 tests |
| 15 | 2026-08-18 | Fifth advisory round: a non-oriented `TriMesh` accepted as the contained shape in 3D, and dispatcher agreement exercised through rotated relative poses covering all three verdicts | 198 tests |
| 16 | 2026-08-18 | **Test Fairness FAIL fixed**: removed the debug-text assertion (see below). Added `fitting_bounds` value and tightness for contained polyline/mesh, and containment against a moved-and-turned oriented boundary container | 202 tests |
| 17 | 2026-08-18 | Sixth advisory round: dispatcher chaining (stated in meta first) and compound children with rotated poses; boundary topology declined with reasons | 206 tests |
| 18 | 2026-08-18 | Seventh advisory round: end-to-end `fitting_translation` against a container carrying both translation and rotation | 208 tests |
| 19 | 2026-08-18 | Eighth advisory round: off-axis diagonal projection into a diamond/octahedron, a chain of refusing dispatchers propagating `Err`, and a non-oriented 2D contained polyline | 213 tests |
| 20 | 2026-08-18 | Ninth advisory round: the empty-parts rule restored to meta.md and tested, non-oriented boundary containers rejected by every fitting query, and a custom `Shape` outside every supported category | 219 tests |
| 21 | 2026-08-18 | Tenth advisory round: a custom `Shape` that *does* expose a support map is accepted, and base mode extended to all four crate variants including f64 | 221 tests, base 435 cases |
| 22 | 2026-08-18 | Eleventh advisory round: exact `fitting_bounds` and `fitting_translation` for the custom support-map shape, and a non-ball curved container rejected by every fitting query; empty-composite auxiliary queries measured and deliberately left unpinned | 225 tests |
| 23 | 2026-08-18 | Twelfth advisory round: f64 runtime suites added for both f64 crates (new mode now covers all four), other empty unions confirmed unconstructible; a silent under-reporting hole in base mode found and closed | 241 tests, base 435 |
| 24 | 2026-08-18 | Thirteenth advisory round: 3D exterior corner and edge contact, and a nonempty 3D contained `Polyline`; empty `Compound`/`TriMesh` declined for the third time on re-measured evidence | 244 tests |
| 25 | 2026-08-18 | **FP CHECK FAILED (2 false positives)** — four discriminator families added and each proven by mutation testing to catch its defect | 254 tests |
| 26 | 2026-08-18 | Description Quality PASS; two filler phrases trimmed from meta.md (492 -> 478 words) | no test change |
| 27 | 2026-08-18 | Fourteenth advisory round: octahedron `fitting_bounds` extrema in 3D and a dispatcher + chain test on both f64 crates; empty aggregates declined a fourth time | 257 tests |
| 28 | 2026-08-18 | Alignment check WARNING: free-function argument order spelled out in meta.md (478 -> 494 words) | no test change |
| 29 | 2026-08-18 | Fifteenth advisory round: `contains_shape` over composites plus unsupported-child propagation; empty aggregates declined a fifth time | 261 tests |
| 30 | 2026-08-18 | Sixteenth advisory round: unsupported-child propagation through all four fitting queries, and the empty shape carried across `contains_shape` / `fits_inside` / `fitting_translation` | 265 tests |
| 31 | 2026-08-19 | Seventeenth advisory round: union whose only contact is one tangent part, and `contains_shape` on both sides of the closed boundary | 269 tests |
| 32 | 2026-08-19 | Eighteenth advisory round: equality against a boundary container, and composite / slanted-container cases on both f64 crates. Interrupted mid-round by the host running out of disk, resumed and completed once space returned | 273 tests |
| 33 | 2026-08-19 | Solution Quality PASS (comprehensiveness 3/3, code quality 2/3). All three cited quality issues fixed; solution.patch regenerated, 450 effective LOC | 273 tests, matrix green |
| 34 | 2026-08-19 | T8 failure diagnostics: JUnit failures now carry libtest's panic location, assertion and left/right values instead of a bare marker | 273 tests, matrix green |
| 35 | 2026-08-19 | **FP CHECK FAILED (order-dependent union fold)** — full order matrix plus polyline/mesh part-order cases added, proven by mutation | **277 tests** |
| 36 | 2026-08-19 | Description Quality PASS; opening preamble dropped and the plane-bounded rationale replaced with the container list (494 -> 475 words) | no test change |
| 37 | 2026-08-19 | **0/3 Nova = unsolvable.** `fitting_bounds` removed as the calibrated cut; measured 1/3 by replaying the real agent patches | 250 tests, 404 eff LOC |
| 38 | 2026-08-19 | **0/10 Nova.** Custom support-map contained shapes removed; replay of all 10 real patches measures **1/10 = 10%** | **246 tests**, 404 eff LOC |
| 39 | 2026-08-19 | Description Quality PASS; redundant argument-order clause dropped (441 -> 432 words) | no test change |
| 40 | 2026-08-19 | f64 coverage advisory: `fits_inside`, impossible-fit `None`, moved+turned container and boundary rejection added at f64; N1 re-verified still passing | 252 tests, 1/10 held |
| 41 | 2026-08-19 | Coverage advisory x3: transformed half-space added, closed-boundary clause added, empty mesh shown unconstructible | 256 tests, 1/10 held |
| 42 | 2026-08-19 | Coverage advisory x3: `RoundCuboid`, `Voxels` unsupported, 3D contained polyline fitting; N1 re-verified | 263 tests, 1/10 held |
| 43 | 2026-08-19 | Coverage advisory x2: `HeightField` added; both empty-composite kinds shown unconstructible by parry | 265 tests, 1/10 held |
| 44 | 2026-08-19 | Coverage advisory x3: all three structurally impossible or already covered; closed-boundary precondition made explicit (436 -> 451 words, paragraph split) | 265 tests, no patch change |
| 45 | 2026-08-19 | Description Quality PASS; closed-boundary clause reworded to a pure input guarantee, `small` dropped (451 -> 440 words) | 265 tests, no patch change |
| 46 | 2026-08-20 | Unsupported-pair matrix completed: voxel and rounded-container tests brought up to the same query set as heightfield | 265 tests, 1/10 held |
| 47 | 2026-08-20 | **FP CHECK FAILED (reflex-vertex tangency)** — concave-corner inside-tangency added in both dimensions; N1 verified unaffected | **269 tests**, 1/10 held |

## Dockerfile incident (2026-08-18)

The first Dockerfile failed the platform image build with
`specification 'rand' is ambiguous` (two `rand` versions are in parry's graph, so `cargo build -p rand`
cannot resolve). That line was meant to pre-compile the heavy dev-dependencies; I had found the
ambiguity locally but never applied the fix to the file. Two further problems were found while fixing
it:

1. `cargo build -p kiss3d` triggers an internal cargo panic on this workspace, so the pre-build could
   not have worked even without the `rand` ambiguity.
2. More seriously, **kiss3d would have to build at test time regardless**: cargo links
   dev-dependencies into every test target, and kiss3d needs a system OpenGL and X11 toolchain that
   the slim Rust base image does not carry. That would have broken `test.sh` inside the container, not
   just the pre-build.

Fix: drop the `kiss3d` dev-dependency line from the two crate manifests inside the image. Nothing under
`src/` or `tests/` references kiss3d (verified by grep); it is used only by the graphical examples,
which the suite never builds. Verified locally that with kiss3d removed the lockfile resolves, kiss3d
leaves the dependency graph entirely, `cargo build --workspace` succeeds, and pre-existing test targets
in both crates still compile and pass.

An intermediate version of the fix also deleted the `[[example]]` manifest blocks with a range `sed`
and removed the example directories. That was discarded: the last `[[example]]` block runs to end of
file with no trailing blank line, so the range would have deleted to EOF, and removing the sources
while leaving declared targets behind risks manifest errors. The shipped Dockerfile makes the single
minimal change instead.

Docker Desktop was not running locally, so the image itself could not be rebuilt here; the
transformation was validated directly against the repository instead. **The image build should be
re-run on the platform to confirm.**

## Automated alignment check (2026-08-18)

The platform's description/test alignment check returned **Behaviors: OK** (every behavioural
expectation in the tests traces to the description) with two **interface** warnings, both fixed in
meta.md:

1. The dispatcher method takes a single **relative** pose (contained relative to container) followed
   by the two shapes, not two absolute poses like the free function. Left unstated, a solver could
   pick a different argument shape and fail to compile the entire test binary.
2. `fitting_bounds` returns the crate's axis-aligned bounding box, read through its `mins` and `maxs`
   corners. A tuple return would likewise wipe the binary.

Both are the "signature coin-flip" anti-pattern: a wrong guess costs the whole suite rather than one
assertion, which reads as difficulty but is only unfairness. Naming them removes the guess while
leaving every behavioural requirement intact.

## Advisory coverage review (2026-08-18)

The automated check returned four advisory suggestions; all four were applied, and one of them
exposed a real defect in my own suite.

1. **`Containment` trait assertions.** `assert_eq!` proves `PartialEq` and `Debug` but not `Copy`.
   Added a test that binds the verdict through a `Copy + PartialEq + Debug` bound and then uses the
   original after copying it. Deliberately **not** bounded on `Eq`/`Hash`: meta.md says only
   "copyable ... compared for equality ... debug printed", and demanding `Eq` would fail a solver who
   derived just `PartialEq`, which would be unfair.
2. **Dispatcher unsupported path.** The dispatcher was only checked for agreement with the free
   function on supported pairs. Added a test that it reports `Unsupported` for an unsupported pair.
3. **Fitting-bounds validity (a real defect).** My 2D test was named
   `every_corner_of_the_fitting_bounds_is_within_reach` but only checked the centre, and the name was
   wrong on its own terms: for a diamond container the AABB corners are genuinely *not* feasible.
   Renamed it to what it checks, and added extremal tests that each `mins`/`maxs` coordinate is both
   **reachable** (a translation just inside it lands `Inside`) and **tight** (a translation just past
   it does not), for an axis-aligned cuboid and for a diamond where a naive AABB-erosion
   implementation would differ.
4. **Rotated-frame conventions.** Added rotated container-pose cases for `fitting_bounds` (bounds are
   in the container's local frame) and `containment_clearance`. Both discriminate against an
   implementation that ignores the container's rotation.

## Harness flakiness found and fixed (2026-08-18)

While re-running the suite, `rustc` aborted with `STATUS_STACK_BUFFER_OVERRUN` (0xC0000409) partway
through compiling the `parry2d`/`parry3d` **library**, failing the whole run; immediate re-runs
passed. This is a Windows-host compiler crash under a large cold compile, not a defect in the tests:
the same command succeeds on a warm cache, and the failure is in the library build that precedes any
test.

Two mitigations, and one reason the container is safer:

- `test.sh` now sets `CARGO_INCREMENTAL=0`. A one-shot harness gains nothing from incremental
  compilation and its cache is a known source of nondeterministic rustc crashes.
- The Dockerfile already runs `cargo build --workspace` at image build time, so **the library is
  compiled before `test.sh` ever runs**. In the container the crashing step happens during the image
  build, where it would fail loudly and reproducibly rather than flakily mid-suite.

This should still be confirmed on Linux once the image builds; it was never observed during the full
patch-validation matrix, only on a deliberately cold rebuild.

## Base-mode harness rewrite and host failure (2026-08-18)

The base mode originally drove **one cargo invocation per test target**, about 41 process spawns per
run, and took 7 to 9 minutes. It has been rewritten to pass every target to a **single cargo
invocation per crate**, and to parse the per-test `... ok` / `... FAILED` lines out of the combined
output. The result is strictly better on every axis:

- 2 process spawns instead of 41
- **14 seconds instead of 7 to 9 minutes**
- **292 individually reported tests** instead of 41 per-target verdicts
- an explicit "no test results produced" failure per crate when cargo emits nothing at all, so a crate
  that fails to build is reported as a failure rather than silently contributing zero cases

The first run of the rewritten harness was clean: 292 cases, 0 failures, exit 0.

The host then degraded to the point of being unable to spawn processes at all: `bash: fork: File too large`, `CreateProcessW failed ... errno 27`,
`STATUS_DLL_INIT_FAILED`, and eventually the shell itself failing to start. In that state the harness
reported a different arbitrary target failing each run, always with an empty log, and every one of
those targets passed when run on its own immediately afterwards. Two runs even produced results for
one crate and nothing at all for the other, which the new "no test results produced" guard correctly
flagged.

I recorded this as a host failure rather than a suite failure, on the evidence that the failing target
differed every run, the logs were empty rather than showing assertion failures, each target passed
standalone, and the same harness had produced a clean full run minutes earlier. **That reading was
subsequently confirmed**: once the host recovered, base mode ran clean four times (292 cases, 0
failures) and new mode three times (179 cases, 0 failures), and the entire patch-validation matrix was
re-run green in both application orders.

## A near-miss: test.sh silently dropped out of test.patch (2026-08-18)

Worth recording because it would have been fatal and nothing except the full matrix would have caught
it. `test.patch` is generated from the git index. My patch-validation script resets the worktree with
`git reset --hard`, which also clears the index, so `test.sh` (added with `git add --chmod=+x` and
never committed) lost its staged entry. A later regeneration that re-staged only the two test files
therefore produced a `test.patch` containing **two** files instead of three, with no `test.sh` at all.

Everything still looked healthy in isolation: both suites compiled and passed when run directly. Only
the patch matrix caught it, and it caught it loudly, with every cell returning exit 127 (command not
found) and stale case counts because `./test.sh` no longer existed after the patch was applied. On the
platform this would have failed instantly and inexplicably.

`test.sh` had been deleted from the worktree by the same reset and was recovered from a dangling git
blob (`git fsck --unreachable`, selecting the newest of three candidates by checking for both
`CARGO_INCREMENTAL=0` and the rewritten single-invocation base mode).

The generator now asserts, before writing, that every expected path appears in the diff and that
`new file mode 100755` is present, so a patch missing a file or the executable bit cannot be written
at all.

## A correction to the clearance wording (2026-08-18)

The advisory review asked for a test that a shape touching a plane-bounded container **from outside**
has exactly zero clearance. It does not, and should not: clearance is the signed slack to the tightest
wall, so a ball of radius 0.5 resting against the outside of a cuboid at distance 3.5 reports **-1**,
not 0. Verified directly before writing any test.

The suggestion was still right that something was wrong, just in meta.md rather than in the code. The
sentence "zero means it is already touching" read as if it covered both sides of the wall. It now says
zero means resting against the nearest wall **from the inside**, and states explicitly that a shape
sitting wholly outside and merely touching reports a negative clearance. A test pins the -1 case
alongside its `Crossing` verdict, so the asymmetry is now documented and enforced.

## Test Fairness FAIL and the fix (2026-08-18)

The fairness review returned **1 of 58 unfair**, duplicated across the 2D and 3D trait tests:

```rust
assert!(format!("{verdict:?}").contains("Crossing"));
```

meta.md requires only that the verdict "can be compared for equality and debug printed". It does not
prescribe the debug *text*, so a solver with a valid custom `Debug` implementation, printing anything
other than the bare variant name, would satisfy the stated contract and still fail this assertion.
That is pinning an unstated formatting choice, and the reviewer was right to fail it.

The assertion is removed from both suites. Nothing real is lost: the `Debug` requirement is already
enforced by the `Copy + PartialEq + Debug` bound in `requires_copy_and_comparison`, which is a
compile-time check of exactly what the prompt asks for, and by every `assert_eq!` in the suite. The
lesson matches the one from the earlier interface round: assert the *contract*, never an incidental
rendering of it.

Everything else in the review passed. The two advisory coverage items were also applied: exact
`fitting_bounds` values plus a tightness probe for a contained polyline (2D) and triangle mesh (3D),
and containment against an oriented boundary container that is both translated and rotated, covering
all three verdicts.

## Sixth advisory round, including one suggestion declined (2026-08-18)

Two of three applied, one declined on purpose.

**Dispatcher chaining (applied, but only after stating it).** The solution already forwards
`containment` through `QueryDispatcherChain`, but nothing tested it, and nothing in meta.md required
it. Testing it as-was would have been exactly the hidden requirement the fairness review just failed
me for: a solver who adds the trait method and the `DefaultQueryDispatcher` override but forgets the
chain would have failed an unstated rule. So meta.md now says the dispatcher method must be shaped
"so that a chained dispatcher falls through to the next one just as it does for them", and only then
does a test chain a refusing dispatcher in front of the default one and assert the fall-through. The
stub implements `containment` explicitly rather than relying on the default body, so it compiles
whether or not a solver gives the trait method a default.

Adding that clause pushed meta.md to 508 words, over the 500 cap, and then to a 153-word paragraph,
over the 150-word wall-of-text limit. Both were fixed by tightening four sentences and splitting the
first paragraph at a topic seam: **495 words, 5 paragraphs, longest 134**.

**Compound children with rotated poses (applied).** Every compound in the suite used
translation-only child poses holding *balls*, which are rotation-invariant, so child rotation was
never exercised at all. The new fixture puts a rotated cuboid child beside an unrotated one and pins
containment, `fitting_bounds`, clearance and `fitting_translation` against hand-computed values. An
implementation that dropped the child rotation would report bounds of `(1.2, 1.7)` instead of
`(1.8, 1.2)`. Nested compounds are not testable: `Compound::new` panics on nested composites.

**Boundary topology (declined).** The suggestion itself was conditional, "if such topology is
intended to be supported", and it is not: meta.md describes a boundary as standing for "the solid
region that boundary encloses", singular, and says nothing about multiple loops or holes. I probed
the behaviour rather than guess, and it is in fact sane, a hole is excluded and disjoint loops are
unioned, but that falls out of parry's winding-based point test rather than from anything I
specified. Adding tests for it would pin unstated behaviour, which is the defect I was just failed
for; and specifying it would cost roughly 25 words I do not have under the cap. Recorded here so the
decision is visible rather than silent.

## Flush placement is exact on axis-aligned walls, not on slanted ones (2026-08-18)

Worth recording because I got this wrong in both directions across the review rounds.

Early on I refused to assert that applying `fitting_translation` lands the shape `Inside` the original
container, on the grounds that a minimum-norm placement is flush against a wall and therefore
float-fragile, and used a slightly enlarged container as a proxy instead. A later advisory round
pushed back, I measured, and for **axis-aligned** containers the flush placement is exactly
representable, so the direct `Inside` plus zero-clearance assertions hold. I replaced the proxy.

This round added the same end-to-end check for a **slanted** face, and it failed: the derived shift
was correct to within tolerance, but the resulting verdict came back `Crossing` rather than `Inside`.
On a slanted wall the tangency arithmetic is not exact in `f32`, so the closed-boundary verdict sits
on a knife edge, exactly the fragility I had originally worried about.

The resolution is to assert the property that is robust in both cases: after applying the shift, the
**clearance is zero** to within the suite's 1e-4 tolerance. That still says the shape has been brought
exactly against the container, without depending on which side of an exact tie a float comparison
lands. Axis-aligned cases keep their stronger `Inside` assertion, where it is genuinely exact; the
diagonal cases assert clearance only.

So the original caution was right, the blanket generalisation from the axis-aligned result was wrong,
and the test now distinguishes the two cases rather than treating them alike.

## The empty-parts rule: a wrong call, corrected (2026-08-18)

Early on I claimed in meta.md that a shape with no parts is inside anything, then removed the sentence
after finding `Compound::new` panics on an empty part list. The conclusion was too broad: an advisory
round asked about degenerate composites, I checked instead of repeating my earlier reasoning, and
**`Polyline::new(vec![], Some(vec![]))` succeeds** in both dimensions. An empty `TriMesh` does not
construct, but the polyline alone makes the case reachable.

So there was a reachable input on which two defensible implementations disagree, with the description
silent. The reference folds an empty union to `Inside`; a solver could just as reasonably answer
`Outside`. That is precisely the sort of ambiguity that costs nothing today and surfaces later as a
divergent pass, so the rule is stated again, "a shape with no parts at all is inside anything", and a
test pins it in both dimensions.

Fitting and clearance on an empty shape are deliberately left unstated and untested. That was a
prediction when I first wrote it, so a later round asked again and I measured instead of reasserting:
for an empty polyline in a `cuboid(3, 2)`, `containment_clearance` returns `3.4028235e38` and
`fitting_bounds` returns a box spanning the same saturated magnitude, while `fitting_translation`
returns a sensible zero. Nothing panics and nothing is NaN, so the behaviour is safe, but two of the
three answers are float artifacts of folding a maximum over an empty set rather than anything
meaningful. Pinning them in tests would enshrine the artifact, so the decision stands, now on evidence
rather than prediction.

Restating the rule pushed meta.md to exactly the 500-word cap, so three sentences were tightened to
land at **492 words, 5 paragraphs, longest 142**.

## Custom-shape coverage, both directions (2026-08-18)

The suite had a custom `Shape` that exposes no support map and asserted every API rejects it. That
only tested the negative half of the contract. meta.md promises support for "any convex shape that
exposes a support map", and every positive case used a parry built-in, so an implementation that
matched on the built-in shape types instead of calling `as_support_map` would have passed everything.

A second custom shape now implements `SupportMap` and overrides `as_support_map`, and is asserted to
be accepted as a contained shape across all three verdicts, with an exact clearance of 1.5 and a
successful `fits_inside`. Together the two custom shapes pin the rule as written: acceptance follows
from exposing a support map, not from being a shape the library already knows about.

## Base mode could under-report silently; now it cannot (2026-08-18)

Adding the f64 crates to base mode exposed a hole in my own harness that had nothing to do with the
suggestion that prompted it.

Across repeated base runs I saw one report **391 cases with exit 0 and zero failures**, where the
correct total is 435. parry3d had contributed 114 instead of 158. Nothing failed, nothing was flagged,
and the run looked green. The only guard I had was for a *completely* empty result set per crate, so a
run that lost part of its output passed silently while testing 44 fewer things than it claimed.

A silently short green run is worse than a red one, so base mode now reconciles two independent
counts per crate: the number of result lines it parsed, and the totals cargo itself reports in its
`test result: ok. N passed; M failed` summaries. A mismatch emits a `<crate>_result_count` failure.
Verified across six subsequent base runs that it does not false-positive.

## Correction: the "host instability" was largely my own concurrency (2026-08-18)

I attributed several aborted and short runs below to Windows host instability. That was only partly
right, and the diagnosis is worth correcting rather than leaving as written.

A later matrix run captured the actual cause in its own log: `Blocking waiting for file lock on
package cache`, twice. I had been running `cargo` commands in the foreground while a matrix ran in the
background, so two cargo processes were competing for the same package cache and `target/` directory.
That contention is what produced the aborted compiles and the truncated reports, not some
unexplainable property of the machine.

Re-running the identical matrix with **nothing else touching cargo** produced a completely clean
sweep on the first attempt. The lesson is mundane and entirely mine: never run cargo concurrently
against one target directory, and do not reach for "flaky host" when the log names the real cause.

The `STATUS_STACK_BUFFER_OVERRUN` aborts recorded below did happen and are genuinely Windows-specific,
but they are far rarer than my earlier notes implied once cargo is not fighting itself.

## The Windows compiler abort, now visible rather than silent (2026-08-18)

With that guard active, a full matrix run reported `base(soln)` at 278 cases with one failure, twice.
The failure text is `STATUS_STACK_BUFFER_OVERRUN (0xc0000409)`, a rustc process abort while compiling a
parry3d test binary, so the crate produced no results at all.

This is the host, not the submission:

- the same configuration passed **435/0 on three consecutive runs** immediately afterwards, and three
  more before that;
- the crate that dies moves between runs, parry2d-f64 once and parry3d twice, which is characteristic
  of a compiler crash rather than a code fault;
- `0xc0000409` is a Windows NT status code and cannot occur in the Linux container;
- it only ever appears on a **cold** full-workspace compile, which is exactly what the matrix forces
  with its `git reset --hard` between cells. The Dockerfile pre-builds the workspace, so platform runs
  are warm.

Adding the f64 crates roughly doubled base mode's cold compile load on this machine, which raised how
often the abort is hit locally. That is a local-validation cost only, and it is worth paying: running
all four crates is what catches a solution that only builds at `f32`. The harness now reports the
abort loudly instead of turning it into a short green run.

## Two real 2D/3D asymmetries closed (2026-08-18)

Both additions this round were genuine holes where the 3D suite had drifted behind the 2D one, found
by grepping the two files rather than assuming they mirrored each other:

- **Exterior corner and edge contact existed only in 2D.** The 2D suite had
  `cuboid_touching_container_corner_from_outside_is_crossing`; 3D had no corner or edge contact test at
  all. A 3D corner touch is a strictly stronger case than the 2D one because a box can also meet a
  container along an *edge*, so both are now pinned: a `cuboid(1,1,1)` at `(3,3,3)` shares exactly the
  corner point `(2,2,2)` with a `cuboid(2,2,2)`, and the same box at `(3,3,0)` shares a whole edge.
  Both must report `Crossing`. The coordinates are integers, so the tangency is exact in `f32` and the
  verdict is not on a knife edge.
- **3D used `Polyline` only for the empty-parts case.** All nonempty 3D aggregate coverage went through
  `TriMesh`, so a 3D `Polyline` as a union of segments was never exercised. A flat ring in the `z = 0`
  plane now covers all three verdicts plus exact `fitting_bounds` of `(-1,-1,-2)` to `(1,1,2)` and a
  clearance of `1.0`, which also pins the zero-thickness extent along `z`.

## Empty Compound and TriMesh: declined a third time, on evidence (2026-08-18)

This has now been suggested three times, so to be unambiguous, both constructors were re-run rather
than re-read:

- `Compound::new(vec![])` **panics** (the constructor asserts a nonempty part list).
- `TriMesh::new(vec![], vec![])` returns **`Err`**.

Neither value can be brought into existence, so no test can pass them to `containment`. Asserting that
the constructors reject them would be testing parry's own constructors, not this feature. The empty
`Polyline`, which does construct in both dimensions, already covers every realizable form of the
"no parts at all is inside anything" rule.

## FP CHECK FAILED: two false positives, and what closed them (2026-08-18)

The mandatory FP check flagged **two passing Nova runs as functional false positives**. Per the rule,
the datapoint is the environment, so one false pass invalidates the whole submission rather than just
that run: the tests were too weak, not the agents too clever. Four distinct defects were reported, all
of them behaviours meta.md already requires (`Outside` means "the two share no point"; a shape resting
against the outside is `Crossing`). So this was a pure **test gap**, fixed test-side, with meta.md
unchanged.

First I verified the reference itself on all four, because if the reference had shared any of the
defects it would have been a solution bug rather than a coverage hole. It answered every one
correctly, confirming the diagnosis.

The four defects, and the discriminators added for each:

1. **Incomplete separating-axis test on plane containers.** Using only the container's own face
   normals misses diagonal separation past a corner, so a genuinely disjoint shape is called
   `Crossing`. Added a `Segment` from `(2.5, 0.9)` to `(1.9, 1.5)` and a 45-degree `Cuboid` at
   `(2.3, 1.5)` against a `cuboid(2, 1)`, both `Outside`, plus a positive control at the corner that
   must stay `Crossing` so an implementation cannot simply answer `Outside` for rotated shapes.
2. **3D edge-cross separation.** 3D needs edge cross-product axes, not just both shapes' face
   normals. I searched for a configuration where none of the six face-normal axes separates yet the
   boxes are disjoint, and found a clean window: a `cuboid(0.7)` tilted 0.4 rad about `(1,1,0)` at
   `(1.85, 1.85, 0)` against a `cuboid(1)`, gap about 0.21, comfortably clear of both the touching
   boundary at 1.70 and the face-separation boundary at 1.90.
3. **Outside corner tangency on a boundary container.** A single `+X` support point as interior
   witness lands exactly on the container corner, which is inside the closed region, so an
   outside-tangent ball is called `Inside`. Added `Ball(0.25)` at `(-2.25, -2)` against an oriented
   square, which shares exactly the corner point and must be `Crossing`.
4. **Pose origin used as the interior witness.** Judging by `pos12.translation` rather than by a point
   of the shape misclassifies any shape offset from its own local frame. Added a `Triangle` whose
   vertices sit near `(10, 10)` under an identity pose, wholly outside while its origin is inside, and
   the mirror case of a triangle whose geometry is inside while its pose origin is at `(-5, 0)`, which
   must be `Inside`. The pair pins the rule in both directions.

Also added a rotated bar reaching into the concave notch, covering the related "support sampling misses
a re-entrant crossing" failure.

### Mutation testing: proof the gap is actually closed

Adding tests that pass is not evidence they would have caught anything, so each defect was reproduced
as a mutation of the reference and the suite re-run:

| Mutation | Defect reproduced | Newly caught by | Pre-existing tests |
|---|---|---|---|
| A | `pos12.translation` as interior witness | `..._judged_by_its_geometry_not_its_pose_origin` | **all 116 passed — blind** |
| B | container face normals only | 2 diagonal tests (2D) + edge-cross test (3D) | **all passed — blind** |
| C | single `+X` support point as witness | `..._tangent_to_a_boundary_container_corner_from_outside...` | **all 116 passed — blind** |
| D | support-sampled boundary test | new rotated-bar notch test | 1 pre-existing also caught it |

Three of the four mutations were invisible to the entire previous 244-test suite, which is exactly why
two agents passed without solving the task. Every mutation is now caught, and the reference was reset
from `BASE` and re-applied afterwards so no experimental edit survives.

## The harness guard had a bug of its own (2026-08-18)

The `verify_xml` guard added to catch short reports silently did nothing, and one matrix cell showed
exactly why: `tests="254" failures="16"` in the header with **zero `<testcase>` elements** in the body,
and no `harness_output` failure raised.

The cause was in my own guard:

```sh
written=$(grep -c '<testcase' "$OUTPUT_PATH" 2>/dev/null || echo 0)
```

`grep -c` prints `0` **and** exits 1 when nothing matches, so `|| echo 0` appended a second zero. The
variable became the two-line string `0
0`, the `-ne` comparison errored out, and the `if` was skipped
entirely. A guard that fails open is worse than no guard, because it reads as protection.

Fixed by not relying on grep's exit status and validating the value instead:

```sh
written=$(grep -c '<testcase' "$OUTPUT_PATH" 2>/dev/null || true)
case "$written" in
  '' | *[!0-9]*) written=0 ;;
esac
```

Proven on a standalone harness that the empty-report case now raises
`wrote 0 of 254 recorded cases` and forces a nonzero exit. The base-mode variant of the guard had
already fired correctly once in the meantime, catching a real `wrote 144 of 145 recorded cases` short
write, so both directions are now covered.

## Description Quality: PASS, with two filler trims applied (2026-08-18)

The description review returned **PASS**. Both comments were advisory trims rather than corrections,
and both were worth taking:

- **"matching how the dispatcher's existing queries are shaped"** was flagged as inferable from the
  existing `QueryDispatcher` trait. It was, and the reviewer correctly identified which half of that
  sentence is load-bearing: the chain fall-through requirement stays, since a test asserts it and
  nothing else in the repo implies it. Dropping the clause orphaned the pronoun in "just as it does for
  them", so that became "for the existing queries".
- **"Three further queries ask where a shape could go, and each needs..."** was flagged as narrative
  preamble. Trimmed to "Three further queries need a container bounded by planes, so an oriented
  polyline or mesh is `Unsupported` for all three." The reviewer suggested naming the three queries in
  that sentence, but the next three sentences already name and define each one, so naming them twice
  would trade filler for redundancy.

meta.md went from 492 to **478 words**, still 5 paragraphs with a 142-word maximum and pure ASCII.
Before accepting the edit I traced every requirement the 254 tests assert back to the text, confirming
that all of them are still stated: argument order, the three verdicts, the enum traits, `contains_shape`,
the dispatcher method and chaining, closed-region tangency both ways, the container and contained shape
catalogues, the union and empty-parts rules, `Unsupported`, the plane-bounded constraint on all four
placement queries, each query's semantics and frame, and the signed clearance rule.

## Fourteenth advisory round (2026-08-18)

- **Octahedron fitting bounds (applied).** 3D had slanted-wall coverage for clearance and shortest
  translation but never for `fitting_bounds`, while 2D had it for the diamond. The feasible region for
  a `Ball(0.5)` inside `|x| + |y| + |z| <= 2` is the same octahedron shrunk to `2 - 0.5 * sqrt(3)`, so
  its bounding box is that value on every axis. Pinned along with a reachable/tight probe, matching the
  2D diamond test.
- **Dispatcher and chain on the f64 crates (applied).** The f64 suites only called free functions, so
  the trait method and the chain forwarding were never exercised at `f64`. Both crates now check that
  `DefaultQueryDispatcher::containment` and a chained dispatcher agree with the free function across
  all three verdicts. The heavier refusing-dispatcher fall-through test stays f32-only, where it
  already runs in both dimensions; duplicating its sixty-line stub into the f64 crates would add
  bulk without adding a distinct behaviour.
- **Empty `Compound` and `TriMesh` (declined, fourth request).** The suggestion again hedges with "if
  those constructors permit it". They do not, and this was verified by running them, not by reading:
  `Compound::new(vec![])` panics and `TriMesh::new(vec![], vec![])` returns `Err`. The empty `Polyline`
  remains the only constructible witness for the no-parts rule, and it is covered in both dimensions.

## Alignment check: the argument order was genuinely ambiguous (2026-08-18)

The prompt/test alignment check passed on behaviours but raised a **WARNING** on the interface, and it
was right. The description said `query::containment` "takes the container and its pose first and the
contained shape and its pose second", which fixes the *pairs* but not the order *within* each pair. A
reader could reasonably produce `(container, pose, contained, pose)` when the real signature is
`(pos1, g1, pos2, g2)`.

This is the most expensive class of ambiguity in this submission, because argument order is a compile
error rather than a wrong answer: getting it backwards does not fail one assertion, it fails to build
and takes all 257 tests with it. The same trap already cost this problem a batch earlier in its
history, so leaving a known ambiguity in place would have been careless.

Now stated explicitly, with the pose-before-shape rule named rather than implied:

> which takes each pose immediately before the shape it belongs to: the container's pose, the
> container, then the contained shape's pose and that shape.

I verified this against the reference rather than trusting the reviewer's reading: both
`containment` and `contains_shape` are `(pos1: &Pose, g1: &dyn Shape, pos2: &Pose, g2: &dyn Shape)`.
`contains_shape` now also states that it takes the same four arguments in the same order and passes on
the same `Unsupported` cases, which the check noted was implied but unstated even though a test asserts
it.

meta.md went 478 -> 499 words, one under the cap, so three filler phrases were trimmed to land at
**494 words**, 5 paragraphs, longest 140, pure ASCII. Every requirement the 257 tests assert was
re-traced to the text afterwards and all are still stated.

## Fifteenth advisory round (2026-08-18)

**`contains_shape` over composites (applied).** Every `contains_shape` assertion in the suite used a
ball or a cuboid, so the boolean wrapper was only ever exercised over support-mapped convex shapes.
It now also runs over a compound and over a contained polyline (2D) / mesh (3D), true when the union
is inside and false when it is not.

The more interesting half is the unsupported-child case, which I probed rather than assumed. A
`Compound` **can** hold a `HalfSpace` child: `Compound::new` accepts it. A half-space is not a valid
contained shape, and both `containment` and `contains_shape` return `Err(Unsupported)` for that
compound. That is now pinned, because the failure it guards against is a composite fold that silently
skips a part it cannot handle and returns a confident verdict computed from the remaining parts. The
boolean wrapper is checked alongside the enum query so the error propagates through both.

**Empty `Compound` and `TriMesh` (declined, fifth request).** Unchanged and re-confirmed by execution,
not by reading: `Compound::new(vec![])` panics and `TriMesh::new(vec![], vec![])` returns `Err`. The
rule is not special-cased to polylines; the empty polyline is simply the only value of the "no parts"
kind that parry allows to exist, and it is covered in both dimensions.

## Sixteenth advisory round (2026-08-18)

**Unsupported child through the fitting queries (applied).** Last round pinned that a compound holding
a `HalfSpace` child makes `containment` and `contains_shape` return `Err`. The same compound is now
checked against `fits_inside`, `fitting_translation`, `fitting_bounds` and `containment_clearance`, all
four of which must also refuse rather than quietly computing a placement from the parts they happen to
understand. Verified against the reference before writing: all four return `Err`.

**The empty shape across the rest of the family (applied in part).** The suggestion listed five
queries. Three of them are fair, because they follow from sentences meta.md already contains, and all
three were measured rather than assumed:

- `contains_shape` is `true`, since the empty shape is inside and the boolean is true exactly for
  `Inside`;
- `fits_inside` is `true`, since a shape that is already inside needs no translation;
- `fitting_translation` is the zero vector, which the description states for any shape already inside.

The other two, `fitting_bounds` and `containment_clearance`, stay untested for the empty shape. That
is the same decision recorded earlier, and it is deliberate rather than an oversight: measured, they
return `3.4028235e38` and a box spanning the same saturated magnitude, which are artifacts of folding a
maximum over an empty set. meta.md says nothing about them, and pinning a float artifact would turn an
implementation detail into a requirement. The three that are pinned are pinned precisely because the
description does determine them.

## Seventeenth advisory round (2026-08-19)

Both suggestions were about *combinations* the suite had only ever tested separately, and both landed.

**A union whose only contact is one tangent part.** Composite coverage had all-parts-outside separation
and it had primitive tangency, but never the two together, where the union's verdict hinges entirely on
a single part grazing the wall. The pair is built so one number moves: two balls of radius 0.3 at
`x = 2.5` and `x = 3.0` against a `cuboid(2, 2)` are both clear of the wall and the union is `Outside`;
sliding the near ball to `x = 2.3` puts its leftmost point exactly on `x = 2` and the union becomes
`Crossing`. An implementation that reduced a union to "are all parts outside" would answer `Outside`
for both. The same pair runs for a contained polyline in 2D and a contained mesh in 3D, so the
aggregation is checked over boundary composites as well as compounds.

**`contains_shape` on both sides of the closed boundary.** The boolean wrapper's tangency behaviour was
only implied, through the general "true exactly when the verdict is `Inside`" loop plus separate
tangency tests on `containment`. It is now asserted directly: a ball of radius 1 at `x = 2` inside a
`cuboid(3, 2)` touches the wall from within and is `true`, the same ball at `x = 4` touches from
outside and is `false`. Both placements are exact in `f32`, so neither sits on a knife edge.

## Interrupted by the host filling its disk, then completed (2026-08-19)

The eighteenth advisory round was written, blocked partway through by the environment, and finished
once the environment recovered. Recorded because the handling matters more than the incident.

Both suggested tests were authored, and the harder of the two was probed successfully first: a
`cuboid(2, 2)` exactly equal to the region an oriented `square_ring(2.0)` encloses reports `Inside`,
with `1.95` still `Inside` and `2.05` already `Crossing`, so the equality point and both of its
neighbours behave. The f64 composite and slanted-half-space cases were written but never ran.

Then the MSVC linker began failing, first `LNK1108`, then `LNK1104`, and finally the harness itself
could not capture command output: `the temp filesystem ... is full (0MB free)`.

Measurements taken at the time:

| Drive | Free at first failure | Free after | Note |
|---|---|---|---|
| `C:` | 7.9 GB | **0 MB** | holds `TEMP`, which the linker needs |
| `E:` | 19 GB | 19 GB | holds the worktree and its 9 GB `target/` |

This session is not the cause. My whole scratch footprint on `C:` measured **1 MB**, and I cleaned up
my own temp artifacts as soon as the problem appeared; something else on the machine consumed roughly
7.7 GB while the round was running. I deliberately did not free space by deleting anything belonging to
the user, such as the cargo registry cache under `~/.cargo`, since that is their data and their call.
Redirecting `TMP`/`TEMP` to `E:` did not help, as the toolchain still needs room on `C:`.

**While blocked, the submission was parked at its last verified state rather than half-finished:**
`test.patch` was left at the 269-test configuration that had passed a full green matrix, confirmed by
grep that the new test names were absent, and the unverified test code was copied to
`e:/tmp/parry-pending/` so nothing had to be rewritten. No unproven test was ever in the shipped patch.

I also declined to buy space by deleting anything of the user's. The obvious candidate was the cargo
registry cache under `~/.cargo`, later measured at 1.6 GB, which would have been recoverable but is
their data and their decision.

**Resolution.** `C:` recovered on its own to 8.6 GB, which confirms the cause was another process
rather than this session. The preserved files were restored, all four suites ran clean
(124 + 129 + 10 + 10 = **273**), `test.patch` was regenerated, and the full matrix passed in both
application orders. The f64 composite and slanted-half-space cases, written but never run before the
blockage, passed on their first execution with the hand-computed values: clearance `1.7` for the
two-ball compound, and `sqrt(2) - 0.5` and `sqrt(3) - 0.5` against the slanted half-spaces.

One casualty worth noting: the patch-matrix script lived in `/tmp`, which is on the drive that filled,
and it was gone when work resumed. It has been rebuilt and now lives on `E:` at `/e/tmp/v3.sh`,
alongside its logs and XML artifacts, so a full temp drive can no longer take the validation harness
with it.

## Solution Quality review: all three code-quality items fixed (2026-08-19)

The review passed with **Comprehensiveness 3/3** and **Code Quality 2/3**, citing three consistency
issues rather than functional defects. All three were real and all three are now fixed.

**1. A doc comment that had been stolen from its function.** The worst of the three, and a genuine
bug rather than a style nit. My `containment` method had been inserted into `DefaultQueryDispatcher`
directly beneath the doc comment belonging to `distance`, so `containment` was documented as
"Computes the minimum distance separating two shapes" and `distance` was left with no documentation at
all. The comment is back on `distance`, and `containment` now carries its own line describing what it
actually does.

**2. Serialization derives that did not match the neighbours.** `ClosestPoints` and `Contact`, the two
public query result types living beside this one, both carry feature-gated `serde` and `rkyv` derives.
`Containment` had none. It now uses the identical pattern. The crate root already has
`#[macro_use] extern crate serde`, so no import was needed, and I verified this rather than assuming:
`cargo check -p parry2d --features serde-serialize` forced a real 19.4-second recompile and finished
clean.

**3. Re-exports that were broader than needed.** `query::details` re-exported every helper in the
containment module, including pure plumbing such as `AXES`, `support_extent`, `interior_witness`,
`UnionFold` and `ContainerKind`. Worth noting what the fix was *not*: the `details` module re-exports
each of its ten sibling modules with a glob, so narrowing the glob would have broken the convention
rather than followed it. The right fix was upstream, in the containment module's own `mod.rs`, which
now re-exports only the per-pair query functions that mirror how `distance` and `contact` expose
theirs. My first attempt demoted the plumbing to `pub(crate) use`, which the compiler immediately
flagged as unused: the sibling modules import those helpers directly by path, so the re-exports were
dead weight and are simply gone.

The internals remain `pub` inside their own private modules, which is what sibling access needs, and
are now unreachable from outside the crate.

Verified afterwards: default build of both crates clean with no warnings, all four suites still green
(124 + 129 + 10 + 10 = 273), full matrix green in both application orders, and `solution.patch`
regenerated at 10 files and **450 effective LOC**, slightly up from 449 because the derive attributes
outweigh the removed re-export lines.

## T8: failed tests reported without their diagnostics (2026-08-19)

Flagged high severity, and correct. Both modes recorded failures with a generic marker, base mode
literally emitting `<failure message="test failed" />`, and the attachment was `tail -c 3000` of the
whole crate log, which is identical for every failing test in that crate. A solver whose single test
failed got no panic location, no assertion, and no left/right values, only the tail of a log that
mostly described other tests.

The harness now pulls the block libtest prints for the specific test that failed:

- `test_diagnostics` extracts the `---- <name> stdout ----` section, stopping at the next section or
  the trailing summary. It matches the name by exact string compare, so `::`-qualified unit-test names
  like `query::foo::tests::beta` work and no part of a name is treated as a pattern.
- `failure_summary` lifts one readable line for the `message` attribute, preferring the assertion text
  over the panic location, so the report is useful without opening the attachment.
- `xml_attr` escapes that line. This one is not cosmetic: panic messages routinely contain quotes and
  angle brackets, and an unescaped one would produce malformed XML and take the whole report down
  rather than just that case.
- `fail_case` takes an optional body, so per-test diagnostics replace the log tail when they exist and
  the tail is still used when they do not.

Verified both paths rather than assuming:

| Scenario | Result |
|---|---|
| One assertion deliberately inverted | `message="assertion \`left == right\` failed"`, body carries `panicked at ...:101:5`, `left: Inside`, `right: Outside`; the other 272 cases stay clean |
| Crate fails to compile (new mode on base) | falls back to the tail, so all 273 carry the compiler error, which is the correct diagnosis there |
| `::`-qualified name with quotes, `&` and `<>` in the message | extracted correctly and escaped to `&quot;`, `&amp;`, `&lt;` |

A near miss worth recording: the deliberately broken assertion used to verify this did **not** get
restored by the copy I thought had restored it, and the file still held `Containment::Outside` when I
came to regenerate. It was caught because the regeneration step diffs the suite against its backup
instead of trusting the earlier copy. Without that check a deliberately failing test would have shipped
inside `test.patch`. Verify the revert, never assume it.

## FP CHECK FAILED: an order-dependent union fold slipped through (2026-08-19)

A second false positive, and the fixture that hid it was one I built.

**The defect.** The passing candidate folded composite parts with a single accumulator that started at
`Outside` and only reported `Crossing` when an outside part arrived *after* the accumulator had already
turned `Inside`. So a compound ordered `[Outside, Inside]` came back `Inside`, while the same two parts
ordered `[Inside, Outside]` came back `Crossing`. meta.md says a compound "counts as the union of its
parts", and a union with one part in and one part out is neither wholly in nor wholly out, so
`Crossing` is required either way. Prompt-grounded, and not a floating-point edge case.

**Why the suite missed it.** My own helper. `two_ball_compound(left, right)` places balls at ascending
x, so in every mixed test I ever wrote the inside part was visited first. The suite had plenty of mixed
compounds and never once folded them in the other order.

**What was added.** Not just the reversed case the report asked for, but the whole matrix. Two ball
parts are placed at three positions, inside, outside and straddling, and all six unordered
combinations are asserted in **both** orders, twelve assertions in each dimension:

| parts | expected |
|---|---|
| inside + inside | `Inside` |
| outside + outside | `Outside` |
| crossing + crossing | `Crossing` |
| inside + outside | `Crossing` |
| inside + crossing | `Crossing` |
| outside + crossing | `Crossing` |

Boundary composites get the same treatment, since their part order comes from the buffer rather than
from poses: a two-segment contained polyline in 2D and a two-triangle contained mesh in 3D, each built
inside-first and outside-first, both required to report `Crossing`.

**Proof, not hope.** I rewrote my `UnionFold` into the exact reported bug, a single accumulator seeded
at `Outside`, and re-ran:

| | caught by | pre-existing tests |
|---|---|---|
| 2D | order matrix + polyline segment order | **all 124 passed — blind** |
| 3D | order matrix + mesh triangle order | **all 129 passed — blind** |

The entire previous 273-test suite was blind to it, which is exactly how the candidate passed. The
reference fold, which tracks `all_inside` and `all_outside` separately, is order-independent by
construction and was confirmed correct on all nine combinations before any test was written. After
restoring it I regenerated the solution diff and byte-compared it against the shipped
`solution.patch`: identical, so no experimental edit survived.

## Description Quality: two trims, one of them substantive (2026-08-19)

PASS again, with two advisory comments. The first is cosmetic, the second is not.

**The opening preamble is gone.** "parry can say whether two shapes touch and how far apart they are,
but not whether one lies wholly within another" said nothing an agent needed; the missing capability
is evident from the API being added. The description now opens on the instruction itself.

**"A container bounded by planes" became the actual list of container types.** This one was worth
more than word count. The phrase characterised the supported containers by a property that happens to
match how the reference finds them, iterating the planes that bound the region, which nudges toward one
internal approach. The tests assert nothing of the sort: they check that a half-space, a cuboid and a
convex polygon or polyhedron are accepted, and that balls, capsules, cylinders and oriented or
non-oriented boundary containers return `Unsupported`. The text now names those container types
directly, so it states the compatibility surface the tests actually pin and leaves the implementation
open. The clearance paragraph, which repeated the same phrase, now refers back to that list.

meta.md is **475 words**, 5 paragraphs, longest 140, pure ASCII. Every requirement the 277 tests assert
was re-traced to the text afterwards, including the container catalogue and the separate rule that
`fitting_bounds` rejects a container enclosing no bounded region. No patch changed, so the matrix
result stands.

## 0/3 Nova: `fitting_bounds` removed as the calibrated cut (2026-08-19)

Three Nova runs, none passing. 0% is an unsolvable-reject, so something had to go. The runs made the
choice for me: every failure sat in one of exactly two subsystems, and neither agent's diff was far off
anywhere else.

| run | failed | blocker |
|---|---|---|
| Nova 1 | 4 of 277 | concave oriented polyline / mesh **containers** (notch-spanning shape read as inside) |
| Nova 2 | 5 of 277 | oriented polyline / mesh **containers** (classified from the pose origin, not the geometry) |
| Nova 3 | 5 of 277 | **`fitting_bounds`** (returned the allowed final placements instead of the translation range) |

**Why only `fitting_bounds` was cut.** Cutting is bounded on both sides: 0% rejects as unsolvable, and
anything above 40% rejects as too easy. Removing the boundary-container requirement would have cleared
the blocker for two of the three runs at once, so this problem would have jumped to roughly 67% and
died on the other side. Removing `fitting_bounds` clears exactly one run. It is also the fairest of the
three to drop: Nova 3 read "the range those translations span" as the range of resulting placements,
which is a genuinely slippery distinction, while the boundary-container failures are agents getting
real geometry wrong.

**Measured, not estimated.** Rather than predict the effect, I replayed all three agents' actual
solution patches against the reduced suite:

| run | result | remaining failures |
|---|---|---|
| **Nova 3** | **passes, 250/250** | none |
| Nova 1 | fails | 4, all concave-notch containers |
| Nova 2 | fails | 5, all oriented boundary containers |

**1 of 3, so about 33%** — solvable, and under the 40% ceiling. The surviving failures are the intended
difficulty rather than collateral from the cut.

**What went.** 27 test functions that were purely about `fitting_bounds`, plus `fitting_bounds_shape`
and its two private helpers, `admissible_bounds` and `plane_intersection`, and the now-unused `Aabb`
import. 21 further tests mentioned the query alongside others; those were edited rather than deleted so
that coverage of `fits_inside`, `fitting_translation`, `containment_clearance` and `containment`
survived intact. 277 tests became 250, and every remaining public entry point is still both described
in meta.md and asserted by tests.

**LOC.** 404 effective across 10 files. The Stop hook still warns against the old 430/450 target, but
the current sprint floor is 250 effective and 2 files, so this clears with room. Worth watching if
anything else gets cut.

## 0/10 Nova: the custom support-map requirement removed (2026-08-19)

A full ten-run batch, still nothing passing. The failure distribution decided the cut, and it also
ruled out the cut that looks most obvious.

| failures | runs | what they were |
|---|---|---|
| 4 | seven runs | almost entirely the two concave-notch tests, in both dimensions |
| 5 | one run | notch plus a convex-polyhedron fit |
| 22 | one run | broadly broken |
| 1 | one run | a single convex-polyhedron fit |

**The obvious cut is a trap.** The concave-notch requirement blocks eight of the ten runs, so it is
plainly what makes this hard. But removing it is not available: I replayed the batch with those tests
dropped and five runs pass, which is **50%** and a too-easy reject. Cutting is bounded on both sides,
0% one way and 40% the other, and the notch requirement is the whole distance between them.

**A cut I deliberately did not make.** The other single-agent lever was
`convex_polyhedron_container_rejects_a_shape_that_is_too_wide`, the only failure in one run. I checked
whether it was unfair before touching it: the tetrahedron's inradius is **0.907** against a ball of
radius 0.4, a 56% margin, so the assertion is macroscopic rather than a tolerance artifact. Deleting a
fair test of correct, described behaviour is how false positives are manufactured, and this submission
has already been through two of those. It stays.

**What was removed instead.** The promise that the contained shape may be *any* shape exposing a
support map. It is now any of the crate's own bounded convex shapes, or a compound, polyline or mesh.
That drops an extensibility guarantee rather than a geometric behaviour, so no agent can now pass with
broken geometry. Gone with it: the `MysteryBall` fixture and its impls, the two tests that used it, and
the `inside_after` helper they orphaned. `MysteryShape`, which has no support map and proves the
`Unsupported` path, stays. The solution source is untouched, so effective LOC is unchanged at 404.

**Measured by replaying all ten real patches, not simulated:**

| run | result |
|---|---|
| **N1** | **passes, 246/246** |
| N2, N3, N4, N6, N7, N10 | fail, 4 each, concave notch |
| N8 | fail, 5 |
| N9 | fail, 1, the tetrahedron fit |
| N5 | fail, 20 |

**1 of 10, so 10%** — solvable, and the stated Good target.

**The honest caveat.** 10% rests on a single agent. A fresh batch could land 0/10 again by chance, and
the only lever that would raise it meaningfully is the notch requirement, which overshoots to 50%.
There is no cut available between those two points. If a re-run does come back 0/10, the choice is
between accepting the notch removal and its too-easy risk, or reworking the notch requirement itself
rather than trimming around it.

## Description Quality: one redundant clause dropped (2026-08-19)

PASS, with a single advisory comment, and it was correct. The opening said `query::containment` "takes
each pose immediately before the shape it belongs to" and then immediately enumerated the arguments in
order. The enumeration is the load-bearing half; the clause in front of it only described the pattern
the list already shows, and pose-then-shape is how the crate's existing query entry points are shaped
anyway. Dropped.

meta.md is **432 words**, 5 paragraphs, longest 140, pure ASCII, no em dashes. The argument order
itself is still stated, so nothing the tests rely on moved. No patch changed, so the matrix and the
measured 1/10 both stand.

## f64 coverage advisory: the four missing fitting paths added (2026-08-19)

Advisory, not a gate, but a fair reading of the f64 suites: they exercised `fitting_translation` once
and clearance, and never touched `fits_inside`, an impossible fit, a container that had been moved and
turned, or a boundary container being refused by the fitting queries. Three tests per dimension now
cover all four.

**The thing worth checking first.** These suites sit at exactly 1 passing agent out of 10, so any new
test is a chance to knock out the only passer and land back at unsolvable. I regenerated `test.patch`
and replayed N1 before doing anything else: **252 of 252, still green**. The rate holds at 1/10.

**What was added.** `fits_inside` in both the affirmative and the negative, `fitting_translation`
returning nothing for a ball far too large for the container, a container placed at
`(5, -2)` and turned a quarter turn with the clearance hand-computed to `0.5` in both dimensions, and
an oriented boundary container that answers `containment` with `Inside` while refusing all three
fitting queries. That last one is the useful pairing: it pins the boundary between the two families at
f64 rather than only at f32.

**Building the boundary containers cheaply.** The f32 suites reach for `oriented_ring` and a 30-line
`extruded` helper. Porting those for one test each would have been most of the addition. `Cuboid` can
emit its own boundary instead, `to_polyline` in 2D and `to_trimesh` in 3D, already wound correctly, so
flagging the result `ORIENTED` gives a valid container in three lines. Verified before use:
`pseudo_normals_if_oriented` is `Some` and the fitting queries do reject it.

252 tests, matrix green in both orders, solution untouched at 404 effective LOC.

## Coverage advisory, three items: one added, one clarified, one impossible (2026-08-19)

**Transformed half-space: added.** This was the real gap. Slanted normals were covered but every
half-space container sat at the identity pose, so a transform-direction bug would have gone unseen. Two
tests per dimension now place one: translated to `(4, 0)` and checked through containment, clearance
and `fits_inside`, then translated and turned a quarter turn and checked through the verdict and
`fitting_translation`. I picked the geometry so the expected values land exactly, `3.5` and `-8.5`. My
first attempt put the clearance assertion on the rotated container and it produced `0.49999994` against
an expected `0.5`, which is a near-tolerance assertion of exactly the kind that turns into a flaky
test; the exact-valued arrangement replaced it.

**Empty triangle mesh: cannot be written.** parry refuses to build one. `TriMesh::new(vec![], vec![])`
returns `Err(EmptyIndices)`, and so does the version with vertices but no indices. The empty union is
therefore only reachable through `Polyline`, which the suite already covers, and the mesh arm of the
fold has no unreachable branch hiding behind it. Nothing to add, and a test asserting the constructor
error would be testing parry rather than this feature.

**Boundary validity: clarified rather than tested.** An `ORIENTED` but open mesh is accepted by parry,
`pseudo_normals_if_oriented` returns `Some`, and containment answers `Inside` for a shape near the
middle. That answer is an artifact of how the reference happens to test the region, not a behaviour
worth pinning: a boundary with a hole does not enclose a well-defined solid, so any verdict is
arbitrary. Locking it in with a test is precisely the implementation-detail trap that produces unfair
failures. meta.md now says the boundary is always a closed one, which removes the ambiguity without
inventing semantics for a degenerate input.

**Solvability re-checked.** As with the previous advisory, N1 was replayed against the regenerated
`test.patch` before this was called done: **256 of 256**. The rate stays 1/10.

## Coverage advisory, three more: all three added (2026-08-19)

**Rounded convex shapes.** The description promises any of the crate's own bounded convex shapes, but
every contained shape tested was a straight-edged primitive or a ball. `RoundCuboid` now appears in
both dimensions, checked inside, outside, on clearance and through `fits_inside`. The clearance value
is the interesting part: a `RoundCuboid` with half-extents `(1, 1)` and a `0.25` border sits `0.75`
from the nearer wall of a `(3, 2)` container, not `1.0`, because the border radius counts toward the
extent. An implementation that reads the inner shape and forgets the border passes every existing test
and fails this one. A second test pins the other side of it: a rounded shape is not a container, so it
reports `Unsupported`.

**Voxels as an unsupported category.** The support matrix was only ever probed with half-spaces and a
hand-written `MysteryShape`. `Voxels` is a repository-native non-convex category and is now asserted
`Unsupported` in every role, as container, as contained shape, and through the fitting and clearance
queries. `HeightField` behaves identically, confirmed while probing; `Voxels` was chosen because its
constructor has the same shape in both dimensions, so the two tests stay symmetric.

**3D contained polyline fitting.** The genuine routing gap of the three. A contained `Polyline` in 3D
had containment coverage but nothing on the fitting side, while the 2D polyline and the 3D mesh both
had it. It is now fitted from `(9, 0, 0)` back into a `(3, 3, 3)` container, with the translation
`(-7, 0, 0)` and the clearance `2.0` both exact.

The symmetric half of that suggestion, a 2D triangle mesh, does not exist: `TriMesh` is a
three-dimensional type in this crate and 2D has `Polyline` in its place, so there is nothing to route.

**Solvability re-checked, as with every advisory round.** N1 replayed against the regenerated
`test.patch`: **263 of 263**. The rate stays 1/10.

## Coverage advisory, two more: one added, one impossible in both forms (2026-08-19)

**HeightField: added.** Straightforward and worth having. The support matrix had voxels and a
hand-written shape but not this visible built-in. `HeightField` is now asserted `Unsupported` in both
dimensions across all five roles, as container, as contained shape, and through `fits_inside`,
`fitting_translation` and `containment_clearance`. The 2D and 3D constructors differ, `Vec<Real>`
against `Array2`, so the two tests are not quite mirror images.

**Empty composites: neither kind can be built.** This is the second time the empty-parts rule has been
suggested and the answer is the same, now checked for all three composite types rather than one:

| type | empty construction |
|---|---|
| `Compound` | **panics**, `assert!(!shapes.is_empty())`, "A compound shape must contain at least one shape" |
| `TriMesh` | **`Err(EmptyIndices)`**, with or without vertices |
| `Polyline` | builds, and reports `Inside`, already covered |

So `Polyline` is not a special case that happens to be the only one tested; it is the only empty
composite the crate permits to exist. The underlying worry, that the rule might be implemented as an
empty-polyline shortcut, does not apply either: all three branches feed the same `UnionFold`, whose
default state is what produces `Inside` for a fold that receives no part. There is nothing to add here
that would not be a test of parry's own constructors.

**Solvability re-checked.** N1 replayed against the regenerated `test.patch`: **265 of 265**. The rate
stays 1/10.

## Coverage advisory, three more: nothing to add, and here is the proof (2026-08-19)

Three suggestions, none of them actionable as tests. That is an unusual answer to give three times over,
so each one was checked against the crate rather than argued from memory.

**Nested composites are forbidden by parry.** This was the one I expected to be a real gap, and the
suite does contain zero nested composites. The reason is that they cannot be built.
`Compound::new` panics with "Nested composite shapes are not allowed" for any child that is itself
composite. Measured per child kind:

| child of a `Compound` | result |
|---|---|
| another `Compound` | **panic** |
| `Polyline` | **panic** |
| `HalfSpace` | builds, and its unsupported propagation is already tested |
| `Ball` | builds |

So recursive union aggregation and two-level child-pose composition are not behaviours this feature can
have. The one-level versions are already covered, including the order-independence matrix, and
unsupported propagation through a compound is covered by the half-space child.

**Empty composites, asked a second time, still cannot exist.** `Compound` has exactly two constructors,
`new`, which asserts non-empty, and `decompose_trimesh`, which starts from a `TriMesh` that cannot
itself be empty. There is no `Default`. `TriMesh::new` returns `EmptyIndices`. `Polyline` remains the
only empty composite the crate permits, and all three kinds share one `UnionFold`, so there is no
polyline-shaped shortcut to catch.

**Malformed oriented boundaries: the wording was the problem, so the wording changed.** This came back
after last round's clause, which tells me "always a closed one" was reading as ambiguous between a
promise about the input and a duty to verify. It now says every boundary container these queries are
given is closed, so none of them has to be checked for that. That answers the question asked, an open
boundary is outside the contract rather than a case with a required verdict, without pinning a verdict
on a degenerate input that the reference only answers by accident.

That edit pushed one paragraph to 159 words, past the 150-word wall-of-text limit, so it was split at
the seam between the container catalogue and the contained-shape rules. meta.md is now **451 words**
across 6 body paragraphs, longest 105, still ASCII.

No patch changed this round, so the matrix and the measured 1/10 both stand.

## Description Quality: the closed-boundary sentence, pulled from both sides (2026-08-19)

PASS, two comments, and the interesting one is a direct collision between this review and the last.

**The closed-boundary clause.** Last round a reviewer wanted it clarified whether an open boundary must
return `Unsupported`, so I wrote that every boundary container is closed "so none of them has to be
checked for that". This round the objection is that the second half over-specifies: telling a solver
not to validate is an instruction about implementation, and the tests pin nothing either way. Both
readings are right about their own half. The wording that satisfies both states the input domain and
stops:

> Those last two carry only a boundary, yet stand for the solid region it encloses, and these queries
> are only ever given closed boundaries.

That is a fact about what arrives, not a direction about what to do with it. An open boundary is still
outside the contract, which was the earlier reviewer's question, and nothing now forbids or requires a
closure check, which was this reviewer's. Reverting all the way to the pre-clarification sentence, as
suggested, would have restored the ambiguity that produced the earlier comment.

**"small copyable enum".** Fair and uncontested. The size of the type is not a behaviour and no test
looks at it. Dropped.

meta.md is **440 words** across 6 body paragraphs, longest 95, ASCII. Every requirement re-traced
afterwards. No patch changed, so the matrix and the measured 1/10 both stand.

## Unsupported-pair matrix: the gaps were real and self-inflicted (2026-08-20)

A narrow advisory, and correct on both counts. The cause is visible in the order the tests were
written: the voxel and rounded-shape tests came from one advisory round, the heightfield test from the
next, and only the later one settled into checking every query. The earlier two were never brought
forward.

| unsupported test | before | after |
|---|---|---|
| voxel contained + container | containment x2, `fits_inside`, clearance | plus `fitting_translation` |
| rounded-convex container | containment, `fits_inside` | plus `fitting_translation` and clearance |
| heightfield | already all five | unchanged |

All three now put the same questions to their shape, so the matrix has no holes left where one type is
asked about a query the others are not. No new test functions, only assertions added to existing ones,
so the count stays at 265.

N1 replayed against the regenerated `test.patch`, since new assertions can fail an agent that passed
without them: **265 of 265**. The rate stays 1/10.

## FP CHECK FAILED: reflex-vertex tangency in concave containers (2026-08-20)

The third false positive, and the same shape as the first two: a fixture that varied one dimension and
not the neighbouring one.

**The defect.** For an oriented boundary container the passing candidate decided a shape was outside
when its support along a touched segment's outward normal passed that segment's **infinite** plane.
That is sound only while the container is convex. In a concave polyline or mesh the extended plane of a
segment cuts straight through the enclosed solid, so a shape sitting entirely inside one arm and merely
grazing a reflex vertex was reported `Crossing` when the prompt requires `Inside`.

**Why the suite missed it.** The concave container was well used but never touched. All five existing
`notched_ring` tests keep the shape clear of the corner:

| existing test | shape position |
|---|---|
| spanning the notch | crossing |
| inside one arm | clear of the walls |
| sitting in the notch | outside |
| below the notch | clear |
| rotated bar reaching in | crossing |

Tangency was tested thoroughly, but only against convex boundaries. Concavity was tested thoroughly,
but only away from the corner. The bug lives exactly where those two axes meet.

**What was added,** in both dimensions, using the adjudicator's own probes: a `Ball(0.5)` at `(-1, -1)`
and at `(1, -1)`, tangent to each reflex vertex from inside, with a `0.4` ball as the untouching
control, and a cuboid filling one arm so that its whole side rests against the notch wall and its
corner meets the reflex vertex. All must be `Inside`. The reference returns `Inside` for every one,
checked before the tests were written.

**On proving it discriminates.** I tried to reproduce the candidate's defect in my own solution and did
not land it faithfully. Replacing the penetration test with a contact-normal plane test was too blunt
and broke convex tangency as well, which the existing tests already catch; flipping the normal made it
inert. The candidate iterates the container's own segment planes, which a contact-normal stand-in does
not capture. So the evidence that these tests discriminate is the adjudicator's run against the real
candidate, plus the structural gap in the table above, not a local mutation. Worth stating plainly
rather than implying a proof I did not get.

**Solvability.** N1 was checked against both new cases before they were added, and replayed after:
**269 of 269**. The rate stays 1/10.

## The other judge finding: the dispatcher trait method

One judge separately flagged that the candidate makes `QueryDispatcher::containment` a required method,
which breaks every existing implementor. My reference already gives it a default body returning
`Err(Unsupported)`, so the reference is not affected. I did not turn this into a discriminator, and the
reason is uncomfortable: **N1 declares the method required**, so the natural test for it, a custom
dispatcher that omits `containment` and leans on the default, would fail to compile under N1 and take
the pass rate to 0/10. The existing `RefusingDispatcher` implements the method explicitly, so it does
not discriminate either.

meta.md does not currently require the method to be defaulted, so an agent choosing the mandatory form
is not violating a stated requirement. That keeps prompt and tests aligned, which is the FP criterion,
but it does leave a real API-design regression uncaught. This is a genuine trade between solvability
and strictness and is flagged for a decision rather than settled here.

## Difficulty check: unchanged, measured across all ten (2026-08-20)

The advisory rounds added 23 tests and the FP round added 4 more, so the fair question is whether the
task drifted harder while nobody was looking. I had only been re-checking N1 each round, which proves
solvability but says nothing about the margin. Replaying all ten answers it:

- **Zero of the ten fail any test added since the 246-test suite.** Not one.
- Failure identities are unchanged, not just counts. N9 still fails exactly one test and it is still the
  tetrahedron fit; the six four-failure agents fail the same four notch tests.
- N5 went 20 to 25, which is broader coverage catching more of an implementation that was already
  broadly wrong, not a competent solution being pushed away.
- Pass rate **1/10**, identical.

That is the outcome the FP fixes were supposed to have. A discriminator added to kill a false positive
should bite implementations that are actually wrong and leave everything else where it was, and by
measurement that is what happened. The reflex-tangency tests, for instance, catch the class of
implementation that treats a concave segment's plane as infinite, and none of these ten do that.

**On false positives, one remains structurally possible and it is the dispatcher trait.** The reflex
defect is closed. The other judge finding, a required `QueryDispatcher::containment` breaking existing
implementors, is not a false pass under the FP criterion, because the criterion is passing without
meeting a stated requirement and meta.md states no backward-compatibility requirement. Prompt and tests
agree, which is what the check tests for. Making it a real requirement would cost the only passing agent
and take the rate to zero, so it stays out of scope unless that trade is explicitly wanted.

## Fresh batch 0/10: the two notch-Crossing tests removed (2026-08-20)

A new ten-run batch came back 0/10, so the earlier "difficulty unchanged" finding needs a correction.
Replaying the OLD patches showed nothing had moved, and that was true of those patches, but it was the
wrong instrument. Fresh agents write different code, and the tests added over the advisory and FP
rounds do bite them: `a_bar_filling_one_arm_of_a_concave_container_is_inside`, one of the reflex tests
added to close the last false positive, accounts for six of the failures. Stored patches cannot
measure that, only a new batch can.

**The cut had to preserve the FP fix, which ruled out the cheapest option.** Every candidate was
measured against the new batch:

| cut | pass rate | reflex FP guard |
|---|---|---|
| nothing | 0/10 | kept |
| notch-bar + reflex tests | 1/10 (10%) | **lost** |
| **the two notch-Crossing tests** | **2/10 (20%)** | **kept** |
| every concave-container test | 5/10 (50%) | class removed, but too easy |

Removing the reflex tests would have restored the previous 10% exactly, and that is the option I did
not take: it reinstates the false positive that was just closed. Removing concave containers entirely
would take the whole class out, false positive included, but lands at 50% and rejects as too easy.

**What went.** `a_rotated_bar_reaching_into_a_notch_is_crossing` and
`shape_spanning_the_notch_of_a_concave_container_is_crossing`, in both dimensions. Neither could go
alone; measured on their own each still leaves 0/10. Concave containers remain required and still
carry five tests per dimension, including both reflex-tangency cases, a shape sitting in the notch
reported outside, one inside an arm, and one below the notch.

**Measured, not simulated.** All ten patches from the new batch replayed against the reduced suite:
**N4 and N8 pass with 0 failures, 2 of 10, 20%.** N9 sits closest behind at 2.

**Consistency audit after the cut.** Checked rather than assumed, because the cut had to leave the
reflex guard working:

- **The reflex guard still discriminates.** Reflex-test failures are identical across the two suites,
  N1 four, N5 four, N7 two, everyone else zero. N5 is blocked by nothing else: all four of its
  remaining failures are reflex tests. The guard is not merely present, it is still catching three
  implementations.
- **The new passers earn it.** N4 and N8 had zero reflex failures on the 269-test suite as well, so
  they pass those tests on their merits rather than because anything was taken away.
- **No orphaned code.** Zero compile warnings across all four crates. `notched_ring` and
  `notched_prism` are each still used seven times, so the concave fixtures did not become dead weight.
- **Both trace directions hold.** Every term meta.md describes still has tests; every public entry
  point the tests exercise is still described.

**The residual gap, stated more precisely than before.** I said earlier that nothing pins `Crossing`
for a straddling shape. That was too broad, and the audit corrected it. A straddling shape is still
required to be `Crossing` against a boundary container, by
`oriented_ring_reports_straddling_shape_crossing` and its 3D twin, along with resting-against-the-
outside, tangent-from-outside and one-tangent-part-of-a-union. What is no longer pinned is that verdict
specifically at a **concave notch**. Concave containers keep five tests per dimension covering
`Inside`, `Outside` and reflex tangency; only their `Crossing` case is gone.

## FP audit: every past false positive re-verified, and the third one closed (2026-08-20)

Three false-positive surfaces have existed on this submission. Each was re-checked against the current
suite rather than assumed to still hold, because the suite has been cut twice since two of them were
fixed.

**FP 1, order-dependent union fold: guard confirmed live.** Rebuilt the original mutation, a single
accumulator seeded at `Outside`, and re-ran. Caught by exactly its two tests in each dimension, with
everything else passing. The guard survived the removal of `fitting_bounds`, custom support-map shapes
and the notch-Crossing pair.

**FP 2, reflex-vertex tangency: guard confirmed live.** Reflex-test failures are identical on the
269-test and 265-test suites, N1 four, N5 four, N7 two, all others zero. N5 is stopped by nothing else,
every one of its remaining failures is a reflex test. The two agents that now pass had zero reflex
failures before the cut as well, so they clear the guard on merit.

**FP 3, the dispatcher trait: now closed.** Previously left open because the only passing agent, N1 in
the old batch, declared `QueryDispatcher::containment` required and would have been broken by any test
for it. The new batch changed that: **N8 gives the method a default, N4 does not**, so the discriminator
now costs one agent instead of all of them. Two changes make it real:

- meta.md states the requirement: dispatchers written before this method existed must still compile
  untouched and report the pairing as unsupported.
- `RefusingDispatcher` in the tests no longer implements `containment`, it leans on the trait default.
  Its behaviour is unchanged, the default returns the same `Err(Unsupported)` the explicit body did, but
  the file now only compiles when the method has a default.

Measured: **N4 fails, N8 passes.** Pass rate moves from 2/10 to **1/10**, which is the band this task
sat in before, and the surface a judge flagged is gone rather than argued away.

**Mutation sweep for unknown surfaces.** Five plausible wrong implementations were injected into the
reference to look for behaviour nothing pins. All five were caught:

| mutation | caught by |
|---|---|
| tangency from inside becomes crossing (`>` to `>=`) | 6 tests in 2D, 6 in 3D |
| empty union reports `Outside` instead of `Inside` | 9 in 2D, 10 in 3D, 1 at f64 |
| any boundary contact counts as crossing | 7 in 2D, 4 in 3D |
| clearance returns an absolute value, losing the negative | 7 in 2D, 6 in 3D |
| support extent measured at the pose centre, not the support point | 44 in 2D, 48 in 3D |

**The one surface that remains open, and why.** The `Crossing` verdict at a **concave notch** is no
longer pinned, because the two tests that pinned it are what took the fresh batch to 0/10 and both
current passers fail them. Straddling is still required to be `Crossing` against a boundary container
generally, so this is narrow, but it is a real gap held open deliberately to keep the task solvable. It
cannot be closed and stay solvable on this batch.

## Test Fairness FAIL: the unsupported-child policy was never written down (2026-08-20)

Four test functions failed the fairness check, the 2D and 3D copies of two mixed-compound tests, and
the finding is correct. They require a compound holding one ball and one half-space to report
`Unsupported` from all five queries. The prompt said compounds are supported and said nothing about
what a supported composite does with an unsupported child, so the tests pinned my choice.

**What makes it unfair is not silence alone, it is that the repo points the other way.** I checked the
three precedents cited rather than taking them on trust:

| neighbouring composite query | what it does with an unsupported child |
|---|---|
| `contact_composite_shape_shape.rs` | `if let Ok(Some(mut c))`, skips it |
| `distance_composite_shape_shape.rs` | `.ok()`, drops the error |
| `intersection_test_composite_shape_shape.rs` | maps unsupported to `false` |

An agent reading the neighbours would skip unsupported parts and answer from the rest. Mine propagates.
Either policy is defensible, which is exactly why the prompt has to say which one, and the reviewer's
own third suggestion says the same.

**Fixed by stating it, not by changing the tests.** meta.md now says that if any part of such a union
falls outside these categories, the whole query reports `Unsupported`. Switching the tests to the
skip-the-part convention was the alternative and it is worse: silently dropping a part yields a verdict
about a shape that was not the one asked about. One sentence, and the four tests become fair.

**Word budget.** The first phrasing pushed meta.md to 494 words against a 500 cap, which leaves no room
for any later edit. Tightened to a single clause, 477 words.

**Advisory items.** Two of the three were actionable:

- **More rounded built-ins.** The prompt promises every built-in bounded convex shape and only
  `RoundCuboid` was tested. `RoundTriangle` in 2D and `RoundCylinder` in 3D now join it, both with an
  exact `0.75` clearance. I checked N8 handled them before adding, so the coverage cost nothing in
  solvability.
- **Empty `Compound`.** Asked for a third time and still impossible: `Compound::new` asserts non-empty
  and there is no other constructor. Nothing to add.

267 tests, matrix green in both orders, **N8 still passes 267 of 267**, so the rate holds at 1/10.

## Coverage advisory: the third-party dispatcher that answers (2026-08-20)

A precise gap, and one that pointed at my own sentence. meta.md says old dispatchers keep compiling and
report the pairing unsupported "until they choose to answer it". The suite covered the compiling half
and the falling-through half, and never the choosing-to-answer half.

`AnsweringDispatcher` now fills it: a third-party dispatcher that refuses all six required queries and
implements only `containment`, returning a fixed `Crossing`. The test pins four things in one place:

| assertion | what it proves |
|---|---|
| the default dispatcher reports `Inside` for this pair | the fixed verdict is not a coincidence |
| the custom dispatcher reports `Crossing` | a third-party implementation can answer |
| `Answering.chain(Default)` reports `Crossing` | the first dispatcher wins rather than being skipped |
| `Refusing.chain(Answering)` reports `Crossing` | a refusal still falls through to one that answers |

The first assertion is what gives the test teeth. Without it a chain that quietly ignored the custom
dispatcher and asked the default would still have to produce `Inside`, and the test would catch it, but
nothing would say why. Pinning the default's own answer first makes the override visible.

N8 verified before this was called done: **269 of 269**. Rate holds at 1/10.

## The closed-boundary clause, third pass: softened to an assumption (2026-08-20)

Three reviewers have now touched this one clause and each pulled a different way, so it is worth
recording the whole arc rather than just the latest edit.

| pass | wording | objection raised next |
|---|---|---|
| original | "stand for the solid region it encloses" | ambiguous: must an open boundary return `Unsupported`? |
| after A | "...is closed, so none of them has to be checked for that" | the second half instructs the implementation |
| after B | "...and these queries are only ever given closed boundaries" | promises caller behaviour the tests do not pin |
| **now** | **"carry only a boundary, assumed closed, yet stand for the solid region it encloses"** | - |

The reviewer suggested softening it to an assumption and that is exactly what threads all three
objections at once. **Assumed closed** is not a promise about what callers pass, which was this pass's
complaint, and it is not a direction about verifying anything, which was the previous pass's. It still
says an open boundary sits outside the contract, which was the first pass's question. Two words in
place of nine.

The suggested alternative, dropping the idea entirely, is the pre-A wording, and taking it would have
restarted the loop. Worth naming so the next pass does not reopen it.

meta.md is **470 words**, 6 paragraphs, longest 111, ASCII. Every requirement re-traced. No patch
changed, so the matrix and the measured 1/10 both stand.

## Correction: the dispatcher requirement is a much wider discriminator than reported (2026-08-20)

I reported that closing the dispatcher false positive "costs one agent instead of all of them". That
was measured on two agents, N4 and N8, and it understated the reach. A full ten-agent replay on the
269-test suite shows the requirement is violated by **four of ten**: N2, N4, N7 and N9 all declare
`QueryDispatcher::containment` required and now fail to compile against a dispatcher that omits it.

Only N4 moved the rate, because N2, N7 and N9 were already failing for other reasons, so **2/10 became
1/10**. But the framing mattered and was wrong: this is not a narrow tie-breaker that happens to catch
one implementation, it is a design choice that roughly half this batch got the other way. A future
batch of otherwise-correct agents that all declare the method required would fail wholesale.

Also worth noting: N9 was the closest non-passer at 2 failures and is now blocked by this requirement
rather than by the tetrahedron fit, so the nearest miss is further away than it was.

**So the current answer to "is it the same difficulty" is no.** It is one step harder than the 2/10
that was measured after the notch cut, and the step was deliberate, taken to close a false positive
that a judge had flagged. Reverting is two edits, restoring `RefusingDispatcher`'s explicit
`containment` method and dropping the meta sentence about old dispatchers compiling untouched, which
returns 2/10 and reopens that false-positive surface.

## Four false positives, one root cause: concave containers removed (2026-08-20)

Four separate FP reports, all the same defect. Every candidate decided a boundary container's verdict
by sampling support points along a fixed direction set, which is sound for a convex boundary and not
for a concave one: a shape whose sampled extremes all sit in the wide arms can still bulge, or run an
edge, through the notch. All four reported `Inside` where the prompt requires `Crossing`.

**This was the hole I opened, and I had flagged it.** The two notch-Crossing tests were removed to buy
back solvability, and the note then said in as many words that an implementation getting that case
wrong would now pass. Four did.

**Fixed by removing the requirement, not by re-adding the tests.** Re-adding them is what took the
fresh batch to 0/10, and making the task harder was explicitly off the table. Instead concave boundary
containers are gone from the contract: meta.md now says such a boundary is assumed closed **and
convex**, matching how the open-boundary case is already handled. Five tests per dimension went with
it, along with the `notched_ring` and `notched_prism` helpers.

The FP class disappears at the root rather than being guarded against. With no concave container in the
contract there is no notch to misclassify, so no sampling shortcut can pass while being wrong about one.

**It got easier, not harder.** All ten replayed: **N5 and N8 pass, 2 of 10**, up from 1 of 10. N5's
four failures were all concave and are gone; N1 is down from five failures to one.

## A harness bug found while measuring: a report with no test cases

N9 came back `exit=1` with zero failures, which should be impossible. Its XML declared
`tests="260" failures="260"` and contained **no `<testcase>` elements at all** - a report the platform
rejects outright as having no results, regardless of what the agent did.

The scratch file holding the recorded cases had come back empty while the shell counters kept counting.
The likely trigger is disk pressure: that file lives in `/tmp` on `C:`, which fell to 1.7 GB during
these builds and had already hit zero once this week. `verify_xml` was supposed to catch exactly this,
and it did detect the mismatch, but its recovery rebuilt the report **from the same scratch file that
had just failed**, so the rebuild was empty too.

It now writes a self-contained report instead, one explicit `harness_output` failure naming the counts
and carrying the log tail, and forces a non-zero exit. Verified by pointing the scratch file at
`/dev/null` and re-running: what was a 0-case report is now 1 case, 1 failure, exit 1.

Worth keeping in mind that this failure mode is invisible in a green run. It only showed up because a
`exit=1 failures=0` line looked wrong enough to chase.

## Consistency audit of the concave removal (2026-08-21)

Checked rather than asserted, because anything described but no longer tested is a fresh
false-positive surface, which is how the last four arose.

**The description side.** meta.md never named notches or concavity directly. The support came from
"an oriented polyline in 2D or oriented triangle mesh in 3D" with nothing restricting its shape, which
is why concave containers were in scope at all. That is now closed by "assumed closed and convex",
sitting in the same clause as the open-boundary assumption rather than as a separate rule.

**The test side.** Zero references to `notched` or `concave` remain, tests and helpers alike, and all
four crates compile with **zero warnings**, so nothing was orphaned.

**Every boundary container still in the suite is convex.** This was the part worth checking properly
rather than trusting the deletion:

| builder | shape | role |
|---|---|---|
| `square_ring` | a square | container, convex |
| `box_mesh` | a box | container, convex |
| `oriented_ring` | generic | only ever called by `square_ring` |
| `flat_ring`, `segment_pair`, `triangle_pair` | open strips | **contained** shapes, not containers |

The last row matters: those three build open, obviously non-convex polylines and meshes, but they are
only ever passed as the shape being contained, where the union rule applies and convexity is irrelevant.
Had any been used as a container the new assumption would already be violated.

**Both trace directions hold.** Twenty-two described claims were checked against the suite and each has
tests, including the ones easy to lose in a cut: the enum's `Copy + PartialEq + Debug` bound, which is
enforced at compile time by a generic helper rather than by asserting formatted output, and the
old-dispatcher and third-party-dispatcher halves of the dispatcher rule. In the other direction every
shape and fixture the tests use maps to a class meta.md names.

**Boundary-container verdicts survived the cut.** Removing the concave tests took some `Inside`,
`Outside` and `Crossing` cases with them, so all three were recounted against convex boundary
containers: 2D has six or more of each, 3D has nine `Inside`, six `Outside` and eight `Crossing`.

## Test Fairness FAIL: the f64 suites demanded precision nobody promised (2026-08-21)

Eight tests failed the check, all four f64 tests in each of the two f64 crates, and all for the same
reason. Their helpers accepted `1.0e-9` on scalars and `1.0e-6` on vectors. Neither number appears in
the prompt, and a repo search turns up no f64 integration test that sets a comparable bar, so the
threshold was mine and an implementation that computed the right value slightly differently would fail
for a reason it could not have anticipated.

**The tell was in my own suite.** The f32 helpers use `1.0e-3` and `1.0e-4`, and the reviewer accepted
those as repo-conventional and fair. The f64 copies were written tighter for no reason beyond f64 being
able to manage it, which is a statement about the type rather than about anything the task requires.

**Fixed by aligning, not by documenting.** Writing a tolerance into meta.md would be putting a test
detail in a behavioural description. Instead all four crates now share one pair of thresholds:

| crate | vectors | scalars |
|---|---|---|
| parry2d | 1.0e-3 | 1.0e-4 |
| parry2d-f64 | 1.0e-3 | 1.0e-4 |
| parry3d | 1.0e-3 | 1.0e-4 |
| parry3d-f64 | 1.0e-3 | 1.0e-4 |

The f64 tests now ask for no more precision than the f32 tests the reviewer already passed, so the bar
is discoverable from the suite itself. Discrimination is unaffected: the values these tests pin are
`1.5`, `1.7`, `0.5`, `sqrt(2) - 0.5` and `(-6.5, 0)`, and a wrong implementation misses them by far
more than `1.0e-4`.

The patch was checked after regeneration to confirm no `1.0e-9` or `1.0e-6` survives anywhere in it.

259 tests, matrix green in both orders, N5 and N8 both still pass, so the rate holds at 2/10.

## Coverage advisory: convex-container equality added, empty composites still impossible (2026-08-21)

**Convex container equality was a real hole.** meta.md says a shape exactly equal to its container is
inside, and that was pinned for cuboid containers and for oriented boundary containers, but never for
the convex polygon or polyhedron family. Grepping the patch for equality tests found exactly two names,
`cuboid_equal_to_container_is_inside` and `a_shape_equal_to_the_region_a_boundary_encloses_is_inside`,
so one of the three supported finite container families had no equality case at all.

The new tests use the **slanted** members of that family rather than the axis-aligned ones, which is
where the value is: a diamond in 2D and an octahedron in 3D, each contained in a copy of itself,
reporting `Inside` with a clearance of exactly `0.0`. An implementation approximating a convex container
by its bounding box passes an axis-aligned equality case and fails these. Each test also pins the
neighbour, a copy scaled to `2.05` reporting `Crossing`, so the equality point is bracketed rather than
asserted alone, and closes with the axis-aligned square and tetrahedron for completeness.

**Empty composites, asked a fourth time, remain unconstructible.** Recorded once more so the answer is
not re-derived: `Compound::new` asserts non-empty and the type has only that constructor plus
`decompose_trimesh`, which starts from a `TriMesh` that cannot itself be empty; `TriMesh::new` returns
`EmptyIndices` with or without vertices. `Polyline` is the only empty composite the crate permits, all
three kinds share one `UnionFold`, and its default state is what produces `Inside` for a fold that
receives no part.

261 tests, matrix green in both orders, N5 and N8 both still pass, rate holds at 2/10.

## Coverage advisory: f64 boundary breadth added, and a fragile assertion avoided (2026-08-21)

**f64 breadth was the actionable one.** The f64 suites tested containment, clearance and fitting but
never the closed-boundary rule or a posed boundary container, so those semantics were only ever
exercised through the f32 builds. Each f64 crate now has a test covering both: a ball tangent to an
oriented boundary from the inside reporting `Inside` and one tangent from the outside reporting
`Crossing`, then the same container moved to `(5, -2)` and turned a quarter turn, checked well inside,
straddling a wall, and far away.

**The interesting part was a case I chose not to assert.** My first draft tested tangency against the
*moved and turned* container. In 2D that reports `Inside`; in 3D the identical construction reports
`Crossing`. The geometry is symmetric, so the difference is the quarter-turn rotation leaving a tiny
residue that tips a shape sitting exactly on the wall to one side or the other. That is a
tolerance-width assertion, the same class as the `0.49999994` clearance caught earlier, and it would be
a genuine flake waiting to fire on another platform or compiler version. Tangency is now asserted only
at the identity pose, where the arithmetic is exact, and the posed container is checked with placements
half a radius clear of its walls where the verdict cannot wobble. Confirmed deterministic over three
consecutive runs of both f64 suites.

**The other two were asked before and remain impossible.** Empty `Compound` panics on construction and
empty `TriMesh` returns `EmptyIndices`, so `Polyline` stays the only empty union the crate permits;
nested composites are rejected outright by `Compound::new` with "Nested composite shapes are not
allowed", for compound, polyline and mesh children alike.

263 tests, matrix green in both orders, N5 and N8 both still pass, rate holds at 2/10.

## The convexity clause, resolved rather than contested (2026-08-21)

The comment on "assumed closed and convex" came back as blocking, so declining it was no longer an
option. Both the reviewer's point and the reason I had resisted it were valid, and there turned out to
be a wording that satisfies both.

**Why I could not simply delete it.** No test asserts a convexity requirement, which is what the
reviewer observed and is true. But the clause was never a behaviour to verify; it was what kept the
description from promising more than the suite checks. Zero tests use a concave boundary container, the
only builders left being `square_ring` and `box_mesh`. Without the restriction the description offers
oriented polylines and meshes with nothing said about their shape, so an implementation reasoning only
about convex boundaries, which is what support-point sampling amounts to, passes every test while
failing the promise. That is verbatim the defect in four separate false-positive reports.

**What resolved it.** The sentence already qualifies two other container families by shape, "a convex
polygon in 2D or convex polyhedron in 3D", and nobody has ever objected to those. Convexity moved into
the same position for the boundary family:

> or an oriented polyline in 2D or oriented triangle mesh in 3D **drawn around a convex region**. Those
> last two carry only a boundary, yet stand for the solid region it encloses.

It now reads as part of naming the input class, parallel to the polygon and polyhedron cases, instead
of as a standalone assumption bolted onto the end. The second sentence is now exactly the replacement
the reviewer proposed. And "closed" became unnecessary rather than being argued about: a boundary drawn
around a region is closed by construction, so the open-boundary question the first reviewer raised is
answered by the same phrase.

meta.md is **473 words**, 6 paragraphs, longest 111, ASCII. No patch changed.

**Four reviewers, one sentence.** They asked in turn to disambiguate open boundaries, to drop the
implementation instruction, to drop the caller promise, and to drop the assumption. The current form is
the first that answers all four, because it stopped being an assumption at all.

## Coverage advisory: rounded families completed, and a near-miss of my own (2026-08-21)

**Rounded coverage finished.** The crate exposes six rounded types and three were tested. `RoundCone`
and `RoundConvexPolyhedron` in 3D and `RoundConvexPolygon` in 2D now join them, each contained in a
cuboid with a hand-checked clearance of `0.75`. They extend the existing rounded tests rather than
adding new ones, so the count is unchanged at 263.

**A mistake worth recording, because the guard against it was missing.** My first edit used a Python
conditional that collapsed to the wrong branch and rewrote the tail of both test files instead of
inserting into one function. It silently destroyed three tests, the dispatcher-override test with its
`AnsweringDispatcher`, and both convex-container equality tests. Nothing failed: the suites still
compiled and reported all green, at 113 and 120 instead of 115 and 122.

It surfaced only because the printed counts had gone **down** when an insert should leave them
unchanged. A green run proves nothing about tests that no longer exist, which is the uncomfortable part:
had I not compared the numbers, a smaller suite would have shipped looking perfectly healthy, and the
lost dispatcher test was itself the fix for an earlier false positive.

Both files were restored from `test.patch` and the edit redone with an assertion that the test count is
unchanged. The patch generator now carries the same check, `263` added `#[test]` functions or it
refuses to write, so a future edit cannot quietly shrink the suite.

**The other two advisories were asked again and are still impossible.** Empty `Compound` panics on
construction, empty `TriMesh` returns `EmptyIndices`, and `Compound::new` rejects any composite child
outright with "Nested composite shapes are not allowed".

263 tests, matrix green in both orders, N5 and N8 both still pass, rate holds at 2/10.

## Orientation independence in fitting, and a false negative worth more than the test (2026-08-21)

**The advisory item.** Containment already required a contained mesh or polyline to be read the same
whether or not it carries the oriented flag, since a contained composite is a union of parts rather
than anything those parts enclose. The fitting queries had no such check. Both dimensions now run an
oriented and a plain copy of the same shape through `fits_inside`, `fitting_translation` and
`containment_clearance`, each pinned to exact values, `(-7, 0)` and `-7.0`, rather than merely compared
against each other. Comparing the two to each other would pass an implementation that returned the same
wrong answer twice.

**Then N8 failed, and it should not have.** The regenerated suite reported N8 at 116 failures, the exact
size of the 2D crate, every one carrying an empty diagnostic block. Running the same tests directly
gave 116 passed. Re-running through the harness gave 265 of 265. The agent was fine; the harness had
invented a total failure.

**Same root cause as the earlier empty report, two more shapes.** When the environment is under
pressure the scratch files lose content, and the harness had no way to tell that apart from a result:

| what was lost | what the report said | what it meant |
|---|---|---|
| the recorded cases | a file with no test cases | rejected outright as no results |
| the cargo log | every test failed, no diagnostics | a passing solution looks broken |
| part of the cargo log | "no test results produced" for one crate | one crate silently dropped |

The third one bit during this session's own matrix run: `CELL1` came back 369 cases instead of 435
because `parry3d-f64` logged `Compiling` and nothing more.

**The harness now separates "did not run" from "ran and failed."** If a crate's log carries neither a
`test result:` line nor a compiler error, the run did not finish, and that is reported as a single
explicit harness error with a non-zero exit instead of being dressed up as test failures. A genuine
compile failure still reports as failures with the compiler's own output attached, which is what
new-mode-on-base depends on; that case was re-checked explicitly and still yields 265 failures with
diagnostics.

This matters more than the coverage it interrupted. A false positive lets a wrong solution through; this
was the mirror, a correct solution reported as failing everything. On the platform that reads as an
unsolvable task, and the fix for an unsolvable task is to weaken it. Two of my earlier measurements ran
against exactly this kind of noise.

265 tests, matrix green in both orders, N5 and N8 both verified at 265 of 265, rate holds at 2/10.

## Coverage advisory: the dispatcher's relative pose was never actually exercised (2026-08-21)

**A real hole, and a subtle one.** meta.md says the dispatcher method takes the pose of the contained
shape *relative to the container*. Every dispatcher test compared it against the free function called
with an identity container pose, and with the container at the identity the relative pose and the
contained shape's own pose are the same value. The distinguishing argument was never distinguishing
anything: an implementation that ignored the container pose entirely, or inverted the conversion, would
have agreed on every one of those comparisons.

The new test places the container at `(5, -2)` turned a quarter turn, computes the relative pose
explicitly with `inv_mul`, and hands that to the dispatcher and to a chained pair. Three contained poses
are used and each is pinned to its own expected verdict, `Inside`, `Crossing` and `Outside`, rather
than to whatever the free function happened to return. Pinning the verdicts matters as much as the
non-identity pose: comparing the two sides to each other would pass an implementation that made the
same frame mistake on both.

**The other item was asked for the seventh time and is still impossible.** `Compound::new` asserts
non-empty, `TriMesh::new` returns `EmptyIndices`, and no other constructor reaches either. `Polyline`
remains the only empty union the crate can represent, and all three kinds fold through the same
`UnionFold`, so the rule is not polyline-specific in the implementation either.

267 tests, matrix green in both orders, N5 and N8 both verified at 267 of 267, rate holds at 2/10.

## Coverage advisory: degenerate shapes and f64 breadth (2026-08-21)

**Degenerate convex inputs.** Every contained shape in the suite had a real interior. parry accepts
lower-dimensional ones and they are still bounded convex shapes, so the prompt covers them. Each
dimension now checks a zero-radius ball, a segment whose endpoints coincide, and a cuboid with a zero
extent, all reported `Inside` when placed well within the container. Two more cases keep the test from
being satisfiable by anything that simply says `Inside`: the zero-radius ball moved out to `(9, 0)` must
be `Outside`, and the flat cuboid straddling a wall must be `Crossing`. A shape with no volume is the
obvious thing for a support-map path to mishandle, and until now nothing asked.

**f64 breadth.** The f64 suites had grown past smoke tests but still only exercised cuboids, balls and
boundary rings. Two branches were reachable only through the f32 builds: the convex polygon and
polyhedron plane extraction, and the unsupported-child rule for a union. Both now run at f64, with a
square hull container giving a shortest translation of exactly `(-7.5, 0)` and a clearance of `1.5`,
and a compound holding one ball and one half-space refused by containment, fitting and clearance alike.

271 tests, matrix green in both orders, N5 and N8 both verified at 271 of 271, rate holds at 2/10.

## Advisory declined: invalid boundary topology has no behaviour worth pinning (2026-08-21)

The suggestion is to test an oriented boundary that is open, self-intersecting or non-convex used as a
container. Advisory rather than blocking, and I am not adding it. I ran all three against the reference
first rather than arguing from principle:

| container | shape at the centre | shape 9 units away |
|---|---|---|
| open, three segments | `Inside` | `Outside` |
| self-intersecting bowtie | `Crossing` | **`Inside`** |
| concave notched ring | `Outside` in the notch | `Inside` in an arm |

**The bowtie line is the argument.** A ball nine units from a boundary spanning plus or minus two is
reported `Inside`. That is not a behaviour, it is the parity test flipping where the boundary crosses
itself. Writing it into the suite would demand that every implementation reproduce the same nonsense,
and would fail any solver whose winding rule differs, which is the definition of an
implementation-detail test. The open case is the same story: a boundary that encloses nothing cannot
meaningfully answer whether something is inside it.

**The concave line is a different trap.** Those two answers are correct, because the reference does
handle concave containers properly. Asserting them would put the requirement back, and that requirement
measured 0/10 on a fresh batch and is the one four separate false-positive reports were written about.

Both alternatives are worse than the gap: pin arbitrary values, or restore a requirement that makes the
task unsolvable. meta.md already excludes all three inputs by saying the boundary is drawn around a
convex region, so they sit outside the contract exactly like an open boundary does, and nothing is
promised about them that the tests fail to check.

The one thing that would make this testable is a requirement that such containers report `Unsupported`,
which means detecting invalid topology. That is new work for the solver and would make the task harder,
which is ruled out.

**Asked a second time, so I checked the one angle I had not.** If parry itself refused these meshes, or
dropped the oriented flag on them, then the pairing would fall through to `Unsupported` and there would
be a principled answer worth pinning. It does not:

| oriented mesh | parry's verdict |
|---|---|
| one triangle wound backwards | builds, `oriented = true` |
| non-manifold, an edge with three faces | builds, `oriented = true` |
| open, a face missing | builds, `oriented = true` |

Every one is accepted and answers containment normally, so there is no `Unsupported` path to test and
nothing separates a valid boundary from an invalid one at the API level. That closes the last option:
the only available assertions are the arbitrary values above.

Three ways to satisfy the suggestion, and each costs more than the gap: pin values the bowtie probe
shows to be nonsense, restore concave support and return to 0/10, or add topology validation as a new
solver requirement. The description already places all of it outside the contract.

**The rule that settles it: anything the description mentions must be tested, or come out.** Applied
here, the phrase passes, because it describes an input class rather than a behaviour:

- "an oriented polyline or mesh **drawn around a convex region**" names a kind of container, and that
  kind is tested **21 times in 2D, 22 in 3D**, plus both f64 crates. `square_ring` is a square,
  `box_mesh` is a box, and the f64 containers come from `to_polyline` and `to_trimesh`. Every one is a
  boundary drawn around a convex region.
- The words add no obligation a solver could skip. A precondition narrows which inputs must be handled;
  it cannot be left unimplemented, so it cannot let a wrong implementation through. That is the
  difference between a promise and a restriction.

**Removing it is the option that creates a false positive.** Without those words the description offers
oriented polylines and meshes with nothing said about their shape, while the tests use only convex ones.
An implementation reasoning only about convex boundaries then passes everything while failing what the
description promises. That is not a hypothetical: it is the exact defect in four separate reports, and
those words are the fix.

The only removal that would be clean is dropping oriented boundary containers from the description
altogether, so nothing about them is promised. That deletes a capability 43 tests currently cover and
is a far larger cut than the phrase.

No change. 271 tests, rate 2/10.

## Coverage advisory: the f64 unsupported-child gap was mine (2026-08-21)

**`fitting_translation` was missing from the f64 mixed-union tests, and the reviewer is right.** Those
tests assert that a compound holding one ball and one half-space is refused by `containment`,
`fits_inside` and `containment_clearance`, and skip the fourth query. I wrote them last round, one round
after making exactly this fix for the voxel and rounded-container tests, and did not apply the same rule
to the new ones. Both crates now assert all four.

The uniformity rule is worth stating plainly since it has now come up twice: every test that pins an
unsupported pairing should put the same set of questions to it. A query missing from one such test is a
hole an implementation can sit in.

**Empty composites, asked an eighth time.** Unchanged and still unconstructible: `Compound::new` asserts
non-empty, `TriMesh::new` returns `EmptyIndices`, and `Polyline` is the only empty union the crate can
represent.

## A matrix run that failed, and should have

The first matrix after this change came back with three cells reporting `report incomplete`, having
written 140 of 271, 5 of 8 and 108 of 271 recorded cases. One log carried
`linking with link.exe failed: exit code 1108`, the same linker failure that showed up when this machine
ran short of space earlier in the session.

Nothing was wrong with the deliverables. What is worth recording is that the run **said so**: the
`verify_xml` check written after the first empty-report incident caught all three and refused to emit a
report it could not stand behind. Before that fix the same conditions produced a green-looking file with
fewer cases in it than the harness had counted. A clean re-run gave the full matrix.

271 tests, matrix green in both orders, N5 and N8 verified at 271 of 271, rate holds at 2/10.

## Test Fairness FAIL: a zero-extent cuboid is outside the crate's own contract (2026-08-21)

One finding, and it is correct. The degenerate-shape test I added last round asserted verdicts for a
`Cuboid` with a zero half-extent. `Cuboid` documents the opposite, twice: "All components should be
positive" on the field at `cuboid.rs:68-77` and again on `Cuboid::new`. A solver could reasonably reject
that input or call the pairing unsupported, so pinning verdicts for it demanded a behaviour the crate
never promised.

**The reviewer split the test correctly, and checking why confirms it sharply.** They kept the ball and
segment co-assertions and flagged only the cuboid. Reading the three contracts shows exactly that line:

| shape | what the crate documents |
|---|---|
| `Ball` | "A radius of 0.0 is valid but represents a degenerate ball (a single point)" |
| `Segment` | nothing restricting its endpoints |
| `Cuboid` | "All components should be positive" |

`Ball` does not merely permit the degenerate case, it names it. So that assertion is grounded in the
repo rather than invented, and the same is true of a segment whose endpoints coincide. Only the cuboid
sat outside its own documented domain.

**Fixed by deleting the two cuboid assertions in each dimension,** not by adding a sentence to meta.md
extending `Cuboid`'s input domain past what the crate itself states. The test keeps a zero-radius ball
and a point-segment reported `Inside`, and the ball moved out to `(9, 0)` reported `Outside` so it
cannot be satisfied by anything that simply answers `Inside`. Test count is unchanged at 271; only
assertions went.

Worth carrying forward: "the prompt says bounded convex shapes" was not enough to justify the input.
The shape's own documentation is the narrower contract, and it wins.

271 tests, matrix green in both orders, N5 and N8 verified at 271 of 271, rate holds at 2/10.

## Coverage advisory: the round trip only ever used a ball (2026-08-21)

**A fair gap.** One test took a shortest translation, applied it, and checked the shape then sat
`Inside` with a clearance of `0.0`, which is the real end-to-end proof that the translation is both
sufficient and minimal. It used a `Ball`, which is rotation-invariant and has the simplest support
function there is. Both dimensions now do the same with a turned cuboid, so the round trip runs through
the support-map path with an orientation that actually matters.

**The compound half of the suggestion is not safe to assert, and the probe is why.** Running the same
round trip on a compound gave `Crossing` with a clearance of `-4.8e-7`. That is not a wrong answer: the
shortest translation lands the shape exactly on the wall, and at f32 the arithmetic falls a fraction of
a micron on the outside. Asserting `Inside` there would be a coin flip, and asserting `Crossing` would
pin a rounding artifact. The turned cuboid lands on `0.0` exactly and repeated identically over three
runs in both dimensions, so that is the one that went in.

This is the third time a suggested case has turned out to sit on a tolerance boundary, after the
rotated-container clearance at `0.49999994` and the moved-and-turned f64 tangency. The pattern is
consistent: anything that lands a shape exactly against a wall through a computed transform is a
candidate flake, and it is worth probing the value before writing the assertion rather than after.

**Nested unions, asked a fourth time.** Still rejected by `Compound::new` with "Nested composite shapes
are not allowed", for compound, polyline and mesh children alike.

273 tests, matrix green in both orders, N5 and N8 verified at 273 of 273, rate holds at 2/10.

## AI quality check: the `Voxels` warning is a false alarm (2026-08-21)

The check passed on all four substantive points and raised one warning: that `parry2d::shape::Voxels`
might not exist and could break compilation, and that it looks unused in 2D. The reviewer flagged its own
uncertainty, "given limited repository context", and with the repo in hand both halves are wrong.

**`Voxels` is exported to both dimensions.** It sits at `src/shape/mod.rs:25` inside a
`#[cfg(feature = "alloc")]` block, next to `Compound`, `Polyline` and `SharedShape`. There is no
dimension gate on it. For contrast the file gates things that really are 2D-only a few lines further
down, where `PolylineFlags` is marked as such, so the distinction is visible in the same file.

**It is used, not merely imported.** `crates/parry2d/tests/containment_0261bd.rs:1651` constructs one
inside `a_voxel_shape_is_outside_every_supported_category`, which asserts that a voxel shape is refused
as container, as contained shape, and by all three fitting queries.

**The compiler settles both claims.** Building the 2D test crate reports **zero warnings and zero
errors**. An import that did not resolve would be an error, and one that resolved but went unused would
be a warning, so the clean build rules out each possibility on its own. The test itself runs and passes.

No change. Recorded here so the same warning is not re-investigated next pass.

## S1: a real bug in the reference, and the passing agents were right (2026-08-21)

The most valuable finding of the whole review, and it was against my own solution rather than the tests.

**The defect.** `containment_solid_shape` decided whether a shape stayed inside an oriented boundary by
asking whether the two overlapped with negative contact distance. That is not the same question. A
segment lying flat along the boundary, or a triangle coplanar with a face, touches at zero depth however
far past the edge it runs. Reproduced exactly as reported: an oriented square ring around `[-2, 2]` with
a contained `Segment::new((-3, 2), (1.9, 2))` returned `Inside`, when everything left of `x = -2` is
outside the region and the answer must be `Crossing`. The 3D coplanar triangle behaved the same way.

**Both passing agents already got this right.** N5 and N8 both return `Crossing`. On this axis their
implementations were better than the reference, which is worth recording plainly: 275 tests had grown
around a solution that was wrong here, and no agent run would ever have revealed it, because the
verdicts they were graded against came from the same faulty branch.

**The fix follows from a decision made earlier.** Boundary containers are now contracted to enclose a
**convex** region, so each face of the boundary lies on a supporting plane of that region and a point is
inside exactly when it sits behind all of them. `containment_solid_shape` now enumerates those planes,
orienting each normal away from the vertex centroid, and applies the same support-extent test the planar
containers already use. The `interior_witness` heuristic and the contact-depth test are gone.

The `Outside` branch collapsed as well, and the reasoning is worth keeping: a connected shape cannot
leave the region without meeting its surface, so once the shape is known not to be inside, touching the
boundary means `Crossing` and not touching it means `Outside`. No third test is needed.

Both reported cases are now tests, each paired with the same shape pulled back inside the edge so the
assertion cannot be satisfied by an implementation that simply answers `Crossing`. Effective LOC rose
from 404 to **426** as a side effect.

## T8: the harness failure discarded the diagnostic it had

`harness_failure` wrote its generic summary and dropped `$LOG`, so a cargo or loader failure whose
message does not begin with `error:` was reported as "the run did not finish" and nothing else. That is
the same mistake `verify_xml` had already been fixed for, repeated in the newer function. It now appends
the captured tail.

Checked with the reviewer's own load-bearing test: stubbing the cargo invocation to print
`dynamic loader failed` and fail now yields one failure case whose CDATA carries that exact line under
the summary, with a non-zero exit.

275 tests, matrix green in both orders, N5 and N8 verified at 275 of 275, rate holds at 2/10.

## Coverage advisory: the wrapper, and the half of the suggestion that exists (2026-08-21)

The suggestion came with its own condition, "if the intended architecture routes the wrapper through
dispatch", and the answer is that it does not. `contains_shape(pos1, g1, pos2, g2)` takes no dispatcher,
and no public entry point in the containment module takes one, so a custom answering dispatcher cannot
be routed into the wrapper at all. The description defines `contains_shape` in terms of the verdict
rather than in terms of dispatch, and testing that the free function happens to delegate would be
pinning an implementation detail.

**The constructible half was worth adding.** Whether the wrapper and the dispatcher agree was covered
only transitively, one test tying `contains_shape` to the free function and another tying the dispatcher
to it. Both dimensions now close that triangle directly: with the container placed and turned, three
poses spanning `Inside`, `Crossing` and `Outside` are put through the dispatcher, and `contains_shape`
is required to match `verdict == Inside` for each. It exercises the wrapper's own frame handling at the
same time, since the container is not at the identity.

**Empty composites, asked a ninth time.** `Compound::new` asserts non-empty, `TriMesh::new` returns
`EmptyIndices`, `Polyline` is the only empty union the crate can build, and all three kinds fold through
one `UnionFold` so the rule is not polyline-specific in the implementation either.

277 tests, matrix green in both orders, N5 and N8 verified at 277 of 277, rate holds at 2/10.

## Description Quality: a miscount and a repeated restriction (2026-08-21)

PASS, one comment, and it caught something I had left behind rather than a matter of taste. The
sentence read "Two further queries accept only the half-space, cuboid and convex polygon or polyhedron
containers", then the next paragraph said `containment_clearance` "accepts those same containers". So
the same restriction was stated twice and the count was wrong: three queries carry it, not two.

**Where the miscount came from.** That sentence said "Three" when `fitting_bounds` still existed. When
`fitting_bounds` was removed to restore solvability I decremented the number to two, which was right for
that paragraph on its own and wrong for the rule, because `containment_clearance` had always sat in the
next paragraph under the same restriction. An edit made for one reason quietly broke a count that
belonged to something else.

Now the opener covers all three and says `Unsupported` applies "for all of them", and the clearance
paragraph simply reports what the query does. The restriction appears exactly once in the file, checked
by grep rather than by eye.

I kept the two paragraphs rather than folding them into one sentence as suggested. Merging them would
push a single paragraph past 140 words, and a body paragraph over 150 is its own flagged problem. Split
as they are, they run 75 and 71 words.

meta.md is **470 words**, 6 paragraphs, longest 111, ASCII. Every requirement re-traced. No patch
changed, so 277 tests and the measured 2/10 both stand.

## Advisory declined, with a risk worth naming (2026-08-21)

**Rejecting a non-convex oriented boundary as `Unsupported` is not reachable.** Nothing in the current
picture returns `Unsupported` for one:

| implementation | concave ring, ball in an arm | ball in the notch |
|---|---|---|
| reference | `Crossing` | `Inside` |
| N5 | `Inside` | `Outside` |
| N8 | `Inside` | `Outside` |

The assertion would fail all three at once, so it would take the rate to 0/10, and satisfying it means
adding convexity detection as a new solver obligation, which is ruled out. The description places these
inputs outside the contract rather than promising a verdict for them, so nothing is promised that the
tests fail to check.

**The part worth flagging.** N5 and N8 answer concave containers correctly. The reference does not: the
rewrite that fixed S1 treats the region as the intersection of the half-spaces behind every face, which
is the enclosed region only when the boundary is convex. On a notched ring it reports a shape in an arm
as `Crossing` and one sitting in the notch as `Inside`, both wrong if concave were in scope.

That is legitimate under the contract, since concave boundaries are excluded, but it means the reference
is no longer the most capable implementation on that axis, and a panel that probes a concave container
without checking the contract would find the reference looking worse than the candidates. Making it
correct there is not free: handling concave regions properly is what the pre-S1 witness-and-contact
approach did, and that approach is exactly what mishandled a segment lying along the boundary. Doing
both correctly is more work than the task asks for.

Recorded rather than acted on. If a future report attacks the reference on concave inputs, the answer is
the contract line in meta.md, and the fallback is to implement both paths properly and accept the extra
solver difficulty.

**Nested composites and empty `Compound`, asked a fifth and tenth time.** Both still rejected by the
crate itself: `Compound::new` panics on a composite child and asserts non-empty, and `TriMesh::new`
returns `EmptyIndices`.

**Empty `Compound`, asked an eleventh time, so this pass enumerated every construction path rather
than repeating the assertion.** One of them I had not considered before:

| path to a `Compound` | why an empty one cannot arrive |
|---|---|
| `Compound::new` | asserts non-empty, panics |
| `Compound::decompose_trimesh` | takes a `TriMesh`, which cannot itself be empty |
| `SharedShape::compound` | delegates to `Compound::new`, same assert |
| `SharedShape::convex_decomposition` | built from a non-empty mesh |
| `Deserialize` | **would bypass the constructor**, but sits behind the `serde` feature, and the test crates default to `["required-features", "std", "spade"]` |

The deserialization route is the only one that could skip the assertion, and it is not compiled into the
suite. `TriMesh::new` returns `EmptyIndices` either way. So the answer is not "I could not find a way",
it is that every path is accounted for and each is closed.

Nested composites are refused at the same door: `Compound::new` panics with "Nested composite shapes are
not allowed" for compound, polyline and mesh children alike.

No change. 277 tests, rate 2/10.

## Easing round: 2/10 to 3/10, and one of my own tests was unfair (2026-08-21)

Asked to make the task easier, strip anything untested from the description, and leave no room for false
positives. Measured first, then cut.

**The description had nothing to strip.** All nineteen sentences were mapped to tests, and so were the
sub-clauses that are easy to lose inside a longer sentence, the shortest translation, the frame it is
expressed in, reporting nothing when nothing fits, the pose being relative to the container, orientation
staying fixed, and the deepest overshoot. Every one is covered, so there was no untested promise to
remove.

**What was actually blocking agents.** A full replay put the suite at 2/10 with a sharp split:

| agents | failures | cause |
|---|---|---|
| N2, N4, N7, N9 | 249 | build failure, `error[E0046]: missing containment` |
| N1 | **1** | one assertion |
| N3, N6, N10 | 12 to 51 | broadly wrong |

**Removing the dispatcher requirement overshoots.** Dropping the sentence about old dispatchers still
compiling, and letting `RefusingDispatcher` implement the method again, unblocks all four. Measured, not
estimated: **5/10**, and with the second fix below **6/10**, which rejects as too easy. It was reverted.
Both numbers are recorded because the pair brackets the requirement's worth: it is 3 passes on its own.

**N1's single failure was an unfair test of mine.** The moved-and-turned fitting test compares the
translation with a `1e-3` tolerance, then applies that very translation and demands an exact `Inside`.
N1 returns `-5.4999986` instead of `-5.5`, which the tolerance accepts, and the shape then sits
`1.19e-6` outside the wall, so the verdict assertion fails. The test granted a millimetre of slack in
the input and none in its consequence. That is the same knife-edge pattern I twice refused to introduce
when it was suggested, sitting in the suite already because I wrote it before drawing that rule.

Fixed by dropping the exact-verdict assertion in both dimensions and keeping the clearance check, which
is measured against the `1e-4` scalar tolerance and expresses the same thing: the shape ends up seated
against the wall. The shift assertion is untouched, so a genuinely wrong translation still fails.

**Result: 3 of 10, 30%.** Easier than the 2/10 this round started at, inside the band, and the change
that produced it also removed an unfairness rather than trading coverage away.

**No false-positive surface was opened.** The dispatcher requirement stays stated and stays tested. The
fitting requirement stays stated and stays tested, by the shift value and the clearance. Nothing was
deleted from the description, so nothing is promised that the tests do not check.

277 tests, matrix green in both orders, N1, N5 and N8 verified passing.

## Coverage advisory: every boundary container was a box (2026-08-21)

A real gap, and one with teeth. Every oriented boundary container in the suite was a square ring or a
box mesh, both axis-aligned, so an implementation that quietly treated a boundary as its bounding box
would have passed all fifty-odd boundary tests.

Both dimensions now use a slanted one: an oriented triangle in 2D, an oriented tetrahedron in 3D. Each
is checked at three positions, and the middle one is the point of the test:

| position | verdict |
|---|---|
| deep inside | `Inside` |
| straddling a slanted face | `Crossing` |
| **past the slanted face but still inside the bounding box** | **`Outside`** |

That third row is what a box-shaped shortcut gets wrong. It reports `Inside` or `Crossing` there,
because the point sits within `[-2, 2]` on every axis while lying outside the actual region. Nothing in
the suite could distinguish the two before.

Both containers were checked for the property they depend on before use: the tetrahedron's winding
gives `pseudo_normals_if_oriented` a value, so it really is an oriented boundary rather than a mesh that
merely carries the flag.

279 tests, matrix green in both orders, N1, N5 and N8 verified at 279 of 279, rate holds at 3/10.

## Platform-content leak in test.sh, and the rule that already existed (2026-08-22)

**The Blocker.** A base-mode comment read "The suite added by `test.patch` is skipped here so that this
mode passes both on the base repository and with the solution applied." That is authoring context in a
file solvers read. Rewritten to state what the mode covers and nothing else: "The containment suite is
not part of this mode, which covers the crates' own tests." A second line, "the difference between a
broken environment and a wrong solution", became "and a real failure".

**The uncomfortable part is that the rule was already written down.** `olympus-author` rule A forbids
assessment-facing language, and I had followed it: the artifacts contain no "platform", "grader",
"evaluator" or "hidden test". What leaked was a different class of word, the NAMES OF THE AUTHORING
ARTIFACTS themselves. `test.patch` and "the base repository" exist only inside this workflow, so naming
them leaks exactly as hard, and rule A's grep did not look for them.

**A sweep that has to be remembered is the wrong tool.** The patch generator now refuses to write if any
added line contains an authoring or grading term, so the leak cannot reach an artifact even when the
sweep is skipped. It is checked at generation, not at review.

A scan of the other deliverables found the word "solution" three times in `solution.patch`, all of it
`let mut solution = [0.0; DIM]` in the linear solver. That is ordinary mathematical vocabulary for the
result of solving a system, not workflow context, and renaming it would be over-correction.

279 tests, matrix green in both orders, N1, N5 and N8 verified at 279 of 279, rate holds at 3/10.

## Generic lessons folded into the olympus-author skill

Everything from this submission that is not parry-specific now lives in the skill's universal rules, so
the next problem starts with it. Three existing rules were sharpened and five added:

| rule | what it now carries |
|---|---|
| A, leak language | authoring-artifact names, and a generator that refuses rather than a sweep to remember |
| B, harness contract | separating "did not run" from "ran and failed", after three shapes of it on one machine |
| E, patch hygiene | assert the test COUNT, after an edit silently deleted three tests and still ran green |
| **K** | never assert an exact discrete outcome downstream of a tolerated float |
| **L** | the type's own docs are the narrower contract, `Cuboid` positive vs `Ball` zero-radius-valid |
| **M** | the reference is not automatically right, reproduce a false-positive report against it first |
| **N** | measure before removing a requirement, one was worth three passes and overshot the ceiling |
| **O** | every test pinning an unsupported pairing asks the same query family |

## Coverage advisory: chaining was only ever tested on a pair the default could answer (2026-08-22)

A real distinction, and I had missed it. The existing chain test puts a cuboid container and a ball
through `Refusing.chain(Answering)`, and a cuboid is a supported container, so the default dispatcher
could have answered that pair itself. Nothing showed that fallback works for a pairing the built-in
categories do not cover.

Both dimensions now use a `Ball` as the container, which is not a supported container at all. The first
assertion is what gives the rest meaning: the default dispatcher alone must return an error for that
pair. Then `Default.chain(Answering)` and `Refusing.chain(Answering)` must both produce the custom
verdict. Since the default cannot answer, the result can only have come from the second dispatcher, so
fallback is shown to be independent of the built-in supported set rather than merely consistent with it.

**Empty composites, asked a twelfth time.** The path enumeration from two rounds ago still stands, all
five ways to reach a `Compound` are closed, including the deserialization route that would bypass the
constructor but is not compiled into the suite.

281 tests, matrix green in both orders, N1, N5 and N8 verified at 281 of 281, rate holds at 3/10.

## Two High findings in the reference, from one line of reasoning (2026-08-22)

**The bug.** The boundary path took its interior reference point as the mean of the shape's whole vertex
buffer. A polyline or mesh is defined by its INDEX buffer, and the two differ: a buffer can carry a
corner no segment or triangle uses. Append one far-away unused corner to a valid square ring and the
mean moves outside the region, which reverses a face's outward normal, and a ball sitting at the centre
comes back wrong. Reproduced both, exactly as reported: 2D returned `Crossing`, 3D returned `Outside`,
both should be `Inside`.

Fixed by averaging the corners the faces actually refer to. The helper now takes a running sum and a
count gathered while walking the segments or triangles, so an unreferenced point cannot reach it, and it
returns `None` for a boundary with no faces rather than a meaningless zero.

**Why nothing caught it.** Every boundary in the suite is built by a helper that emits a compact buffer
in which every vertex is referenced. The vertex buffer and the index buffer never disagreed, so the
distinction between them was invisible. Both dimensions now append an unused corner to an otherwise
valid boundary and assert the verdict does not change, with a far-away ball as the control.

**The T3/T4 gap was real but the reference already handled it.** A solid larger than the container,
centred on it, shares every point of the container, so it is `Crossing` even though neither boundary
touches the other. An implementation that reports `Crossing` only when boundaries meet gets this
backwards while passing every protrusion and tangency test. The new test pairs it with the opposite
case, as suggested: a ball and a cuboid wrapped around the container are `Crossing`, while a boundary
ring drawn around it is `Outside`, because a contained polyline is the union of its parts and every part
lies outside. The contrast is what pins solid-region overlap against union-of-parts semantics.

**A side effect worth noting.** Effective LOC rose from 426 to **436**, which clears the Stop hook's own
430 target for the first time. The warning that has been standing on every check this session is gone,
and it went away by fixing a real defect rather than by padding.

285 tests, matrix green in both orders, N1, N5 and N8 verified at 285 of 285, rate holds at 3/10.

Two more universal rules went into the skill: **P**, a shape's geometry is its index buffer and any
derived point must come from the faces, and **Q**, "shares no point" includes the contained shape
swallowing the container.

## Invalid boundary topology, asked a third time: re-probed, still declined (2026-08-22)

The implementation changed since this was last answered, so the old reply was not reused. Re-run against
the current reference:

| oriented but malformed container | shape at the centre | shape 9 units away |
|---|---|---|
| open, two segments | `Inside` | `Outside` |
| self-intersecting bowtie | `Crossing` | **`Crossing`** |
| concave notched ring | `Crossing` in an arm | `Inside` in the notch |

**Nothing returns `Unsupported`,** so a test asserting it would fail the reference itself, and making it
pass means adding closedness and convexity detection, which is new solver work and was ruled out.

**The re-probe produced a better argument than the last one.** The bowtie's far-away shape used to report
`Inside`; it now reports `Crossing`. Same contract, same test suite, different answer, because the
boundary path was rewritten in between and nothing pinned that input. That is what an
implementation-detail assertion looks like from the inside: had the value been written into a test, the
S1 fix would have "broken" it and I would have been debugging a case the description never promised.

The concave row is worth repeating too: those verdicts are wrong, and the reference is entitled to be
wrong there precisely because concave boundaries sit outside the contract. Pinning any of these three
rows would either freeze nonsense or reintroduce a requirement that measured 0/10.

meta.md places all of it outside the contract by saying the boundary is drawn around a convex region, so
nothing is promised that the tests fail to check, which is the condition that matters for false
positives.

No change. 285 tests, rate 3/10.

## Test mismatch: a boundary fixture that was not closed (2026-08-22)

An agent passed 435 baseline and 283 of 285, failing two f64 tests, and its report was correct.

**The mismatch.** Those two tests built the container with
`Polyline::new(Cuboid::new(...).to_polyline(), None)`. `Polyline::new` with no indices is documented to
connect CONSECUTIVE vertices, so the loop is left open: four corners, three edges, no closing edge back
to the start. meta.md says a boundary container stands for the solid region it encloses, so a solver
that required a closed loop and returned `Unsupported` was reading both the prose and the visible
constructor correctly. My fixture was the thing that disagreed.

**Why only two tests.** Every other ring in the suite comes from a helper that closes the loop with
`(i + 1) % n`. The f64 files did not have that helper, so those two call sites reached for the short
constructor instead. The majority of fixtures were right, which is exactly why nothing looked wrong.

**Fixed on the test side, not the description.** The description already implies closure by saying the
boundary encloses a region; adding a sentence about implicit closure would have documented a fixture
mistake instead of correcting it. The f64 files now have the same closing helper the f32 files use, and
no polyline used as a container anywhere in the suite is built with `None` indices.

**Proved, not assumed.** I injected the stricter reading into the reference, rejecting any polyline
whose referenced vertices do not all have degree two, and re-ran. Both suites pass, 14 of 14 and 125 of
125, where that same implementation previously failed two. The fixture no longer discriminates against a
solver that demands a closed boundary.

285 tests, matrix green in both orders, N1, N5 and N8 verified at 285 of 285, rate holds at 3/10.

Rule **R** went into the skill: build every fixture the way the description describes it, because a
convenience constructor can quietly mean something narrower.

## Four adjudications, four genuine passes (2026-08-22)

Worth stating plainly because the "judge dissent" label reads like a problem: **all four verdicts are
Genuine pass.** No false positive was found in any of them. In each case one judge flagged something and
the adjudicator ruled the flag an over-flag. There were no test mismatches in this batch; the one real
mismatch was the open polyline in the previous round, and it is fixed.

**The one theme worth acting on is that the description names no numerical tolerance.** Three of the four
adjudications say so independently. Candidates used a scaled epsilon, roughly `EPSILON * 100 * (1 + |v|)`,
where the reference compares exactly, so the two differ only inside a gray zone narrower than anything
the suite measures. The probes that discriminated were built to sit inside that gray zone: an overshoot of
8 ULP, a gap of `1e-14`, a face `1e-5` past a wall.

**I am deliberately not adding a tolerance sentence, and the reason is the rule this submission has been
drilled on all week.** There are only two consistent options:

- Say nothing, which is the current state. Near-boundary behaviour is then outside the contract, a
  scaled-epsilon implementation conforms, and a probe engineered inside that epsilon is an over-flag,
  which is exactly how all four adjudications resolved.
- Say it AND test it, with discrete verdicts asserted at margins near the stated bound.

Adding the sentence WITHOUT the tests would create a described-but-untested promise, which is a
false-positive surface. Adding the tests would demand exact predicates from every solver, and a relative
epsilon is standard practice for robust geometric code, so it would fail conforming implementations,
raise difficulty, and put the measured 3/10 at risk. Neither serves the task.

Grounded before deciding: meta.md's only use of "exact" is "exactly equal to it", a geometric statement
rather than a numeric one; the suite asserts scalars at `1e-4` and vectors at `1e-3`; the reference uses
a plain `>` comparison. So the underspecification is real, deliberate, and currently harmless.

**The second recurring note, degenerate boundary elements,** is the same shape of question. A zero-area
triangle makes some candidates return `Unsupported` while the reference skips it, because a face with no
usable normal is skipped by `try_normalize`. The prompt describes boundaries "drawn around a convex
region" and never contemplates malformed ones, so both readings conform and the adjudicators treated the
probe as unfair. Specifying it would carry the same cost as specifying tolerance.

No change to the artifacts. 285 tests, rate 3/10.

Rule **S** went into the skill: decide the tolerance policy at design time, or accept that near-boundary
behaviour is out of contract, and never drift into the middle by accident.

## Two reference defects fixed, one test declined on my own rule (2026-08-22)

**The custom-shape leak was real, and the agents were right again.** meta.md was narrowed rounds ago to
"any of the crate's own bounded convex shapes", but the implementation was never narrowed with it: it
still accepted anything exposing a support map, so a user-defined convex shape got a verdict where the
description promises `Unsupported`. The existing `MysteryShape` never reached that path because it
leaves `as_support_map` at its default `None`.

Checked which way to align before touching anything, and the answer was not the one I expected:

| implementation | custom shape with a support map |
|---|---|
| reference | `Inside` |
| N1, N5, N8 | `Err(Unsupported)` |

All three passing agents already honoured the description. Widening the prose to match my code would
have made their correct behaviour wrong, so the fix went into the solution: reject `ShapeType::Custom`
before the support-map fallback, in containment and in the shared fitting path.

**The fitting-feasibility bug was also real.** `satisfies_all` added `FIT_TOLERANCE` to every bound,
including when testing the zero translation, so a ball of radius `1.000005` in a half-extent-1 cuboid
had two opposing bounds of about `-5e-6` and both looked satisfied. `fits_inside` returned true and
`fitting_translation` returned zero for a shape that cannot fit, while `containment_clearance` on the
same input correctly reported `-5e-6`. The two halves of the feature disagreed.

Fixed by testing the zero translation with no allowance at all. The tolerance still steadies a
translation the solver computed from its own rounding; it no longer decides feasibility. A ball of
radius exactly `1.0` still fits and still returns a zero translation, checked as a control.

**The test for that one I did not add, on the rule written two rounds ago.** The only way to observe the
bug is at a `5e-6` overshoot, below the suite's own `1e-4` assertion floor, and asserting it demands
sub-tolerance discrimination the description never specifies. Measured rather than assumed: with that
test in, **N5 and N8 both fail**, so it would have taken the rate to 1/10 and made the task harder,
which was ruled out. Rule S says specify the tolerance policy and test it, or leave near-boundary
behaviour out of contract. This is the second case; the reference is simply more correct than it needs
to be.

**One half of the custom-shape test also came out.** Asserting an unsupported part nested in a compound
cost N1, and the rule it checks, "if any part of such a union falls outside these categories the whole
query reports `Unsupported`", is already pinned by the half-space-in-a-compound test. Dropping the
duplicate costs no coverage. The direct custom shape is asserted across all five queries, and all three
agents pass it.

**T4, a supported composite nested in a compound, is unconstructible.** `Compound::new` panics on any
composite child, verified again here.

287 tests, matrix green in both orders, N1, N5 and N8 verified at 287 of 287, rate holds at 3/10.
Effective LOC 436 to **444**.

## Three adjudicated false positives: two closed, one out of reach (2026-08-22)

Each was reproduced against the reference and all three passing agents before deciding, because what to
do depended entirely on who fails.

**A, magnitude-scaled slack at large coordinates: CLOSED.** A candidate's tolerance grows with
coordinate size, so at `1e6` it reaches about `1.19` and a point half a unit outside a wall reads as
`Inside`. This is not the sub-tolerance gray zone I declined twice: `0.5` at that magnitude is eight
representable steps, macroscopic, and the prompt says `Outside` when the two share no point without
qualification. No test went beyond coordinates of about 40, which is why the slack never showed.

Both dimensions now place a point half a unit past the wall of a container reaching to `1_000_000`, and
require `Outside`, with a point half a unit inside required to be `Inside` so the test cannot be
satisfied by answering `Outside` everywhere.

**B, the shortest translation in 3D needing exactly two axes: CLOSED, and it cost nothing.** A candidate
enumerated active-plane sets of size one and three but not two, returning a polytope corner with a
spurious third-axis shift instead of the edge optimum. Reference and all three agents already return the
shortest vector, so this was pure missing coverage. Two cases per direction now pin it.

**C, an empty oriented boundary accepted as vacuously inside: CANNOT BE CLOSED.** The reference already
returns `Unsupported`, courtesy of the no-faces guard added with the indexed-face fix. But all three
passing agents return a verdict instead, so asserting it takes the rate to **0 of 10**. Recorded rather
than added. It is also the weakest of the three on contract grounds: an empty polyline is not "drawn
around a convex region" at all, so it sits with the open and concave cases outside the contract.

**Cost, measured not estimated.** N5 carries the magnitude-scaled tolerance and now fails, so the rate
moves from 3/10 to **2/10**. That is a deliberate trade: the finding is a genuine false positive against
a core stated requirement, and 20% remains inside the band. N1 and N8 are unaffected.

290 tests, matrix green in both orders, N1 and N8 verified at 290 of 290.

## Auto Review findings, all three solved (2026-08-22)

**S1, the reference said an oversized shape fits.** `satisfies_all` widened every constraint by a
fixed `FIT_TOLERANCE` of `1.0e-5` before accepting a solver candidate. A ball of radius `1.000005`
in a cuboid of half-extent `1` cannot fit at any pose, yet off centre the query returned
`fits_inside = true` and a translation that still left the ball past the wall. The earlier exact
comparison had been applied only to the zero candidate, so the centred case looked right and hid it.

The fix separates the two jobs the number was doing. A candidate is solved from the planes it was
built on, so it may sit a few units in the last place off them, and rejecting it for that would lose
a translation that really exists. That allowance is now sized to the magnitudes involved,
`DEFAULT_EPSILON * 8.0 * (1 + |bound|)`, matching the crate's own scaled-epsilon habit. It absorbs
elimination rounding and nothing else, so a real gap of `1e-5` is refused while a shape resting
exactly against the wall still gets its translation. `FIT_TOLERANCE` is gone.

Checked at every boundary rather than on the reported case alone: oversized is refused at three
poses, a shape that genuinely fits still fits, and an exactly-fitting shape off centre still returns
`(-0.5, 0)` through the solver path, which is the case the allowance exists for.

**T3, nothing tested the gap the defect lived in.** The only oversize fixture overshot by `0.5`,
five orders of magnitude above the tolerance, so no assertion separated an exact feasibility test
from a relaxed one. Both dimensions now refuse `Ball::new(1.000005)` at three poses and keep an
exactly-fitting control so the test cannot be satisfied by refusing everything near the boundary.
Proved discriminating by re-injecting the absolute tolerance: the new test fails in 2D and 3D and
passes once the fix is back.

**S2, the patch broke a CI gate.** `cargo fmt --check` reported 0 diffs on base and 94 on the patched
tree, 80 of them in the test files, and `.github/workflows/parry-ci-build.yml` runs that command as
its first step. `cargo fmt` took it to 0, touching only files this submission owns.

**The cost, and it is the uncomfortable part.** N8 fails the new test and nothing else, so it carried
the same defect the reference did. Three of the four implementations examined got this wrong, which
is the clearest evidence the finding was real, and it drops the measured rate from 2/10 to **1/10**.
That is inside the band and still solvable, but it is the floor: N1 is now the only passing run.

292 tests, matrix green in both orders, base 435 of 435, all 292 failing on base, fmt clean.

## Three advisories re-probed against the current state, all declined (2026-08-22)

Re-run rather than answered from the earlier notes, because the rate now sits at 1 of 10 and any test
that costs N1 makes the task unsolvable.

| input | reference | N1, the only passing run |
|---|---|---|
| open oriented polyline | `Inside` | `Inside` |
| self-intersecting bowtie, shape at the centre | `Crossing` | `Crossing` |
| self-intersecting bowtie, shape 9 units away | `Crossing` | **`Inside`** |
| empty `Compound` | panics on construction | panics on construction |
| compound holding a compound | panics on construction | panics on construction |

**Invalid boundary topology is now decided by a stronger fact than before.** Neither implementation
returns `Unsupported` for any of it, so asserting that would fail both and take the rate to 0 of 10.
More telling is the last row of the bowtie: the reference says `Crossing` and N1 says `Inside` for the
same input. Two implementations that both pass the whole suite disagree about what a self-intersecting
boundary means, which is what unspecified behaviour looks like from the outside. Pinning either answer
would fail the other, so there is no value to write down.

**The two composite suggestions remain unconstructible,** and this was checked by construction rather
than by reading: `Compound::new(Vec::new())` panics, and a compound holding a compound panics with
"Nested composite shapes are not allowed". Both are parry's own assertions, untouched by this
submission, so no test can reach either state.

**One of the three had a reachable version, and it is now covered.** The empty-`Compound` request is
unconstructible, but the worry underneath it is not: that a compound-specific early return could hide
in the union fold and no test would notice, because compounds and polylines are exercised separately.
That is testable without an empty compound. Both dimensions now build the same two segments twice,
once as a `Compound` of two segment shapes and once as a `Polyline` of two disconnected edges, and
require identical answers for `Inside`, `Crossing` and `Outside` plus `fits_inside` and clearance. A
fold that short-circuits on one representation and not the other now fails.

Checked before adding: the reference and N1 agree on every one of those five comparisons, so the test
costs no passing run and the rate stays where it was.

No change to the other two. 294 tests, rate 1/10.

## The one-ULP report: same defect I raised, wrongly cleared on re-review (2026-08-22)

A report arrived saying `fits_inside` returns true for a ball one representable step wider than a
unit cuboid. Reproduced immediately: `r = 1.0000001`, `r > 1.0` is exactly true, `fits` is `true`,
`fitting_translation` is `Some((-1.19e-7, 0))`, while clearance says `-1.19e-7` and containment says
`Crossing`. The same self-contradiction as before.

**It is the same mechanism I had already flagged, and I cleared it in error.** My own re-review
measured this exact residual: I swept container scales and recorded the largest wrongly-accepted
oversize as `6.4e-7` at half-extent 1, which contains this `1.19e-7` case, and I dismissed it as
"sub-ULP relative, at the arithmetic floor".

That reasoning is wrong here, and the reason is worth writing down. `1.0 - (1.0 + EPSILON)` is
exactly `-EPSILON` in binary floating point, no rounding involved, so both opposing walls carry an
exactly representable negative bound and the contradiction is established without any error term.
There is no arithmetic floor to hide behind: the tolerance was the only thing accepting an
impossible placement. Measuring the residual and calling it noise was the mistake; I should have
asked whether the residual case was itself exact.

**The fix is smaller than the previous one.** The slack is gone entirely and the comparison is now
exact, which also collapses the two predicates that had grown apart into one. Tested before
committing to it: all 294 pass with no slack at all, and the case the slack was supposed to protect,
a shape resting exactly against a wall at an off-centre pose, still returns its translation, at
`x = 0.5` and `x = 0.9` and on slanted polygon walls. The allowance was never load-bearing.

**The clippy gate went with it.** `RUSTFLAGS: -D warnings` on the repository's clippy job turned a
`needless_range_loop` in the elimination helper into a build failure; the inner loop now iterates the
row slice, and both crates are clean under the CI flag.

**What could not ship is the assertion, not the fix.** Pinning the one-step case in the tests fails
N1, the only passing run, and takes the batch to 0 of 10, which is an automatic reject. The reference
is now exact and answers that case correctly; the suite still holds solvers to the `5e-6` overshoot,
which is where N5 and N8 actually go wrong. The gap between what the reference does and what the
tests demand is deliberate and recorded here rather than left implicit.

294 tests, matrix green, fmt and clippy clean, N1 back at 294 of 294, rate 1/10.

## The exact predicate went one step too far (2026-08-23)

Removing the allowance to fix the one-step oversize case introduced the opposite defect, and a
differential sweep found it: of 1110 configurations that provably fit, one was refused. A ball of
radius `1.5166667` in a diamond of inradius `2.4` reported `fits_inside = false` at pose `(-3, 2)`
while the same ball at six other poses in the same sweep reported true. Whether a translation exists
cannot depend on where the shape starts, so that was the reference denying a placement that exists.

Isolated by substituting only the predicate: exact rejects it, the scaled allowance accepts it, the
original absolute allowance accepts it. The allowance had been absorbing real solver rounding on
slanted walls, where a candidate is the solution of a two-plane system and can land a few units in
the last place outside the very plane it came from. My earlier check missed it because all six cases
I tried were axis-aligned or centred, and there the elimination is exact, so the allowance never
carried any weight.

**The two jobs are now done by two pieces of code.** Whether the walls leave room is decided from
the bounds before the search: two walls that face each other admit a translation exactly when their
bounds sum to zero or more, which is a comparison between two stored numbers with no computed point
in it, so it stays exact however narrow the shortfall. That refuses the shape one representable step
too wide. Candidates are then validated with an allowance sized to the magnitudes involved, which
restores the slanted-wall placements. Neither piece can cover for the other's mistake.

Verified across 1138 configurations: **0 wrongly refused, 0 oversized accepted.** The seven-pose
diamond sweep is all true, and a ball one step over is refused at every pose in both dimensions.

**The coverage hole that let it ship green is closed too.** One of 40 fitting tests varied the pose,
so nothing asserted the property that broke. Both dimensions now put one shape and container through
nine poses and require a single answer, with an oversized control so the test cannot be satisfied by
refusing everything. The 2D form uses the asymmetric hull that actually reproduces the defect, proved
by re-injecting it: the test fails with the defect and passes with the fix. My first attempt at this
test used the symmetric `diamond_polygon` helper and passed under the defect, which would have been a
worthless regression test; the fixture had to be chosen against the failure, not against convenience.

**The harness comment finally sits on the function it describes.** Carried unresolved through three
reviews; `verify_xml` is documented and `harness_failure` keeps only its own note.

296 tests, matrix green, fmt and clippy clean under `-D warnings`, N1 at 296 of 296, rate 1/10.

## Status

Artifacts complete. The full patch-validation matrix is green in both application orders, both patches
reverse cleanly, base mode is byte-identical across repeated runs (292 cases) and new mode
likewise (244 cases).

Two things are outstanding, neither of them work I can finish here:

1. **Build the image on the platform.** Docker Desktop was not running locally, so the kiss3d fix is
   verified against the repository but the image itself is unbuilt.
2. **Run the agent batch** - pass-rate band, solvability gate and the mandatory FP check.
