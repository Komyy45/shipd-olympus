# eval-results.md — resvg-vector-effect-transform-box

No platform agent batch has been run yet. This file records the LOCAL validation matrix and is the
per-agent table for every future batch.

## Local validation matrix (2026-08-18)

Repo: `linebender/resvg` @ `021d44b75af1455cb557aa6217da66f22c5c3dc0`

| State | `./test.sh base` | `./test.sh new` |
|---|---|---|
| test.patch only (base source) | **exit 0 — PASS** (1792 cases) | **exit 101 — FAIL** (1 case / 1 failure via the build-failure fallback) |
| test.patch then solution.patch | **exit 0 — PASS** (1792 cases) | **exit 0 — PASS** (153 cases) |
| solution.patch then test.patch (reverse order) | **exit 0 — PASS** | **exit 0 — PASS** |
| `git apply -R` both patches | reverses cleanly | reverses cleanly |

## Flakiness gate (mandatory) — PASS

Three consecutive runs of each mode, identical every time:

| Run | base testcases / failures | new testcases / failures |
|---|---|---|
| 1 | 1792 / 0 | 153 / 0 |
| 2 | 1792 / 0 | 153 / 0 |
| 3 | 1792 / 0 | 153 / 0 |

Re-run after the round-2 test additions; all six invocations also returned exit 0. The four new
`textPath` tests load a font database from the repo's vendored fonts, which is the only new source of
potential non-determinism, and it is stable across runs.

No timing, RNG, ordering, network, clock or resource dependence in the new tests; every assertion is a
deterministic numeric comparison on a parsed tree.

## Regression check — PASS

Full workspace suite with the solution applied: **1731 render integration + 31 writer + 28 parser +
2 lib + 153 new = 1946 passed, 0 failed**. The default `view-box` reference box keeps the previous code
path byte-identical, which is why the 1731 render references are untouched.

## Behavioural fail-on-base evidence (existing public API only)

Measured on base with no new API referenced, so the gap is behavioural and not merely a missing symbol:

| Input | base (wrong) | with solution |
|---|---|---|
| `pathLength='1000'` on a 3200-long square, `stroke-dasharray='100 100'` | `[100, 100]` | `[320, 320]` |
| `vector-effect='non-scaling-stroke'` under `scale(10)` | abs stroke bbox `(0, 0, 60, 60)` | `(9, 9, 42, 42)` |
| `transform-box='fill-box'` + `transform-origin='50% 50%'` + `rotate(90)` | abs bbox `(80, 10, 10, 20)` | `(15, 5, 10, 20)` |

## Test-count / JUnit sanity

`test.sh` uses `cargo2junit` over the libtest JSON stream (`RUSTC_BOOTSTRAP=1` + `-Z unstable-options
--format json`), so failures carry the real panic block rather than the rejected
`<failure message="test failed"/>` placeholder. Verified locally: base XML aggregates 1792 cases across 5 targets; the build-failure fallback fires correctly on base `new` mode (compilation failure emitted
as a proper failing `<testcase>`).

## Per-agent table (to fill after the first batch)

| Agent | Evaluator | Verdict | Msgs | Files | LOC | Failed test names | Failure reason | Approach note |
|---|---|---|---|---|---|---|---|---|
| _(pending)_ | | | | | | | | |

## Round 2 — AI quality review (2026-08-18)

Verdict: "Problem and tests are good quality", 3 of 4 checks OK, one WARNING on coverage.
No test leakage, behaviour-focused assertions and sanity all passed. Two gaps were named and both
were real, so both were fixed rather than argued:

1. **`pathLength` on a `textPath` start offset** was described but untested. Added 4 tests using the
   repo's own font-loading pattern (`fontdb.load_fonts_dir("../resvg/tests/fonts")`): unscaled offset
   stays 10; `pathLength='100'` on an 800-unit path scales it to 80; declaring the REAL length (800)
   is a no-op; a percentage offset is unaffected. The no-op case is a deliberate fixed-point
   discriminator (declaring the true length must change nothing).
2. **Non-inheritance was only tested for `vector-effect`.** Added one test each for `transform-box`,
   `pathLength` and the marker reference keywords, so every clause of the description's closing
   sentence ("None of these attributes is inherited") now has a discriminator.

New-test count 55 -> **62**. Final counts: base 1792 / 0 failures, new 62 / 0 failures.
No solution change was needed — the reference already behaved correctly in all seven cases, which is
why they were pure coverage gaps rather than defects.

## Environment instability during round 2 (not a repo or patch defect)

Mid-session the machine ran down to ~1.8 GB free RAM (many accumulated background shells plus a
Docker Desktop start attempt). That produced, in order: bash `fork: Resource temporarily unavailable`,
`MEM_COMMIT failed`, and **rustc itself dying with `STATUS_STACK_BUFFER_OVERRUN` (0xc0000409)** while
compiling third-party crates (`read-fonts`, `harfrust`, `skrifa`). This surfaced as a spurious
`base exit=101`. Proof it was environmental, not a real failure: dependencies do not depend on the
patch, yet the same dependency compiled fine in the very next step. After stopping orphaned `cargo`
processes, clearing the stale `resvg.pdb`, and re-running with `CARGO_BUILD_JOBS=2`, the cell was
re-verified in isolation: usvg half 59 passed, resvg half 1733 passed, and `./test.sh base` on base
source produced **1792 testcases / 0 failures**.

Separately, `cargo build --workspace` can hit `LNK1201` on `resvg.pdb` because the `resvg` bin and the
`resvg-capi` lib emit the same pdb name (a pre-existing repo warning, unrelated to this task).
`test.sh` never builds that bin, so it is unaffected.

## Round 3 — coverage suggestions (advisory) — all 4 adopted

Four advisory suggestions were raised; all four were implemented, and two of them found genuine
DESCRIPTION defects rather than mere coverage gaps.

1. **Nearest nested viewport — found a real description bug.** Probing a nested `<svg viewBox>`
   showed it behaves exactly like an equivalent group transform (`abs_ts` scale 10, stroke
   `(9,9,42,42)` in both). So the stroke is generated in the **outermost** coordinate system, with
   nested viewports accumulated - which matches the SVG2 "host coordinate space" wording. meta.md had
   said "nearest viewport", which contradicted both the implementation and the spec. Wording
   corrected; 3 tests added (nested viewport stroke, equivalence with a group transform, and nested
   viewport affecting `pathLength`).
2. **Singular-transform absolute fallback — found a second description bug.** meta.md claimed BOTH
   local and absolute bounds fall back to the fill bounds. They do not: under `matrix(1,1,1,1,0,0)`
   the rect collapses to the line (2,2)->(10,10), and stroking it with width 2 gives exactly
   `(2 - 1/sqrt2, ..)` = `(1.2929, 1.2929, 9.4142, 9.4142)` - hand-derived and matching the output.
   Only the LOCAL bounds fall back (the inverse does not exist). Sentence corrected and the test now
   asserts the derived absolute values.
3. **Invalid `pathLength` across `textPath`** - added zero and negative cases for the start offset,
   matching the dash-side coverage.
4. **`TransformBox` public API** - meta.md named the type and its variants but no test asserted them,
   which is over-specification. Added a `Group::transform_box()` accessor (field + accessor + wiring)
   and 5 tests: default, each keyword, both aliases, and the invalid-keyword fallback to `ViewBox`.
   meta.md now names the accessor and states the invalid-value rule.

New tests 62 -> **72**. Effective LOC 277 -> **282** (9 files, 406 raw).
Re-verified after the changes: full suite 1865 passed / 0 failed; base 1792/0 and new 72/0 three
times each; `new` still fails on base (exit 101) and `base` still passes on base (1792/0).

## Round 4 — coverage suggestions (advisory) — all 4 adopted; one closed an FP hole

1. **Rendered non-scaling strokes — this was a false-positive hole, not a coverage nicety.** The
   solution changes `crates/resvg/src/path.rs`, but every test until now asserted only tree metadata
   and bounds, so a solver could have computed bounds correctly, never touched the renderer, and still
   passed. Added a second new test target, `crates/resvg/tests/painted_frames_a9cf3f.rs`, which renders
   to a `tiny_skia::Pixmap` and counts painted pixels on a scanline. A vertical line at local x=10
   under `scale(4,1)` paints **exactly columns 39-40 (2 px)** with the effect and **36-43 (8 px)**
   without it. Also covered: uniform `scale(4)` (2 vs 8), `skewX(45) scale(2)` (3 vs 4) and
   `rotate(20) scale(3)` (3 vs 7). `test.sh` new mode now runs both targets (2 JUnit suites).
2. **Nonzero marker viewBox origins** — added a marker with `viewBox='10 20 20 20'`, so `left`/`top`
   must resolve to the viewBox MIN (10, 20) and `right`/`bottom` to min+size (30, 40). An
   implementation using only width/height lands 5 units off in each direction, so the test
   discriminates.
3. **`TransformBox` + non-scaling `StrokeBox`** — the old composition test used `translate(1,1)`,
   where the reference box cannot affect the result, so it only weakly covered the named interaction.
   Replaced with a `scale(3)` inside a `scale(2)` at `transform-origin='0% 0%'`, which separates all
   three readings: non-scaling stroke-box `tx = -38.667`, plain stroke-box `tx = -32`, fill-box
   `tx = -40`. Hand-derived: the non-scaling local stroke box starts at 9.6667, giving `6p - 38.667`.
4. **Curved `pathLength` geometry** — added a circle (`2*pi*100 = 628.3`, so dashes scale to ~62.84 —
   the small excess over 62.83 is the 4-cubic approximation of a circle) and a bowed cubic measuring
   ~1115.7, which is neither its 800-unit chord nor its 1600-unit control polygon.

New tests 72 -> **82** (76 usvg + 6 render). Solution LOC unchanged at 282 effective / 9 files.
Re-verified end to end: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base
source, and 3x flakiness identical (base 1792/0, new 82/0) — the pixel assertions are deterministic
because tiny-skia renders on the CPU.

## Round 5 — Test Fairness FAIL (7 of 82) — both causes fixed

### Cause 1: six raster-coupled render assertions (now relational)

The render tests pinned exact alpha-thresholded pixel counts (`8`, `2`, `vec![39,40]`, `4/3`, `7/3`).
The verdict is right: SVG geometry fixes the stroke WIDTH, not tiny-skia's sample placement or
antialiasing coverage, and nothing in the repo establishes those accepted values. Rewritten so every
assertion compares two measurements taken THE SAME WAY, which cancels the threshold convention:

- painted non-scaling width is independent of the transform (equal to the untransformed width, +/-1
  for subpixel phase) across `scale(4,1)`, `scale(4)`, `scale(8)`;
- the default stroke widens with scale (>= 3x the unscaled width, and monotonic 4x -> 8x);
- the effect always paints narrower than the default under the same transform;
- the painted band stays centred on the transformed geometry (+/-1);
- the effect's footprint matches the unscaled default stroke's footprint (+/-1).

The rotation and skew pixel tests were DROPPED: a horizontal scanline through a rotated band measures
width/cos(theta), not the stroke width, so any count there is a projection artefact. Rotation and skew
remain covered by the (fair, prompt-stated) bounds tests.

### Cause 2: `absolute_origin_offsets_ignore_the_reference_box_size` — a third prose bug

meta.md said "absolute offsets are unaffected by the choice", but the implementation computes
`reference.x() + offset`, so an absolute `0 0` lands on the selected box's corner. Per CSS Transforms
the origin IS measured from the reference box's origin, so the implementation is spec-correct and the
SENTENCE was wrong - the reviewer correctly identified that the test pinned one side of an ambiguity
my own prose created. Reworded to: "Every offset is measured from that box's own corner, and a
percentage additionally resolves against that box's size, so an origin of `0 0` sits on the corner of
the selected box rather than at the viewport origin." Test renamed
`absolute_origin_offsets_start_at_the_reference_box_corner`.

### Advisory items (both adopted, in the same relational style)

- explicit `vector-effect='none'` is omitted by the writer and round-trips to `None`;
- a rendered `pathLength` check: declaring half the real length doubles each dash, so FEWER dash runs
  are painted - asserted as a relation between two run-counts, never as an absolute count.

Tests 82 -> **83** (77 usvg + 6 render). Solution LOC unchanged at 282 effective / 9 files (all
changes were test-side or prose). Re-verified: both apply orders clean, reverse-apply clean, base PASS
/ new FAIL on base source, 3x flakiness identical (base 1792/0, new 83/0).

## Round 6 — coverage suggestions (advisory) — all 3 adopted

1. **`pathLength` under non-uniform transforms.** The strongest discriminator added so far. A circle
   under `scale(4,1)` becomes an ellipse whose perimeter is NOT any scalar multiple of the circle's:
   measured 171.59 against a local 62.84, where 4x would be 251.3, sqrt(det)=2 would be 125.7 and the
   mean scale 2.5 would be 157.1. Cross-checked with Ramanujan's ellipse approximation
   (a=400, b=100 -> 1715.7, so 171.57). Any implementation that scales the LOCAL length by a single
   factor instead of re-measuring the transformed geometry fails this. A skew case was added as a
   relational companion (a skewed circle must be strictly longer than the original).
2. **Writer round-trip for `transform-box` / `pathLength`.** Both are resolved INTO the tree (dashes
   already scaled, group transform already rebuilt), so re-emitting them would double-apply on the
   next parse. Verified that neither attribute is written and that re-parsing the writer's output
   reproduces the same dash pattern (320) and the same absolute bbox `(15,5,10,20)`. This closes a
   real trap: a solver that serializes `pathLength` alongside the scaled dashes breaks its own
   round-trip. A meta sentence now states the resolved-not-re-emitted rule.
3. **Marker keyword axes independently.** Added mixed cases (`refX='center'` with numeric `refY='3'`
   -> `(15,17)`, and numeric `refX='3'` with `refY='bottom'` -> `(17,10)`), so an implementation that
   only handles paired keywords fails.

New tests 83 -> **88** (82 usvg + 6 render). Solution LOC unchanged at 282 effective / 9 files.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 88/0).

## Round 7 — coverage suggestions (advisory) — all 3 adopted

1. **Resolved-attribute serialization asserted directly.** Added explicit checks that the writer's
   output contains neither `pathLength` nor `transform-box`, alongside the existing geometry
   round-trip. meta.md already states the resolved-not-re-emitted rule, so this traces to the prompt.
2. **Dash offset in outer stroke space.** Combined `stroke-dashoffset` + `pathLength` + an ancestor
   `scale(2)` + `non-scaling-stroke`. The offset must use the SAME viewport factor as the pattern:
   user space gives 320/160, the viewport gives 640/320 (local perimeter 3200 -> 6400 under the
   transform, so 6.4x rather than 3.2x). Hand-derived and matching. This closes a real co-assertion
   gap - previously the offset was only tested in user space and the viewport factor only on the
   dasharray, so an implementation could have scaled one and not the other.
3. **Raster rotation and skew.** Re-added at raster level but as INVARIANCE and ORDERING rather than
   pixel counts: the non-scaling painted AREA is unchanged by rotation (80 under `scale(2)` and 80
   under `rotate(20) scale(2)`, asserted within 1/8), and the effect paints strictly less ink than the
   default under both `rotate(20) scale(2)` (80 vs 168) and `skewX(30) scale(2)` (115 vs 176). Note
   pure rotation alone cannot discriminate - it is a rigid motion, so both paths paint identically
   (80 vs 80) - which is exactly why the earlier scanline-count version of this test was unsound.

New tests 88 -> **93** (84 usvg + 9 render). Solution LOC unchanged at 282 effective / 9 files.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 93/0).

## Round 8 — Test Fairness FAIL (2 of 93) — writer omission policy was unstated

Both flagged tests concerned the writer's omission policy for `vector-effect`, and the verdict was
right: meta.md said only "The writer emits the attribute again", which reads as unconditional and is
in direct TENSION with a test requiring an explicit `none` to be dropped. The policy itself is the
correct one and matches the repo's own writer convention (`ShapeRendering::GeometricPrecision => {}`
and `PaintOrder` are both written only when non-default, `crates/usvg/src/writer.rs`), so the fix was
to STATE the rule rather than delete the coverage:

> "The writer emits the attribute only while the effect is in force, so a path that resolves to
> `None`, whether the attribute was absent, `none` or unrecognised, is written without it."

That single sentence makes both flagged tests prompt-stated and also covers the advisory
"writer for invalid vector-effect" case, for which a test was added.

### Advisory items (all 4 adopted)

1. **Invalid marker keyword fallback, per axis** — `refX='bogus' refY='center'` gives (20,15) and
   `refX='center' refY=''` gives (15,20), so each axis falls back to the numeric/default origin
   without disturbing the other.
2. **`stroke-box` without a stroke** — coincides with `fill-box` (both `tx = -10`), which is the
   already-stated no-stroke fallback applied to the reference box.
3. **Nested viewport translation and viewBox origin** — a nested `<svg x='20' y='10' width='80'
   height='80' viewBox='5 5 8 8'>` contributes scale 80/8 = 10 and translate
   (20 - 5*10, 10 - 5*10) = (-30,-40); hand-derived and matching, with stroke bounds
   (29,19,42,42). This covers translation and a nonzero viewBox origin, not just pure scaling.
4. **Writer for an unrecognised `vector-effect`** — resolves to `None`, is omitted, and re-parses to
   `None`.

New tests 93 -> **97** (88 usvg + 9 render). Solution LOC unchanged at 282 effective / 9 files.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 97/0).

## Round 9 — coverage suggestions (advisory) — both adopted

1. **Element-local transform.** A real gap: every non-scaling-stroke test so far put the transform on
   an ancestor `<g>`, never on the element itself, although the description says "the element and its
   ancestors". Added three tests - the effect with `transform` directly on the path gives the same
   absolute (3,0,18,6) and local (0.75,0,4.5,6) bounds as the ancestor form; the two forms are also
   compared relationally; and a combined case (`scale(2)` on the parent, `scale(2,0.5)` on the
   element) accumulates to the same net result.
2. **Marker viewBox midpoint with a nonzero origin.** `center` was only ever tested on a marker
   without a viewBox (origin 0), and the nonzero-origin marker test only used the endpoint keywords.
   With `viewBox='10 20 20 20'`, `center` must resolve to origin plus half-size (20, 30), giving a
   marker box of (15,15,10,10); a half-size-only implementation would give (20,25).

New tests 97 -> **101** (92 usvg + 9 render). Solution LOC unchanged at 282 effective / 9 files.

### Note on one flaky observation

ORDER 1's "new mode with solution" returned exit 127 (a fork failure, not a test failure) in the
validation sweep, while ORDER 2 ran the identical command and returned 0. Rather than report the
matrix green off that observation, the cell was re-checked directly (exit 0, 101 testcases, 0
failures, 2 suites) and then three more times in the flakiness gate - four clean runs in total. This
is the same intermittent fork/memory instability recorded in Round 2, not a defect in the artifacts.

## Round 10 — coverage suggestions (advisory) — all 3 adopted

1. **Nonzero absolute transform-origin offsets.** The previous absolute test used only `0 0`, which
   proved the corner shift but not that an offset is ADDED to it. With `transform-origin='3 4'`:
   fill-box gives `tx=-13, ty=-14` (corner 10 plus 3 and 4) and stroke-box gives `tx=-11, ty=-12`
   (corner 8 plus 3 and 4). Hand-derived and matching, and the two boxes stay distinguishable.
2. **Malformed `pathLength` syntax.** `abc`, an empty value and `nan` are all ignored exactly like a
   missing or non-positive declaration (dashes stay `[100,100]`), with no parse failure. A companion
   test pins that valid exponent syntax still counts: `1e3` is 1000, so dashes scale to `[320,320]` -
   guarding against an over-broad "reject anything unusual" reading.
3. **Rendering of `transform-box`.** The renderer had only been exercised for `vector-effect`. Added
   two painted-frame tests, expressed as geometry rather than pixel counts: rotating about `fill-box`
   leaves the painted centroid where the untransformed shape's centroid is (29.5, 49.5 in both cases,
   asserted within 1px) because rotating a shape about its own centre is centroid-preserving, while
   `view-box` swings it across the viewport to (49.5, 29.5). Both preserve painted area (800), since
   both are rigid rotations.

New tests 101 -> **106** (95 usvg + 11 render). Solution LOC unchanged at 282 effective / 9 files.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 106/0).

## Round 11 — coverage suggestions (advisory) — both adopted

1. **Degenerate / empty reference boxes.** Every previous transform-box test used a positive-area box,
   so the degenerate path was unverified. Added three checks, all finite and correct:
   - zero-height geometry (a horizontal line, box 10..30 x 10..10) with `fill-box` and a 50% origin
     resolves to (20, 10) - corner plus half of a zero-height side - giving `tx=-20, ty=-10`;
   - the same geometry under the default `view-box` gives `tx=-50, ty=-50`, so a flat box is still
     distinguishable from the viewport;
   - a group with NO children keeps a finite transform (`tx=ty=0`) instead of producing NaN.
2. **Round-trip after invalid declarations.** `pathLength='abc'` and `transform-box='padding-box'`
   are ignored, are not written back, and the geometry survives the round-trip byte-for-byte
   (dashes stay `[100,100]`; the rect stays `(80,10,10,20)` under the view-box fallback).

New tests 106 -> **111** (100 usvg + 11 render). Solution LOC unchanged at 282 effective / 9 files.

### Build-cache corruption found and cleared

ORDER 2's base cell failed with `E0786: found invalid metadata files for crate tiny_skia` /
"only metadata stub found for rlib dependency". That is a CORRUPTED cargo target directory - truncated
`.rmeta` files left behind by the earlier rustc `STATUS_STACK_BUFFER_OVERRUN` crashes - not a defect in
the patches. `cargo clean` removed 8671 files / 5.6 GiB, the workspace rebuilt from scratch in 1m52s,
and the FULL matrix then ran clean end to end. Worth recording: after a rustc crash on this machine,
the target dir must be cleaned before any validation result is trustworthy.

## Round 12 — Test Fairness FAIL (1 of 111) — unstated empty-box fallback

`fill_box_on_a_group_with_no_children_stays_finite` required `tx == ty == 0` for an empty `fill-box`
group. The verdict is correct: the description never defines a fallback for an element with NO object
bounding box, and the repo offers no convention either - `calculate_bounding_boxes` returns an
`Option<NonZeroRect>`, so an empty group genuinely has no box. Skipping the origin, falling back to
`ViewBox`, and using a zero box are all defensible, and only some of them yield zero translation. My
implementation happens to use the zero box, so the test was pinning my choice rather than a stated
rule.

Fix: the zero-translation assertion was REMOVED and the test now asserts only that all six matrix
components are finite. That holds under every defensible reading, so the test is fair, while still
guarding the thing that actually matters - that an absent reference box cannot produce NaN or a panic.
No meta sentence was added: specifying an empty-box fallback would be spec-lawyering for an edge case
with no practical consequence, and the reviewer's own note ("the finite-value concern is sensible")
points at exactly this narrower assertion.

### Advisory items (all 3 adopted)

1. **Marker aspect-ratio handling.** A marker with a non-square `viewBox='0 0 40 10'` in a 20x10
   viewport: `preserveAspectRatio='none'` yields a 20x10 content box while `meet` yields 20x5, and both
   anchor at x=10. That confirms the keyword reference is resolved in viewBox coordinates and then
   carried through the existing alignment transform - notably `xMidYMid` and `xMinYMin` agree, because
   the ref point passes through the same viewBox transform as the content, so the alignment offset
   cancels.
2. **StrokeBox cap and join extents.** Previously only rectangular stroke extents were used. An open
   path with `butt` caps gives `tx=-10`, while `square` and `round` both give `-8` (the cap extends
   half a width past each end). A sharp miter join gives `tx=-8.211, ty=-5.528`, both hand-derived: the
   join half-angle is 26.565 degrees so the miter tip reaches 2/sin(26.565) = 4.472 above the apex
   (10 - 4.472 = 5.528), and the start cap's perpendicular offset is 2*0.894 = 1.789 (10 - 1.789 = 8.211).
3. **`pathLength` across subpaths.** `M 0 0 L 300 0 M 0 100 L 400 100` measures 700, so dashes scale to
   70. An implementation that counted the MoveTo gap (316.2) would give ~101.6, so the test
   discriminates.

New tests 111 -> **115** (104 usvg + 11 render). Solution LOC unchanged at 282 effective / 9 files.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 115/0).

## Round 13 — coverage suggestions (advisory) — all 3 adopted; one found a fifth prose gap

1. **Transformed textPath — exposed a description ambiguity.** The suggestion asked whether a
   user-unit `startOffset` uses "the same transformed real-length factor as dashes". Probing showed it
   does NOT, and should not: the referenced path's OWN transform IS counted (`transform='scale(2)'`
   takes the 800-unit path to 1600, so a 10-unit offset becomes 160), but `vector-effect` on that path
   leaves the offset at 80. That is right - a textPath offset is a layout distance along a guide path,
   not a stroking concern - but meta.md's closing sentence ("the real length is measured in whichever
   coordinate system the stroke is generated in") read as if it governed the textPath case too.
   Reworded to scope the stroke-space rule to dashes and to state that a textPath offset measures the
   referenced path's own geometry, including a transform of its own, with stroking effects excluded.
   Three tests added (own transform -> 160; effect ignored -> 80; percentage of the transformed length
   -> 400 versus 200 untransformed).
2. **Nested viewport rendering.** The nested-viewport case had only been checked at tree level. Added
   a raster test through a real nested `<svg viewBox='0 0 10 10'>`: without the effect the nested
   viewport scales the stroke to 20 painted columns, with it the stroke paints the declared width
   (2 columns, matching the unnested effect within 1px) and stays centred on the mapped geometry at
   x=40. Relational and invariance-based, so no antialiasing convention is pinned.
3. **Mixed transform-origin units.** `transform-origin='3 50%'` on a `(10,10,20,10)` fill-box gives
   `tx=-13` (corner 10 plus the absolute 3) and `ty=-15` (corner 10 plus half of the 10-unit height),
   confirming each axis resolves its own unit against the box independently.

New tests 115 -> **120** (108 usvg + 12 render). Solution LOC unchanged at 282 effective / 9 files.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 120/0).

## Round 14 — coverage suggestions (advisory) — both adopted; one required a solution fix

1. **CSS presentation syntax — found a genuine registration gap.** The suggestion was conditional
   ("if those properties are expected to work through the cascade"), and checking revealed an
   inconsistency: `AId::VectorEffect` was already in `is_presentation()`, but `AId::TransformBox` was
   NOT - even though its siblings `Transform` and `TransformOrigin` are both listed there AND in
   `is_non_inheritable()`, and `transform-box` is a CSS property from the same spec. So
   `style='transform-box:fill-box'` silently did nothing. Registered it in both lists exactly like its
   siblings (+2 lines, the only solution change this round). Both properties now behave identically
   whether supplied as an XML attribute, in a `style` attribute, or through a `<style>` stylesheet -
   verified for all three routes, and the 1792-case baseline is unchanged, so the registration did not
   disturb the render or writer references. A meta sentence now states the rule.
2. **Signed dash offset.** `stroke-dashoffset='-50'` under `pathLength` keeps its sign in both spaces:
   -160 in user space (x3.2) and -320 under non-scaling-stroke (x6.4), mirroring the positive-case
   factors exactly.

### meta.md trimmed back under the hard cap

The accumulated clarifications had pushed the description to 533 words, over the 500-word hard cap.
Tightened to **455** by condensing prose only - every stated rule was checked to still be present,
since each now has a test behind it. Longest paragraph 99 words, ASCII clean.

New tests 120 -> **123** (111 usvg + 12 render). Solution now **10 files / 284 effective** (was 9/282).
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 123/0).

## Round 15 — Test Fairness FAIL (1 of 123) — the empty-box test REMOVED

`fill_box_on_a_group_with_no_children_stays_finite` was flagged again, this time even in its weakened
finiteness-only form: the reviewer's position is that even a "no NaN" policy is author-selected, since
the description never says how `transform-box` resolves when no object bounding box exists (identity,
viewport fallback, skipped transform and zero box are all plausible).

That is correct, and no assertion strength fixes it - the test's ONLY purpose was to pin behaviour for
an unstated scenario. Rather than spec-lawyer an empty-reference-box rule into meta.md for an edge case
with no practical consequence, the test was **deleted**. Nothing stated loses coverage: the degenerate
zero-height reference box is still covered by `fill_box_handles_geometry_with_no_height` and
`a_flat_reference_box_still_differs_from_the_viewport`, both rated fair.

### Advisory item adopted: CSS cascade precedence

Previously each input route was tested in isolation. Measured precedence with conflicting values and
it is exactly standard CSS - **presentation attribute < stylesheet < inline style** - for both
properties, including explicit `none` / `view-box` overrides:

| sources | result |
|---|---|
| attribute `non-scaling-stroke` + stylesheet `none` | `None` |
| attribute `none` + stylesheet `non-scaling-stroke` | `NonScalingStroke` |
| stylesheet `none` + inline `non-scaling-stroke` | `NonScalingStroke` |
| stylesheet `non-scaling-stroke` + inline `none` | `None` |
| attribute `non-scaling-stroke` + inline `none` | `None` |

`transform-box` behaves identically (attribute fill + sheet view -> view; sheet view + inline fill ->
fill). Three tests added, and meta.md now says the usual cascade order settles a disagreement, so the
ordering is not an unstated policy.

Net tests 123 -> **125** (113 usvg + 12 render) after removing one and adding three.
meta.md 468 words (cap 500). Solution unchanged at 10 files / 284 effective.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 125/0).

## Round 16 — coverage suggestions (advisory) — both adopted

1. **Ignored `pathLength` and the dash offset.** A genuine co-assertion gap: the ignored-declaration
   tests checked the dash ARRAY and the textPath offset but never the dash offset itself, so an
   implementation could have left the array alone while still scaling the offset. Now pinned: with
   `stroke-dashoffset='50'`, a missing, zero, negative or malformed declaration leaves the offset at
   50 (and the array at `[100,100]`), while a valid `pathLength='1000'` moves it to 160.
2. **CSS invalid values and non-inheritance across sources.** Verified that the fallback and the
   non-inheritance rule behave identically no matter which presentation-property source is used:
   - an invalid `vector-effect` resolves to `None` via the attribute, an inline `style`, and a
     stylesheet;
   - an invalid `transform-box` falls back to `view-box` (bbox `(80,10,10,20)`) through all three;
   - a stylesheet selector on an ANCESTOR (`g{vector-effect:non-scaling-stroke}` /
     `g{transform-box:fill-box}`) does not reach the child, so the rect keeps ordinary stroke bounds
     `(0,0,60,60)` and the view-box origin. Non-inheritance therefore holds through the cascade, not
     just for XML attributes.

No meta change was needed: invalid-value fallback, non-inheritance and source equivalence are all
already stated.

New tests 125 -> **129** (117 usvg + 12 render). Solution unchanged at 10 files / 284 effective.
Re-verified: both apply orders clean, reverse-apply clean, base PASS / new FAIL on base source, and
3x flakiness identical (base 1792/0, new 129/0).

## Round 17 — Verify Solution FAIL — three render tests passed WITHOUT the solution

The wrapper found three new tests passing on base, meaning they did not actually require the solution:
`painted_default_stroke_widens_with_the_transform`,
`painted_non_scaling_stroke_is_unchanged_by_rotation`,
`painted_non_scaling_stroke_stays_centred_on_the_geometry`.

All three were genuinely non-discriminating:
- the first only measured the DEFAULT stroke, so it is a pure control that behaves identically on base;
- rotation-invariance of the painted area holds for a plain stroke too, because rotation is a rigid
  motion - the property is true with or without the feature;
- a stroke is centred on its geometry whether or not it scales, so the centring claim was also
  base-true.

### Why my own validation missed it (the important part)

`./test.sh new` on base returned exit 101, and I read that as "the new tests fail on base". It did NOT
mean that. The usvg target references new API so it COMPILE-fails on base, and that single failure set
the exit code - masking the fact that the resvg render target compiles fine on base (it uses only
`resvg::render` and `usvg::Tree`) and that three of its tests genuinely passed. An aggregate exit code
cannot answer a PER-TEST question.

Fixes:
- deleted the pure control test (it can never fail on base, so it cannot be part of a fail-to-pass set);
- the rotation test now also asserts the non-scaling area stays far below the same transform's plain
  area (80 against 168), which is false on base;
- the centring test now also asserts each painted band equals the declared width (within 1 column),
  which is false on base where it scales to 8 or 16.

**Verified the right way this time:** with the solution reverted, the render target alone reports
`0 passed; 11 failed` - every test fails on base individually. With the solution it is 11/11 green.

New tests 129 -> **128** (117 usvg + 11 render) after deleting one and hardening two.
Solution unchanged at 10 files / 284 effective.
Re-verified: both apply orders clean, reverse-apply clean, 3x flakiness identical
(base 1792/0, new 128/0).

## Round 18 — coverage suggestions (advisory) — both adopted

1. **CSS importance and specificity.** Earlier cascade tests only covered attribute vs type-selector
   stylesheet vs inline style. Measured the two remaining mechanisms and both work:
   - a stylesheet declaration marked `!important` beats an inline `style` AND a presentation
     attribute, for `vector-effect` and for `transform-box` (the latter also verified through the
     resulting `tx = 35`);
   - selector specificity beats source order: with `rect{...}` and `#r{...}` competing, the id
     selector wins in BOTH declaration orders (giving `NonScalingStroke` when the id sets it and
     `None` when the id sets that), which is the discriminator - a naive last-wins implementation
     would flip between the two orders.
2. **`TransformBox` accessor through CSS.** Previously the CSS-sourced reference box was only checked
   through geometry. `Group::transform_box()` now also reports `FillBox` for an inline style and for a
   stylesheet, and `ViewBox` when neither supplies it.

No meta change: `!important` and specificity are part of "the usual cascade order" the description
already invokes.

New tests 128 -> **133** (122 usvg + 11 render). Solution unchanged at 10 files / 284 effective.

### Fail-on-base re-verified PER TARGET (the R17 method, not an exit code)

With the solution reverted: the resvg render target reports **0 passed / 11 failed**, and the usvg
target fails to compile (57 errors), so all 122 of its tests error. Every new test therefore requires
the solution. Both apply orders clean, reverse-apply clean, and 3x flakiness identical
(base 1792/0, new 133/0).

One transient note: a flakiness batch run immediately after the validation sweep produced compile
failures across the board, and a plain rebuild straight afterwards was clean - the same target-dir
contention recorded in Round 12. The gate was re-run and passed; results from a batch that overlaps
another cargo invocation on this machine are not trustworthy.

## Round 19 — coverage suggestions (advisory) — both adopted

1. **Percentage dash distances.** `stroke-dasharray='10% 10%'` with `stroke-dashoffset='5%'` on a
   1000x1000 viewport resolves to `[100,100]` / 50 - correct, because the SVG normalized diagonal
   `sqrt(w^2+h^2)/sqrt(2)` equals 1000 for a square viewport. Adding `pathLength='1000'` then scales
   those resolved distances by 3.2 to `[320,320]` / 160. So the percentage resolves FIRST and the
   declared-length factor applies to the result. meta.md gained one clause stating this, because the
   textPath rule is deliberately restricted to user units and the dash rule is not - leaving that
   asymmetry implicit is exactly the prose-drift class that has been caught five times already.
2. **Negative-coordinate reference boxes.** With `viewBox='-100 -100 200 200'` and a rect at
   `(-30,-20)`, offsets add to the NEGATIVE corner: `fill-box '0 0'` gives `tx=130` (the root viewBox
   translate of 100 plus 30), `'50% 50%'` gives 120/115, `'3 4'` gives 127/116, and `stroke-box '0 0'`
   gives 132/122 off the stroke corner `(-32,-22)`. All four hand-derived and matching.

New tests 133 -> **135** (124 usvg + 11 render). meta.md 487 words (cap 500).
Solution unchanged at 10 files / 284 effective.

Fail-on-base re-verified per target: render 0 passed / 11 failed, usvg 57 compile errors.
Both apply orders clean, reverse-apply clean, 3x flakiness identical (base 1792/0, new 135/0).

## Round 20 — coverage suggestions (advisory) — both adopted

1. **Percentage dashes composed with a declared length and a transformed non-scaling stroke.** The two
   stages had only been tested in separate fixtures. One fixture now chains all three in a NON-SQUARE
   800x600 viewport, and every factor was hand-checked:
   - `10%` resolves to **70.7107**, i.e. a tenth of the normalized diagonal
     `sqrt(800^2+600^2)/sqrt(2) = 707.107` - not a tenth of the 800 width, which is the discriminator
     for correct percentage resolution;
   - adding `pathLength='100'` to a 1200-unit perimeter multiplies by 12 -> **848.528**;
   - wrapping that in `scale(2,1)` leaves it at 848.528, because without the effect the length is
     measured in user space;
   - adding `non-scaling-stroke` re-measures in the viewport, where the perimeter becomes
     600 + 400 + sqrt(600^2+400^2) = 1721.11, so the factor is 17.2111 -> **1217.009** (offset 608.504).
   The 848.528 versus 1217.009 pair is what separates user-space from viewport-space measurement once
   a percentage has already been resolved.
2. **Singular transform rendering.** The collapsed-geometry case had only tree-level bounds coverage.
   At raster level the contrast is absolute: under `matrix(1,1,1,1,0,0)` the default stroke paints
   **0** pixels (its outline is built in the collapsed space and vanishes), while the non-scaling
   stroke paints **22** - the collapsed line really is stroked in the outer space. That 0/22 split also
   makes the test fail cleanly on base.

No meta change: both follow from rules already stated (percentages resolve against the viewport first;
dash length is measured in whichever space the stroke is generated in; the stroke is generated in the
outermost system).

New tests 135 -> **137** (125 usvg + 12 render). meta.md 487 words. Solution unchanged at
10 files / 284 effective.

Fail-on-base re-verified per target: the render target reports **0 passed / 12 failed** on base.
Both apply orders clean, reverse-apply clean, 3x flakiness identical (base 1792/0, new 137/0).

## Round 21 — Solution Quality PASS (3/3 comprehensiveness, 2/3 code quality) — the one blemish fixed

Verdict PASS. Comprehensiveness scored 3/3. Code quality scored 2/3 with a single, specific criticism:

> the bespoke `transform-box` offset conversion helper duplicates existing unit-conversion logic and
> hardcodes 96dpi-style constants instead of reusing the parser's established conversion path.

That was fair, and it turned out to be more than a style issue. My `resolve_box_offset` re-implemented
the unit table with literal `96.0` constants AND treated `em`/`ex` as raw numbers - so a
`transform-origin` in font-relative units was simply wrong.

Fix: the helper now delegates every non-percentage unit to the parser's own
`convert_length(.., Units::UserSpaceOnUse, state)`, keeping only the percentage case locally (the
reference-box size is inherently feature-specific). This removes all duplicated constants, honours the
configurable `state.opt.dpi` instead of a hardcoded 96, and resolves `em`/`ex` through
`resolve_font_size`.

Behavioural proof, with `font-size='20'` and a fill-box corner at 10:

| origin | before | after |
|---|---|---|
| `1em 0` | tx -11 (raw number) | **tx -30** (corner 10 + 20) |
| `0.5in 0` | -58 | -58 (unchanged, now via `dpi`) |
| `10pt 0` | -23.333 | -23.333 (unchanged, now via `dpi`) |
| `0 0` / `3 4` / `3 50%` | unchanged | unchanged |

One test added pinning the font-relative and absolute unit cases. `grep '96\.0'` over solution.patch
now returns nothing.

New tests 137 -> **138** (126 usvg + 12 render). Solution 10 files / **288 effective** (was 284).
Re-verified end to end: fail-on-base per target (render 0 passed / 12 failed, usvg 57 compile errors),
both apply orders clean, reverse-apply clean, 3x flakiness identical (base 1792/0, new 138/0).

## Round 22 — Coverage Suggestions (3, advisory)

All three probed before writing anything. Two were already implied by the description; one exposed a
genuine hole.

| suggestion | probe | verdict |
|---|---|---|
| marker units interaction | `strokeWidth` sw=3 puts the rect at (0,0,30,30) vs (20,20,10,10) at sw=1; `userSpaceOnUse` sw=3 matches sw=1 | derivable - keyword resolves in viewBox coords, marker-unit scaling composes after |
| empty reference boxes | group with no children -> ts (0,0); `M 10 10 L 10 10` -> ts (-10,-10), box (10,10,0,0) | **gap** - the no-geometry case had no stated rule |
| singular pathLength stroke space | `matrix(1,1,1,1,0,0)` + NSS -> dash **19.799** (140*sqrt2/100) vs 12.0 plain | derivable - length measured in the space the stroke is generated in |

### The empty-box conflict, resolved properly

This suggestion asked back for coverage that Test Fairness rejected **twice** (R12, R15) as an unstated
policy, and which I deleted. The two are only reconcilable because the suggestion says "**documenting**
the intended finite fallback" - the rule has to exist in the prompt before the test is fair.

So meta gained one sentence: *"An element with no geometry has an empty box at the origin."* Twelve
words, paid for by tightening the opening sentence (`recognises the ... attribute names` -> `parses`).
meta 487 -> **495 / 500**. Now the test asserts a stated rule instead of pinning an implementation
accident.

Note the geometry-with-zero-size case never needed a new rule: "every offset starts at that box's own
corner, and a percentage also resolves against its size" already fixes it - corner (10,10), 50% of size
0 = 0, so tx = 10 - 2*10 = -10. Only *no box at all* was undefined.

### Point-collapse needed no policy

I probed whether a fully degenerate transform creates an undefined zero-length dasharray. It does not:
`matrix(0,0,0,0,0,0)` and `scale(0)` drop the path entirely, so there is nothing to define. Only the
line-collapse (`matrix(1,1,1,1,0,0)`) keeps geometry, and its length is finite. No rule added - I am not
pinning behaviour the description does not reach.

### Tests added (5)

`marker_keyword_reference_scales_with_the_stroke_width_units`,
`marker_keyword_axes_compose_with_the_stroke_width_units` (nonzero viewBox origin `4 6 20 20`, centre
and left/top axes), `an_empty_reference_box_sits_at_the_origin` (fill-box and stroke-box -> identity
translation, view-box -> -50/-50 as a geometry-independent control),
`a_point_sized_reference_box_uses_its_corner`, `a_declared_length_measures_the_collapsed_stroke_space`.

Every one discriminates on base independently of the compile failure: base ignores the keywords (marker
lands at 30,30), ignores transform-box (all three boxes give -50/-50), and ignores both pathLength and
vector-effect (dash stays [10,10]).

New tests 138 -> **143** (131 usvg + 12 render). Solution 10 files / **283 effective** (see below).

### Validation

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | 12 cases / **12 failures** (render); usvg target compile-fails |
| order 1, + solution | 1792 / 0 PASS | **143 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **143 / 0 PASS** |

Reverse-apply clean both patches. Flakiness 3x: base 1792/0, new 143/0, identical test-name sets.

Interruption worth noting: the first order-2 attempt died on `No space left on device` - the system
drive hit 0 bytes free and the shell could not write its own output. Two orphaned `cargo.exe` processes
from the killed run exited on their own and released ~5 GB; order 2 was re-run clean. Nothing was
deleted to recover.

### Late catch in the same round: a duplicated clone I had introduced

The pre-generate comment scan flagged `// TODO: avoid re-alloc` appearing twice as an added line while
base has it once. Both comments are relocated repo text, so the scan hit was cosmetic - but chasing it
found a real regression of mine.

Base computed the skewed path **once** and reused it for both absolute boxes:

```rust
if abs_transform.has_skew() {
    let path2 = data.as_ref().clone().transform(abs_transform)?;
    abs_bounding_box = path2.compute_tight_bounds()?;
    abs_stroke_bounding_box = calculate_stroke_bbox(stroke, &path2)...;
}
```

Splitting that into a fill branch and a stroke branch (needed, because non-scaling-stroke takes a
different route for the stroke box) left the default skewed path cloning the geometry **twice** - the
exact re-alloc the original TODO warns about, doubled.

Fixed by hoisting the transformed path into one `Option` computed once and borrowed by both branches.
One clone again, both original comments appear exactly once, and `grep -cE '^\+.*TODO'` is now 1,
matching base, so it reads as pure relocation. Authored non-doc comments: **0**. The `///` docs on the
new public items stay - usvg doc-comments every public item in `tree/mod.rs`, so that is the repo
convention.

Effective LOC 288 -> **283**, because the fix deletes duplicated lines. Taking the smaller number:
padding a known redundant clone back in to protect a LOC figure would be exactly the dead weight the
rules forbid.

### Re-validated after the refactor

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | 12 cases / **12 failures**; usvg target compile-fails (exit 101) |
| order 1, + solution | 1792 / 0 PASS | **143 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **143 / 0 PASS** |

Reverse-apply clean on both patches. Flakiness 3x: base 1792/0, new 143/0, identical test-name sets.

## Round 23 — Coverage Suggestions (3, advisory)

Probed all three first. None needed a prose change: each was already determined by a sentence meta
carries.

| suggestion | probe | verdict |
|---|---|---|
| dash rendering details | first painted column **0 -> 3 -> 6** for offset 0, -3, and -3 with `pathLength='50'`; runs 10 -> 5 | derivable - the declared length scales the offset like any other distance |
| marker keywords at every placement | collinear left/top -> (20,30) (50,30) (80,30); centre -> shifted -5,-5; right/bottom -> -10,-10 | derivable - the keyword names the marker viewport, independent of which placement uses it |
| transform-box CSS `inherit` | `transform-box: inherit` under a `fill-box` parent -> **ViewBox**, ts -50/-50, identical to an invalid value | derivable - meta already says "any other value falls back to `ViewBox`" |

### The `inherit` question, answered rather than assumed

The suggestion was conditional: *if* explicit `inherit` is meant to follow standard CSS semantics. It is
not. usvg implements no CSS-wide keywords here, so `inherit` is simply an unrecognised value and falls
back like any other. meta already covers that twice over - "any other value falls back to `ViewBox`",
"any other attribute value means `None`", and "None of these attributes is inherited". Confirmed the
same for the effect: `vector-effect: inherit` under a `non-scaling-stroke` parent resolves to `None`.

This is a good discriminator precisely because a solver who reaches for a general CSS engine gets it
wrong, and the prompt already says which way it goes. No sentence added.

### The rotation-invariant marker assertion

Rather than pin rotated bounding boxes, the turning-path test asserts the invariant: with
`refX='center' refY='center'` the marker's box **centre** lands exactly on the vertex at start, mid and
end, whatever `orient='auto'` does to it. Measured centres (20,20), (60,20), (60,60) against a
`M 20 20 L 60 20 L 60 60` path - the mid marker sits on the 45-degree bisector and its axis-aligned box
grows to 14.142, which the test also checks, without depending on that number's exact provenance.

### Tests added (5)

usvg: `marker_keyword_references_apply_at_every_placement`,
`marker_keyword_centre_stays_on_the_vertex_under_orientation`,
`an_explicit_inherit_keyword_does_not_pull_the_reference_box_down`,
`an_explicit_inherit_keyword_does_not_pull_the_effect_down`.
resvg: `painted_dash_offset_follows_the_declared_length`.

New tests 143 -> **148** (135 usvg + 13 render). Solution byte-identical this round (md5 unchanged):
10 files / **283 effective**.

### Validation - render target re-checked against the R17 failure mode

The new test is a *render* test, and the render target compiles on base, so it is exactly the shape that
slipped through at R17. Verified explicitly: on base `painted_dash_offset_follows_the_declared_length`
carries a `<failure>` element, and the render target reports **13 cases / 13 failures**. It fails on the
doubling assertion, since base ignores `pathLength` and leaves the delay at 3 instead of 6.

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **13 cases / 13 failures** (render); usvg target compile-fails |
| order 1, + solution | 1792 / 0 PASS | **148 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **148 / 0 PASS** |

Reverse-apply clean. Flakiness 3x: base 1792/0, new 148/0, identical test-name sets.

## Round 24 — Solution Quality PASS (2/3, 2/3) — both criticisms were real bugs

Verdict PASS, but Comprehensiveness dropped to 2/3 and Code Quality stayed 2/3 on two specific claims.
I reproduced both before touching anything. Both were correct.

### 1. Nested group caches drifted after a reference-box rewrite (the serious one)

Cited under BOTH scores. `reset_abs_transforms` recursed into child groups and refreshed leaf paths,
but never recomputed a nested group's own cached aggregates, and `calculate_bounding_boxes` does not
recurse - it aggregates whatever the children already hold. So the outer group re-aggregated stale
child values.

Reproduced with `<g transform-box='fill-box' transform-origin='50% 50%' transform='scale(2)'><g
transform='translate(5,5)'><rect x='10' y='10' width='20' height='20'/></g></g>`:

| | before | correct |
|---|---|---|
| inner `abs_transform` | (-15,-15) OK | (-15,-15) |
| inner `abs_bounding_box` | **(-20,-20,40,40)** | (5,5,40,40) |
| outer `abs_bounding_box` | **(-20,-20,40,40)** | (5,5,40,40) |
| inner `abs_layer_bounding_box` | **(-20,-20,40,40)** | (5,5,40,40) |
| leaf path `abs_bounding_box` | (5,5,40,40) OK | (5,5,40,40) |

This is not merely a robustness gap - meta states *"Changing reference box keeps the absolute transforms
and bounds of the whole subtree consistent"*, so stale nested bounds violate a documented requirement.
That is why it cost Comprehensiveness, correctly.

Fix: recurse first, then recompute, so each nested group is rebuilt bottom-up before its parent
aggregates it.

```rust
Node::Group(group) => {
    group.reset_abs_transforms(self.abs_transform);
    group.calculate_bounding_boxes();
}
```

Same treatment for `text.flattened`. Blast radius is small: `reset_abs_transforms` is only reached from
the transform-box rewrite path, which is why 1792 base tests stayed green.

### 2. `vector-effect` missing from the non-inheritable table

`is_inheritable()` is `is_presentation() && !is_non_inheritable()`. `AId::VectorEffect` was in the
presentation list but not the non-inheritable one, so the shared metadata reported it as **inheritable**
- wrong per SVG2 and per my own prompt sentence "None of these attributes is inherited". Behaviour was
already right only because I read the attribute directly via `node.attribute()`. Added `AId::VectorEffect`
alongside `AId::TransformBox`. No behavioural change, and the existing non-inheritance tests still pass.

### A wrong test of my own, caught on the way

My first attempt asserted `abs_bounding_box == bounding_box.transform(abs_transform)` for every nested
group. That is false under rotation or skew: the aggregate of children's absolute boxes is **tighter**
than re-axis-aligning the local box through the transform (measured width 33.59 against 43.21). Split
into two invariants - exact equality for axis-aligned subtrees, containment for rotated/skewed ones. A
second failure was my own arithmetic: the deep fill-box is (2,14,18,25), so a 25%/75% origin is
(6.5,32.75) giving tx -3.25 / ty -32.75, not the -3.5/-25.5 I had written. Code was right both times.

### Tests added (3)

`a_reference_box_keeps_nested_group_bounds_consistent` (exact numbers, the minimal repro),
`a_reference_box_keeps_a_deep_subtree_consistent` (three levels, axis-aligned, exact invariant),
`a_rotated_reference_box_keeps_a_deep_subtree_enclosed` (rotate + skew, containment invariant).

New tests 148 -> **151** (138 usvg + 13 render). Solution 10 files / **287 effective** (was 283).

### Validation

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | 13 / **13 failures** (render); usvg target compile-fails |
| order 1, + solution | 1792 / 0 PASS | **151 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **151 / 0 PASS** |

Base breakdown unchanged after both fixes: 28 parser + 31 write + 2 resvg lib + 1731 integration.
Reverse-apply clean. Flakiness 3x identical, matching test-name sets.

## Round 25 — Test Fairness WARNING (2 clarifications) — both adopted

Verdict was a warning, not a fail: interface information OK, behaviours flagged as two "minor
ambiguities rather than contradictions". Both were fair, and both describe behaviour my tests already
pin, so the prompt had to say them outright.

**1. The `inherit` keyword.** meta said "None of these attributes is inherited", which describes the
default but does not say what happens when an author *writes* `inherit`. My tests assert it resolves to
the non-inherited default. The rule was technically derivable - `inherit` is "any other value", which
falls back - but a solver could reasonably read `inherit` as a CSS-wide keyword the CSS layer handles
rather than as just another value. Now stated: *"None of these attributes is inherited, and `inherit` is
not one of their values, so it falls back like any unrecognised one."*

**2. Marker keyword precedence.** meta called the `viewBox` the marker viewport, which implies but does
not state that the keyword is resolved in viewBox coordinates *before* the aspect-ratio fit.
`marker_reference_keywords_precede_the_aspect_ratio_fit` asserts exactly that ordering. Now stated:
*"...which is its `viewBox` when present, fixing the point there before any aspect-ratio fit."*

### Fitting it inside the cap

meta was at 495 of 500 words and the two additions cost 27, so the first draft landed exactly on 500 -
no margin for a later edit. Condensed six sentences without dropping a single asserted rule:

- `a nested viewport is one of those transforms` -> `a nested viewport counts as one`
- `Report the resolved value as ... from a vector_effect() accessor` -> `A vector_effect() accessor ... reports`
- dropped `(absent, none or unrecognised)` - already implied by "any other attribute value means `None`"
- `reported by a transform_box() accessor on a group as TransformBox` -> `a transform_box() accessor on a group reports TransformBox`
- `A dash distance written as a percentage resolves ... and is then scaled like any other` -> `A percentage dash distance resolves ..., then scales like any other`
- `where two of the three disagree the usual cascade order settles it` -> `the usual cascade order settles disagreements`

Final **492 / 500**, longest paragraph 109 words, ASCII, no double-dash. Verified all twelve
test-asserted rules survive the rewrite by grepping each one back out of the file.

### No code or test change

Both criticisms were description-side only. `solution.patch` and `test.patch` are byte-identical to
round 24 (md5 unchanged), so the round 24 validation stands: base 1792/0, new **151/0**, render target
13/13 failing on base, both apply orders clean, reverse-apply clean, flakiness 3x identical.

## Round 26 — Solution Quality PASS (2/3, 2/3) — one claim real, two false positives

Verdict PASS again. Three claims this round; I reproduced each before deciding, and only one held.

| claim | verdict | evidence |
|---|---|---|
| `transform-box` only wired through `convert_group`, so `use_node` / clip-path / text-path still use viewport origins | **FALSE** | `<use transform-box='fill-box' transform-origin='50% 50%' transform='scale(2)'>` gives FillBox and tx **-20**, not the viewport -50; `<text>` likewise gives -23.25 |
| text decoration paths built with `VectorEffect::default()` | **TRUE** | a `<text vector-effect='non-scaling-stroke' text-decoration='underline'>` produced effects `[None, NonScalingStroke]` |
| text absolute stroke bounds transform local bounds instead of reusing the flattened group's | **FALSE (pre-existing)** | the same divergence appears with **no** vector-effect at all |

### The one real bug: decorations dropped the effect

`layout.rs` builds underline / overline / line-through paths with `VectorEffect::default()`, so one
`<text>` element produced a decoration path reporting `None` next to an outline path reporting
`NonScalingStroke`. Under a scaling ancestor the underline stroke would scale while the glyph stroke
did not - visibly inconsistent within a single element.

`flatten()` already has the pattern for this: it clones each decoration path and overrides
`rendering_mode` with the text-level resolved value. Added `vector_effect` alongside it, three sites,
three lines. Effects are now `[NonScalingStroke, NonScalingStroke]`.

No bounding-box refresh is needed: decoration paths carry an identity `abs_transform`, so the effect
cannot change their cached bounds. The renderer reads `vector_effect` against the transform it is given
at draw time, which is what makes the field change actually reach the output.

### Why claim 1 was wrong

The flagged `resolve_transform` calls in `use_node.rs` say what they are for in their own comments:
*"We require an original transformation to setup 'clipPath'"*. They read the raw transform for clip-path
setup; the element's final transform still flows through `convert_group`, which is why `<use>` and
`<text>` both honour the reference box. The remaining sites are `gradientTransform` and
`patternTransform`, which the CSS `transform-box` property does not apply to at all.

I added `a_use_element_measures_against_its_own_reference_box` so this is proven coverage rather than
something a future reviewer has to re-derive - it pins -20 with the box and -50 without it.

### Why claim 3 was declined

`text.abs_stroke_bounding_box` is computed as `stroke_bounding_box.transform(abs_transform)`. Under
rotation that axis-aligned re-inflation diverges from the flattened group's aggregate - measured
93.61 wide against 67.71. But the identical divergence occurs with **no** `vector-effect` present, so it
is base usvg's text bbox behaviour, not something this feature introduced. Changing it would alter base
text semantics for every document, well outside what the description covers, for no test-visible gain.
Declined deliberately, recorded here.

### meta

One clause added so the decoration behaviour is stated rather than inferred: *"Every path from a
`<text>` carries its effect."* Paid for by two small trims (`on the element and its ancestors` -> `on it
and its ancestors`; `divided by the declared one` -> `over the declared one`). **498 / 500**.

### Tests added (2)

`a_use_element_measures_against_its_own_reference_box`, `every_path_a_text_produces_carries_the_effect`.

New tests 151 -> **153** (140 usvg + 13 render). Solution 10 files / **290 effective**.

### Validation

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | 13 / **13 failures**; usvg target compile-fails |
| order 1, + solution | 1792 / 0 PASS | **153 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **153 / 0 PASS** |

The flatten change touches text, so base was re-checked in full: 28 parser + 31 write + 2 resvg lib +
1731 integration, all green. Reverse-apply clean, flakiness 3x identical.

## Round 27 — T8 failure diagnostics (High): already satisfied, plus one residual gap closed

The cited artifact line is from a different submission (`a_document_included_twice_is_one_child`,
`classname="iwe-test"`). Checked whether the finding class applies here. For ordinary test failures it
does not - our JUnit already carries the full libtest diagnostics:

```xml
<testcase name="painted_dash_offset_follows_the_declared_length" time="0.0024915" classname="">
  <failure type="cargo test" message="failed ::painted_dash_offset_follows_the_declared_length"><![CDATA[
thread '...' panicked at crates\resvg\tests\painted_frames_a9cf3f.rs:331:5:
declaring half the real length should double the delay: 3 against 3
]]></failure>
</testcase>
```

Measured over the base-mode `new` run: **13 `<failure>` elements, 0 self-closing, 13 containing
`panicked`, 0 generic `test failed` markers**. Panic file, line, column and the assertion's actual
values all survive, because `cargo2junit` propagates libtest's captured stdout into the CDATA body.

### The residual gap the check surfaced

Checking it did expose a real hole of the same kind. In `new` mode on base, the usvg target **fails to
compile** (77 `error[E0...]`) while the resvg target still runs and emits 13 cases. Because
`grep -q '<testcase'` then succeeds, the existing whole-file fallback never fires, and the compiler
diagnostics went nowhere: the XML mentioned `error[E0` exactly **0** times against **77** in stderr. A
grader reading only `junit_new.xml` would see 13 failures and no explanation for the other 140 tests.

Added an `elif` branch to `test.sh` that appends a `cargo-build` testsuite carrying the rustc errors when
a target failed to build but other targets still produced cases:

```sh
elif grep -q 'could not compile' "$ERR_OUT" 2>/dev/null \
  && [ "$(tail -n 1 "$OUTPUT_PATH")" = "</testsuites>" ]; then
```

Both guards matter. `could not compile` is the discriminator - it appears once in a build-failure log and
**zero** times in a pure test-failure log, so a run where tests merely fail does not get a spurious
compilation entry. (A looser `^error` would have misfired: cargo prints `error: test failed, to rerun
pass...` on ordinary failures.) The `tail -n 1` guard means the append only runs when the document really
ends in `</testsuites>`, so `sed '$d'` can never eat a single-line document.

### Process note - the edit was silently reverted once

I edited `test.sh` in the worktree and ran `validate.sh` before regenerating `test.patch`. `validate.sh`
does `rm -f test.sh` and re-applies from `test.patch`, so the edit was wiped and the run validated the
old script. Caught it by grepping both the worktree copy and the patch for the new marker; both read 0.
Correct order is always **edit -> regenerate patch -> validate**, since the patch, not the worktree, is
the artifact.

### Effect on the grading report

| base-mode `new` run | before | after |
|---|---|---|
| testcases | 13 | **14** (13 render + 1 compilation) |
| `error[E0...]` lines in XML | **0** | **28**, each with file:line |
| self-closing `<failure/>` | 0 | 0 |
| generic `test failed` markers | 0 | 0 |

All six JUnit documents parse clean under `xml.etree` after the append, including the rewritten one.

### Guard verified against misfire

The risk of an appended branch is a spurious compilation entry on runs where tests merely fail. Checked
across all six clean runs (3x base + 3x new): **0 `cargo-build` entries**. It fires only on a genuine
build failure.

### Validation

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **14 cases / 14 failures** (13 render + compilation diagnostics) |
| order 1, + solution | 1792 / 0 PASS | **153 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **153 / 0 PASS** |

Reverse-apply clean on both patches, restore clean, harness exit 0. Flakiness 3x: base 1792/0, new
153/0, identical test-name sets. `solution.patch` unchanged this round - `test.sh` was the only edit.

## Round 28 — 0/6 Nova batch: fairness analysis, then a measured easing to 2/6

First real agent batch. **0 of 6 passed**, which is an automatic reject (unsolvable). But every run was a
near miss - failing 2, 8, 3, 6, 2 and 3 of 153 - so the problem sat just past the solvable edge rather
than being wildly overbuilt. Per the standing rule I diagnosed before touching anything.

### Blocker frequency across the 6 runs

| blocked | test | verdict |
|---|---|---|
| **6/6** | `a_use_element_measures_against_its_own_reference_box` | **UNFAIR - removed** |
| 4/6 | `painted_non_scaling_stroke_survives_a_singular_transform` | **under-specified - removed** |
| 3/6 | `non_invertible_transform_falls_back_to_fill_bounds` | fair - kept |
| 2/6 | `stroke_box_under_a_scaling_origin_uses_the_non_scaling_extent` | fair - kept |
| 1/6 | `transform_box_without_an_origin_changes_nothing` | **contradicts meta - removed** |
| 1/6 each | 8 others (markers, flat/point boxes, writer) | fair - kept |

Every single agent died on the same test. That is the textbook unfairness signal, and it was a test **I
added in R26** purely to refute a reviewer's claim - not one carrying any of the intended difficulty.

### Why each removal, on fairness grounds rather than to hit a number

**`a_use_element_measures_against_its_own_reference_box` (6/6).** meta describes `transform_box()` as
"an accessor on a group" and never mentions `<use>` anywhere. All six agents produced the viewport
origin (-50) where the test demanded the fill-box origin (-20). The behaviour is real and my
implementation is right, but the description never states it, so the test pinned undocumented behaviour.
The solution code stays; only the assertion goes.

**`transform_box_without_an_origin_changes_nothing` (1/6).** This one contradicted my own prose. meta
says *"an origin of `0 0` sits on the selected box's corner rather than the viewport origin"*, and an
absent `transform-origin` defaults to `0 0`. Reading meta literally, `transform-box='fill-box'` with no
origin should land on the box corner - tx **-10**, which is exactly what the agent produced. My test
demanded tx **0**. The distinction between *absent* and *explicitly `0 0`* is nowhere in the
description. Removed. The explicit-`0 0` rule is still covered by the test at reference_frames:399, so
meta's sentence keeps its assertion.

**`painted_non_scaling_stroke_survives_a_singular_transform` (4/6).** All four failed the identical
assertion with `painted 0` - they stroke locally then map, so a collapsing `matrix(1,1,1,1,0,0)` erases
the outline. "Map then stroke" is derivable from meta, but meta's *only* mention of non-invertible
transforms says bounds *fall back*, which points a reader toward bailing out rather than toward still
painting. Under-specified for the weight it carried. Removed as a deliberate difficulty reduction, not
disguised as a fairness fix.

### Kept deliberately

`non_invertible_transform_falls_back_to_fill_bounds` (3/6) is explicitly stated - *"when the absolute
transform cannot be inverted only the local bounds do"* - and is exactly the kind of stated-but-subtle
requirement that should separate agents. Same for the stroke-box/non-scaling composition (2/6) and the
marker cluster. Those stay.

### Measured, not projected

Deleting tests can only turn failures into passes, so the projection was safe - but I verified it by
re-running **every agent's own patch** against the reduced suite:

| agent | reduced suite | verdict |
|---|---|---|
| Nova_1 | 150 / 150 | **PASS** |
| Nova_5 | 150 / 150 | **PASS** |
| Nova_3 | 1 fail | fail |
| Nova_6 | 1 fail | fail |
| Nova_4 | 5 fails | fail |
| Nova_2 | 6 fails | fail |

**2 of 6 = 33% pass.** Solvable with two independent passers rather than a single fragile one, and still
under the 40% cap. Both survivors clear it on their own code, so this is demonstrated solvability, not
an estimate.

New tests 153 -> **150** (138 usvg + 12 render). Solution unchanged - no source edit this round, so the
290 effective LOC stands.

### Validation after the removals

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **13 cases / 13 failures** (12 render + compilation diagnostics) |
| order 1, + solution | 1792 / 0 PASS | **150 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **150 / 0 PASS** |

Reverse-apply clean, restore clean. Flakiness 3x: base 1792/0, new 150/0, identical test-name sets.

Order 2 first reported 101/101 with **empty** logs - the system drive hit 0 bytes mid-run and the harness
could not write. Re-ran after space freed: clean. Not a code result; recorded so the number is not
mistaken for a regression later.

### Why 33% is the floor, not a waypoint

Asked whether to ease further by dropping requirements. The measured answer is no - there is no
intermediate step available:

| candidate to drop | blocked | resulting pass rate |
|---|---|---|
| `non_invertible_transform_falls_back_to_fill_bounds` | 3/6 (Nova_2, 3, 6) | Nova_3 + Nova_6 would clear -> **4/6 = 67%**, far over the 40% cap |
| `stroke_box_under_a_scaling_origin_uses_the_non_scaling_extent` | 2/6 (Nova_2, 4) | both still fail on other tests -> **unchanged at 2/6** |
| any 1/6 test | 1 agent each | those agents fail elsewhere too -> **unchanged at 2/6** |

So the only lever that moves the number at all overshoots into too-easy-reject territory, and every other
removal costs scope and effective LOC while buying zero solvability. 2/6 = 33% is the correct landing
spot: two independent passers, each clearing all 150 on their own code, comfortably inside the band.

## Round 29 — Description Quality PASS: two over-specification rewrites

Verdict PASS with two advisory comments, both flagging implementation-centric phrasing. Both were fair
under the "behavioral, not prescriptive" rule, and both had already been confirmed as **not** required by
any test, so rewording costs nothing and removes a recipe from the prompt.

| before | after |
|---|---|
| `local stroke bounds are that region mapped back through the inverse` | `local stroke bounds describe that same outline in the element's own coordinates` |
| `A declared length and a reference box resolve into the tree rather than back out, so re-reading the writer's output reproduces the same geometry` | `The writer does not re-emit a resolved pathLength or transform-box, and re-reading its output reproduces the same geometry` |

The first dropped an inverse-mapping formula that pinned a solver to one derivation; the contract is the
same outline expressed in local coordinates, which is what the tests actually assert. The clause "when the
absolute transform cannot be inverted only the local bounds do" still carries its meaning, since
expressing an outer-space outline locally is exactly what becomes impossible.

The second replaced opaque internal framing ("resolve into the tree") with the externally visible
requirement, and now **names both attributes**, so
`writer_does_not_re_emit_resolved_declarations` traces to the prompt more directly than it did before.

meta 498 -> **493 / 500**. No code or test change; both patches byte-identical, so the round 28 validation
stands (base 1792/0, new 150/0 both orders, 2/6 agents passing).

## Round 30 — Test Fairness FAIL (1 of 151): removed the circular-convention test

Verdict FAIL on exactly one assertion, and the reviewer was right.

**`stroke_box_under_a_scaling_origin_uses_the_non_scaling_extent`** put three properties on one element:

```xml
<rect ... vector-effect='non-scaling-stroke' transform-box='stroke-box'
      transform-origin='0% 0%' transform='scale(3)'/>
```

That is genuinely **circular**. The stroke box under a non-scaling stroke depends on the element's
absolute transform; the transform is rebuilt from an origin derived from that same stroke box. The
expected `-38.6667` (116/3) is an artifact of one particular evaluation order, and meta states no
resolution rule for the cycle. Nothing in the pre-change repo disambiguates it either - the reviewer's
grep found only attribute-name recognition in `names.rs`. So the value was not discoverable, which is the
definition of unfair.

Worth noting what made it *look* fine in earlier reviews: the same test also carries a plain accessor
assertion the report separately classed as prompt-stated and fair. One unfair assertion hid inside an
otherwise reasonable test.

### Why removal, and why it costs nothing

The composition it was probing (stroke-box interacting with the non-scaling extent) is still covered
**four** ways, none of them circular:

- `stroke_box_uses_the_non_scaling_extent` - same three properties, but `transform='translate(1,1)'`. A
  translation cannot change a non-scaling stroke's extent, so the box is well defined no matter which
  order you evaluate in. This is the fair way to test the composition.
- `stroke_box_includes_the_stroke`, `fill_box_and_stroke_box_differ_when_stroked`,
  `stroke_box_without_a_stroke_matches_the_fill_box`.

Pass rate is unchanged. The two agents it blocked, Nova_2 and Nova_4, each failed **5** and **4** other
tests respectively, so neither converts. Nova_1 and Nova_5 still pass everything. **2/6 = 33%** holds -
this removal buys fairness at zero cost to difficulty, which is the ideal shape for a fairness fix.

New tests 150 -> **149** (137 usvg + 12 render). Solution untouched; 290 effective LOC stands.

### Lesson

A circular dependency between two features is a trap for the *author*, not just the solver. Composing
non-scaling-stroke with stroke-box on an element that also scales looked like the strongest possible
integration test, and it was actually the one indefensible assertion in 151. When two new features feed
each other, either break the cycle in the fixture (use a transform that cannot perturb the box, as the
surviving sibling does) or state the evaluation order in the prompt. Do not pin the number that falls out
of your own implementation.

### Validation after the removal

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **13 cases / 13 failures** (12 render + compilation diagnostics) |
| order 1, + solution | 1792 / 0 PASS | **149 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **149 / 0 PASS** |

Reverse-apply clean both patches, restore clean, harness EXIT=0. Flakiness 3x: base 1792/0, new 149/0,
identical test-name sets. Solution byte-identical - test-side change only.

## Round 31 — Verify Solution FAIL: synthetic harness row in neither test set

Verdict FAIL on `before_extras_not_skipped`. Both real numbers were already correct - baseline
**1792/1792**, new tests **149/149**. The defect was purely my own bookkeeping row.

### Root cause

The new-mode build-failure fallback in `test.sh` appended one synthetic case:

```xml
<testcase name="compilation" classname="cargo-build">
```

The platform composes test IDs as `classname.name`, so this surfaced as **`cargo-build.compilation`**.
On base source the usvg test target cannot compile (it calls the APIs the solution adds), so the row
appears in the before-run - but it can never appear in the after-run, so it is in neither `p2p` nor
`f2p`, and it is not skipped. That is exactly what the assertion forbids.

Why it survived 30 rounds: every earlier check I ran looked at *counts* (13 cases / 13 failures on base,
149/0 with the solution) and the count was right. Nothing I ran compared the before-run's test **names**
against the after-run's. The gate is about set membership, not totals.

### Fix - report the truth under real names instead of skipping

Skipping the row would have satisfied the gate while still hiding 137 tests. Instead the harness now
derives the expected test list from the test sources and emits a properly-named failing case for every
new test that did not run:

```sh
awk '/^#\[test\]/ { want = 1; next }
     want && /^fn / { n = $2; sub(/\(.*/, "", n); print n; want = 0; next }' $NEW_SOURCES | sort -u
comm -23 "$EXPECTED" "$PRESENT"
```

Each synthetic case carries `classname=""`, matching cargo2junit's convention, so its ID is the bare test
name already present in `f2p`. Extraction verified as an **exact 149-name match** against the after-run
XML. Build diagnostics moved to a testsuite-level `<system-err>` rather than a fake testcase.

| before-run new mode | old | new |
|---|---|---|
| cases | 13 | **149** |
| failures | 13 | **149** |
| names outside f2p | 1 (`cargo-build.compilation`) | **0** |

This is also a strictly better fail-to-pass shape: every one of the 149 now demonstrably fails without
the solution and passes with it. The after-run is untouched - nothing is missing, so no synthetic suite
is appended at all. `solution.patch` byte-identical; 290 effective LOC and the 2/6 = 33% pass rate stand.

### Second defect caught during the fix (near-miss)

Regenerating `test.patch` straight after a validation run produced an **89-line** patch containing only
`test.sh`. Cause: `validate.sh` ends with `git reset` + `git checkout -- .` to restore the worktree, which
**unstages** the two new test `.rs` files. `git diff --cached` then sees only whatever was re-added. I had
already overwritten the good patch with the truncated one before noticing the line count.

Rule going forward: **after any validation run, re-`git add` all three test files before regenerating
test.patch**, and gate on `grep -c '^+++ b/' test.patch` = 3 rather than trusting the command succeeded.
A patch that applies cleanly can still be missing entire files.

## Round 32 — Coverage suggestions (advisory): 2 of 3 added, 1 declined on evidence

Three advisory coverage suggestions. The binding constraint is that only **2 of 6** agents pass, so any
test both passers fail would take 33% to 0% - unsolvable, which is a reject. Every addition was therefore
gated on re-running the two passing agents' own patches against the enlarged suite.

### Added

**`writer_round_trips_a_css_sourced_effect`** - effect selected by stylesheet, then written and re-parsed,
asserting both the resolved effect and the geometry survive after the source CSS is normalized away.
Traces to two existing meta sentences (presentation attributes settle through the cascade; the writer
emits the attribute while the effect is in force).

**`marker_keyword_reference_survives_a_slice_fit`** - the third standard fitting branch. The expected box
was **derived from standard SVG semantics, not read off my implementation**: I modelled the fit
(uniform scale = max for slice, xMid/yMid centering, reference point resolved in viewBox coordinates
before the fit) and validated the model by reproducing the two values the existing
`marker_reference_keywords_precede_the_aspect_ratio_fit` already asserts for `none` and `meet`:

| fit | model predicts | existing test asserts |
|---|---|---|
| none | (10, 20, 20, 10) | (10, 20, 20, 10) |
| meet | (10, 25, 20, 5) | (10, 25, 20, 5) |
| slice | **(-10, 20, 40, 10)** | new |

Note `marker_bbox` returns the content path's own **unclipped** bbox, which is why slice extends to -10
rather than being cut at the marker viewport. Model matched on the first run.

### Declined - rendered text non-scaling stroke

Attempted twice, dropped on evidence rather than on effort.

1. *Via flattened text paths.* Their `abs_bounding_box` / `abs_stroke_bounding_box` come back in
   **local** space (fill left 5.0 for `x='5'` under `scale(4)`), so effect and plain both show a 0.5
   inflation and the test cannot distinguish them at all.
2. *Via the `Text` node's own absolute boxes.* This does reach viewport space (fill left 20.0), but
   `Text::abs_stroke_bounding_box()` inflates by 2.0 **even with the effect applied**, and its vertical
   extent comes back *inside* the fill box (fill top 37.24 vs stroke top 49.1) - pre-existing resvg
   behavior for text aggregates, independent of this feature.

Pinning either would assert behavior meta never describes, which is exactly the R30 failure. meta says
"Every path from a `<text>` carries its effect" - a statement about the flattened paths, which
`every_path_a_text_produces_carries_the_effect` already covers, with the 12 raster tests covering
non-scaling stroke rendering on paths. Declined rather than manufacture a requirement to justify a test.

### Solvability re-verified

| agent | usvg | resvg |
|---|---|---|
| Nova_1 | 139 passed / 0 failed | 12 passed / 0 failed |
| Nova_5 | 139 passed / 0 failed | 12 passed / 0 failed |

Both still clear the full enlarged suite, so **2/6 = 33% is unchanged**. Tests 149 -> **151**
(139 usvg + 12 render). Solution untouched; 290 effective LOC stands.

### Process failure in this round (self-inflicted, worth recording)

My first agent-check script did `rm -f` on the three test files *before* confirming its backup existed.
The backup `cp` had silently failed because the shell's working directory was the repo root rather than
the worktree, so the delete ran against an empty backup and destroyed the two freshly written tests.
Submission artifacts were never at risk - both patches live in the problem folder - and the tests were
recoverable, but the ordering was indefensible.

Fixed by having the script **assert every backup file is non-empty and abort before any delete**, and by
`cd`-ing explicitly inside the script instead of trusting inherited shell state. Rule: a destructive step
must verify its own undo path first, and no script may rely on the caller's working directory.

### Validation with 151 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **151 cases / 151 failures**, names identical to f2p, zero extras |
| order 1, + solution | 1792 / 0 PASS | **151 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **151 / 0 PASS** |

Reverse-apply clean both patches, restore clean, harness EXIT=0. Flakiness 3x: base 1792/0, new 151/0,
identical name sets. R31 gate re-confirmed: 0 synthetic rows, 0 non-empty classnames, before-run name set
== after-run name set (151).

## Round 33 — FALSE POSITIVE: solid-color-only raster tests never exercised paint mapping

Panel adjudicated a passing agent as a functional false positive. The diagnosis is correct and the gap
was mine.

### What the suite failed to force

A non-scaling stroke is generated in outer space, so the candidate remapped the path geometry
(`data * abs_transform`, compensating with `transform * inv(abs_transform)`) but never transformed
`paint.shader`. tiny-skia samples a shader in the coordinate space of the path handed to `stroke_path`,
so a gradient- or pattern-painted stroke gets sampled in absolute space while it is defined in
path-local space - the paint lands in the wrong place. The reference does `paint.shader.transform(transform)`.

**Every one of my 12 raster tests stroked with `stroke='black'`.** Solid color is invariant under any
shader mis-mapping, so the whole rendering block was blind to it. The defect is squarely in the feature
the task asks for, so it is in scope by nature - this is a test gap, not a scope question.

### Root cause: an undocumented requirement, not just a missing test

meta said the effect "generates the stroke in the document's outermost coordinate system ... so the
outline keeps its declared width". It described only the **outline**. Nothing said the paint must stay
put. So the requirement was never stated and never tested - the two failures are the same failure.

Fixed on both sides, which is what the FP rule demands:

- **Description:** added "Its paint renders as it would without the effect." to the rendering paragraph.
  Kept inside the 500-word cap by trimming three redundant words elsewhere. meta 493 -> **499 / 500**.
- **Test:** `painted_non_scaling_stroke_keeps_its_gradient_in_place` strokes a rect with an
  objectBoundingBox linear gradient under `scale(4)` and probes the same pixel with and without the
  effect. The assertion mirrors the new sentence exactly: the paint must look the same either way, and
  the midpoint must blend both stops rather than clamp to an end colour.

### Discrimination and solvability, measured

| agent | usvg | resvg | gradient probe |
|---|---|---|---|
| Nova_1 | 139 / 0 | **13 / 0** | passes |
| Nova_2 | 134 / 5 | 12 / 1 | fails |
| Nova_3 | 138 / 1 | 12 / 1 | fails |
| Nova_4 | 134 / 5 | 12 / 1 | fails |
| Nova_5 | 139 / 0 | 12 / **1** | **fails** |
| Nova_6 | 138 / 1 | 12 / 1 | fails |

The probe discriminates hard: **5 of 6** agents miss the shader transform, including Nova_5, which had
been a clean passer. Pass rate **2/6 -> 1/6 = 17%**.

That is still solvable and sits at a good Olympus depth, but it is one passer, so read the number
correctly: **1/6 is a pessimistic floor.** Every one of those agents solved against a prompt that never
mentioned paint. The sentence is what should move the rate back up. Documenting the requirement is
simultaneously the fairness fix and the solvability hedge.

Tests 151 -> **152** (139 usvg + 13 render). Solution byte-identical; 290 effective LOC stands.

### Lesson

A whole test block can share one blind spot. Twelve raster tests looked like broad rendering coverage,
but every one used a solid stroke, so they collectively tested exactly one thing about paint: nothing.
When a feature moves geometry between coordinate spaces, at least one test must use a **space-dependent
paint** (gradient or pattern), because solid colour cannot observe the bug. Ask of any test group: what
property do all of these share that would hide a defect?

## Round 34 — Coverage suggestions (advisory): both element-kind tests added, pattern probe declined on code evidence

Margin is tighter than R32: after the FP fix only **Nova_1** passes, so anything it fails takes 17% to 0%.
Every addition was gated on re-running it.

### Added — transform-box on other element kinds

`fill_box_measures_a_text_element` and `fill_box_measures_an_image_element`. Both assert the same rule the
group tests assert (an origin of `0 0` sits on the selected box's corner, not the viewport origin) against
element kinds the suite had never exercised, and both check the `ViewBox` default in the same test so the
contrast is explicit.

Neither hardcodes font metrics or image fitting. Each reads the element's own plain box first and derives
the expectation from it, so the test states the rule rather than a measurement:

| | expectation |
|---|---|
| `fill-box` | box corner unmoved, extent doubled |
| default `ViewBox` | corner doubled as well |

**The image test had to be rewritten.** My first version asserted `Image::abs_transform()` and got
`[20, 0, 0, 20, 15, 10]` instead of `[2, 0, 0, 2, -10, -10]`: that transform folds in the intrinsic
1x1-pixel-to-box fitting scale, so it cannot isolate transform-box at all. Switched to
`abs_bounding_box()` and added `preserveAspectRatio='none'` so the image fills its box exactly. Same rule,
no fitting arithmetic in the assertion.

### Declined — pattern-stroke probe, on direct code evidence

Not a judgement call. In `crates/resvg/src/path.rs` the fix is a single call on the already-constructed
shader:

```rust
if path.vector_effect() == usvg::VectorEffect::NonScalingStroke {
    let data = path.data().clone().transform(transform)?;
    paint.shader.transform(transform);
```

The pattern branch above it builds `tiny_skia::Pattern::new(...)` **into that same `paint.shader` field**,
as do the gradient converters. One line governs every paint-server kind. A pattern-stroke test therefore
exercises the exact line the gradient probe already exercises: any solution missing it fails both, any
solution having it passes both. **Zero additional discriminating power.**

Against that, a pattern probe costs real risk: pattern tiles are phase-sensitive under raster sampling, so
a pixel assertion is far more fragile than a gradient ramp - and flakiness is a mandatory reject gate. With
one passing agent, adding a fragile test for no discrimination is a bad trade. Declined with the code cited
rather than assumed.

### Solvability re-verified

| agent | usvg | resvg |
|---|---|---|
| Nova_1 | **141 / 0** | **13 / 0** |
| Nova_5 | 141 / 0 | 12 / 1 (gradient only) |

Nova_1 clears the enlarged suite, so **1/6 = 17% is unchanged** and both additions are free. Notably
Nova_5 passes both new element-kind tests too - its only remaining failure is still the paint mapping,
which confirms the R33 probe is the single discriminator and these two are not stacking difficulty.

Tests 152 -> **154** (141 usvg + 13 render). Solution byte-identical; 290 effective LOC stands.

### Lesson

Two suggestions, two different correct answers, both settled by evidence rather than by how reasonable
they sounded. The element-kind tests were cheap and free, so they went in. The pattern test sounded like
obvious extra coverage until I read the diff and saw one shared line - at which point "more coverage"
turned out to mean "the same assertion, more fragile". Read the implementation before accepting that a
suggested test adds coverage.

### Validation with 154 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **154 cases / 154 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **154 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **154 / 0 PASS** |

Reverse-apply clean both patches, restore clean, harness EXIT=0. Flakiness **5x** (raised from 3x because
the suite now carries a raster gradient probe): base 1792/0, new 154/0, identical name sets every run.
R31 gate re-confirmed: before-run name set == after-run name set (154), zero extras.

## Round 35 — Two more FPs at the same intersection: removed the requirement instead of probing it

Two false positives, both at singular (non-invertible) transforms crossed with the transform-origin /
transform-box machinery:

- **Nova_1** - `apply_transform_origin` rebuilds the origin by inverting the element's own transform and
  falls back to the bare transform when inversion fails, silently dropping transform-origin under
  `matrix(1 1 1 1 0 0)`.
- **Nova_2** - the transform-box subtree update is delta-based (`delta = new_abs * old_abs.invert()`); when
  the old absolute transform is singular the else-branch sets only the group's own `abs_transform` and
  never re-propagates, leaving descendants stale.

Both are real defects against the reference, which composes `translate(dx,dy) * M * translate(-dx,-dy)`
inline and recomputes top-down, so it never needs an inverse.

### Why the fix is removal, not another probe

The obvious move is to add two probes at that intersection. That is the wrong move here. The suite already
sits at **1/6**, and both probes target the exact construct that five of six agents get wrong - adding them
plausibly drives the batch to 0/6, which is an unsolvable-reject. The instruction was explicit: do not make
the task harder, take the requirement out everywhere. That is also the more honest fix, because the
requirement was never really part of the task's point - it was an unstated edge the prompt implied by
omission.

**Removed from the tests** (all three used `matrix(1,1,1,1,0,0)`):

- `non_invertible_transform_falls_back_to_fill_bounds`
- `non_invertible_transform_still_strokes_the_collapsed_geometry`
- `a_declared_length_measures_the_collapsed_stroke_space` (and its `collapsed_dashes` helper)

Grep confirms **zero** singular matrices remain in either test file.

**Removed from the description:** dropped the carve-out "when the absolute transform cannot be inverted
only the local bounds do", which was the one clause that made non-invertibility look in-scope while the
surrounding statements ("Every offset starts at that box's corner", "Changing reference box keeps the
absolute transforms and bounds of the whole subtree consistent") read unconditionally. That mismatch is
precisely what the adjudicator cited.

**Added one scoping sentence:** "You can assume every transform in play is invertible." Placed in the
opening paragraph so it governs the whole task rather than one subsystem. meta 499 -> **496 / 500** - the
removal freed more words than the sentence costs.

Net effect: a candidate that mishandles a singular transform is no longer violating anything the prompt
states, and no test can reward or punish it. The FP surface is gone rather than converted into difficulty.

### Difficulty went down, not up

Tests 154 -> **151** (138 usvg + 13 render). Removing `non_invertible_transform_falls_back_to_fill_bounds`
strictly helps agents - it had been blocking Nova_2, Nova_3 and Nova_6.

| agent | usvg | resvg | verdict |
|---|---|---|---|
| Nova_1 | **138 / 0** | **13 / 0** | passes |
| Nova_2 | 134 / 4 | 12 / 1 | fails |
| Nova_3 | **138 / 0** | 12 / 1 | fails on the gradient probe alone |

Nova_3 now clears every usvg test; the paint-mapping probe from R33 is its only remaining failure.
Solution byte-identical; 290 effective LOC stands.

### Build-state corruption during this round (measurement hazard, not a code result)

The first six-agent batch hit the 10-minute tool timeout partway through Nova_3. Killing cargo mid-build
left the shared `target/` directory inconsistent, and every reading after that point in the follow-up batch
is an artifact rather than a measurement:

| agent | reading after the kill | prior known-good reading |
|---|---|---|
| Nova_4 | resvg 4 passed / 9 failed | resvg 12 / 1 |
| Nova_5 | resvg **BUILD FAIL** | resvg 12 / 1 |
| Nova_6 | resvg **BUILD FAIL** | resvg 12 / 1 |

Nova_5 and Nova_6 had built cleanly in every previous round, and nothing changed in the render test file
between those rounds - only three usvg tests were removed. A build failure that appears without a
corresponding source change is a tooling signal, not a result.

Trustworthy readings from this round are the ones taken **before** the timeout, at the start of a fresh
batch: reference 138/0 + 13/0, Nova_1 138/0 + 13/0, Nova_2 134/4 + 12/1, Nova_3 138/0 + 12/1.

Re-measured after `cargo clean -p resvg -p usvg`. Rule: after any killed cargo run, clean the affected
crates before trusting a number - and treat an unexplained BUILD FAIL as a corrupt target dir until proven
otherwise, never as an agent result.

### Clean re-measurement (151 tests)

`cargo clean -p resvg -p usvg` then a fresh batch. Every corrupted reading returned to its prior
known-good value, confirming the target dir was the cause and no agent behaviour had changed:

| agent | usvg | render | verdict |
|---|---|---|---|
| **Nova_1** | **138 / 0** | **13 / 0** | **passes** |
| Nova_2 | 134 / 4 | 12 / 1 | fails |
| Nova_3 | 138 / 0 | 12 / 1 | gradient probe only |
| Nova_4 | 133 / 5 | 12 / 1 | markers + gradient |
| Nova_5 | 138 / 0 | 12 / 1 | gradient probe only |
| Nova_6 | 138 / 0 | 12 / 1 | gradient probe only |

**1/6 = 17%, unchanged** by the removal.

One thing to watch, stated plainly rather than buried: **three of six agents now clear every usvg test and
fail only the R33 gradient probe.** Removing the singular-transform requirement took away the other usvg
discriminator, so a single render test is carrying the pass/fail decision for half the batch. That is fine
for the band (17%, well inside 40%) and the probe is tied to an explicit meta sentence, so it is fair. But
it means the pass rate is now sensitive to one behaviour: if a fresh batch happens to contain agents that
transform the shader, the rate rises quickly. It cannot realistically breach 40% given 5 of 6 miss it, but
the distribution is thinner than the number suggests.

### Validation at 151 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **151 / 151 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **151 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **151 / 0 PASS** |

Reverse-apply clean, restore clean, EXIT=0. Flakiness 5x identical. R31 gate: before-run name set ==
after-run name set (151), zero extras. Removed tests confirmed absent from the run.

## Round 36 — FP-surface audit of the description: found and closed one more before a panel could

Asked to make sure nothing else in the description can produce an FP, i.e. that meta claims nothing the
suite does not enforce. Ran a full clause-to-test mapping, then probed the residual generalities.

### Clause-to-test mapping

Split meta into 9 paragraphs / 30 clauses and mapped each to enforcing tests. **Every clause had at least
one test.** So the naive "mentioned but untested" audit came back clean - which is exactly why the previous
three FPs got through. The real surface is narrower and nastier: **clauses whose generality exceeds their
tests.** A universally quantified sentence backed by one specific test is untested for every other case it
covers.

Three candidates carried universal or open-ended language:

| clause | wording | tested with |
|---|---|---|
| 2.3 | "**Its paint** renders as it would without the effect" | one linear gradient |
| 2.6 | "**Every** path from a `<text>` carries its effect" | one plain text (decoration + outline) |
| 4.6 | "the **whole subtree** consistent" | nested / deep / rotated groups of paths |

### Probing them, and why against Nova_1

**Only a passing agent can produce a false positive.** Nova_1 is the sole passer, so it is the only agent
that can generate one. I wrote throwaway probes (in scratch test files, deleted afterwards, never staged)
and ran each against both the reference and Nova_1, treating only a *divergence* as a finding - if the
reference behaves the same way, my probe is wrong, not the candidate.

| probe | reference | Nova_1 | verdict |
|---|---|---|---|
| pattern-painted stroke | (0,0,255) | (0,0,255) | agree - clause 2.3 safe for patterns |
| radial-gradient stroke | (3,0,252) | (3,0,252) | agree - clause 2.3 safe for radials |
| mixed subtree (text + image) | flags image wrapper | flags image wrapper | agree - **my probe was naive**, an image node legitimately carries its own fitting transform |
| **textPath paths carry the effect** | `[NonScalingStroke, NonScalingStroke]` | **`[NonScalingStroke, None]`** | **DIVERGENCE** |

Clause 2.3 is empirically closed: the shader transform is one call on `paint.shader`, so every paint-server
kind rides the same line, and Nova_1 matches the reference byte for byte on both. Clause 4.6 produced a
false alarm from my own probe, which is worth recording - a probe that fails identically on the reference
is a bug in the probe.

**Clause 2.6 was a live FP.** Nova_1 passes all 151 tests yet leaves one textPath-generated path at `None`,
directly contradicting "Every path from a `<text>` carries its effect". A panel probing textPath would have
flagged it exactly like the previous three.

### Closed by removal, per the standing instruction

Removed the sentence from meta and removed `every_path_a_text_produces_carries_the_effect` plus its
`text_effects` helper. Checked first that **no agent fails that test**, so difficulty is unchanged - this
removes an FP surface at zero cost to the band.

meta 496 -> **488 / 500**; tests 151 -> **150** (137 usvg + 13 render). Reference 137/0 + 13/0, Nova_1
137/0 + 13/0, so **1/6 = 17% holds**. Solution byte-identical.

### Lesson

"Every clause has a test" is not the FP bar. The bar is **every clause has a test for the full range of
cases the clause claims**. Universal words - every, all, never, always, whole - are where FPs live, because
one example test cannot discharge a universal claim. When auditing, list the universally quantified
sentences first and probe each one against the passing implementation specifically, since no other agent
can produce a false positive.

### Validation at 150 tests, and a cross-session build hazard

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **150 / 150 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **150 / 0 PASS** |
| order 2 (solution then test) | **1792 / 0 PASS** (3x) | **150 / 0 PASS** (3x) |

Reverse-apply clean, restore clean, R31 gate clean (before-run name set == after-run set, zero extras).

**The order-2 base run inside the harness first reported 1733 cases with exit=1.** Diagnosed rather than
retried blindly. Suite breakdown pinned it exactly:

| | usvg lib | parser | write | resvg lib | integration | total |
|---|---|---|---|---|---|---|
| good run | 0 | 28 | 31 | 2 | 1731 | 1792 |
| bad run | - | - | - | 2 | 1731 | **1733** |

The entire first cargo invocation (`-p usvg --lib --test parser --test write`) produced nothing - 0 + 28 +
31 = the missing 59. Its log contained `Blocking waiting for file lock on package cache`.

Cause is **outside this task**: other Claude sessions on this machine are running cargo concurrently and
share `~/.cargo/.package-cache`. Process inspection showed `cargo test ... --test abs-capture-time --test
ice-restart` (str0m) and `cargo test -p tabled`, plus shells referencing `e--shipd-main-Task72`. Not killed
- that is another session's work.

Re-ran in the identical state: base **1792 / 0 three times**, new **150 / 0 three times**, identical name
sets. The 1733 was lock contention, not a regression, and not flakiness in these tests - the same binary
and inputs give the same answer every time the build actually completes.

Practical note for anyone re-running this: a partial base result with **zero failures and a case count
below 1792** means a test target did not build, not that a test broke. Check the testsuite list before
concluding anything, and check whether another process holds the cargo lock.

## Round 37 — Differential sweep: 3 reported FP classes closed, 1 NEW latent surface found

Built a differential harness rather than hand-picking more probes: 214 generated documents crossing
effect x transform-box x transform-origin form x transform x pathLength/dash, dumping a canonical state
(abs transform, fill/stroke/local-stroke bounds, resolved dash, accessors) for every node. Ran it under
the reference and under Nova_1 and diffed.

**192 of 214 identical. 22 diverge, all from a single root cause:** `transform-box` set to `fill-box` or
`stroke-box` with **no `transform-origin` attribute present**.

| case | reference | Nova_1 |
|---|---|---|
| #154 fill-box, scale(3) | t=[3 0 0 3 **0 0**] | t=[3 0 0 3 **-10 -10**] |
| #168 fill-box, scale(2,5) | t=[2 0 0 5 **0 0**] | t=[2 0 0 5 **-5 -20**] |
| #301 stroke-box, scale(3) | t=[3 0 0 3 **0 0**] | t=[3 0 0 3 **-4 -8**] |

The reference ignores the reference box entirely when no origin is written; Nova_1 treats the absent
origin as `0 0` and therefore scales about the box corner.

**Nova_1 is the one matching the spec.** SVG 2 sets `transform-origin`'s initial value to `0 0` for SVG
elements, and meta already says an origin of `0 0` "sits on the selected box's corner rather than the
viewport origin". So the plain reading of the prompt plus the spec both give the corner shift. This is a
bug in the reference solution, not in the candidate.

**Why it is an FP surface either way:** the case is untested. Eleven tests use `transform-box` without an
origin, but every one of them asserts only the accessor, never the resulting transform. So both behaviours
pass the suite, and a panel probing it would have to pick a winner - which is exactly the shape of the
three FPs already filed.

Closing it cannot be done by deletion this time, which is why it is escalated rather than fixed silently:

- Stating the reference's behaviour in meta makes **Nova_1 non-compliant** - it manufactures an FP against
  the only passing agent.
- Deleting the `0 0` sentence does not help; it is tested behaviour, and the inference to the absent case
  comes from the CSS/SVG default, not from that sentence.
- The only fix that closes it is to correct the reference to the spec behaviour and add one test pinning
  it. That would keep the rate at 1/6 (Nova_1 already behaves this way, and the agents that would fail it
  already fail elsewhere) - but it means editing `solution.patch`, which has been byte-identical across
  every measurement in this submission.

Left unfixed pending a decision. Sweep harness deleted; no scratch files remain.

### R37 resolution — reference corrected, behaviour pinned

Fixed at the source in `resolve_transform_in_box` (converter.rs). The bug was structural:

```rust
if let Some(transform_origin) = transform_origin {   // absent origin -> reference box ignored entirely
```

An absent `transform-origin` skipped the whole block, so the selected reference box never applied.
Replaced with a match over both inputs, so an absent origin resolves to `0 0` as the spec requires:

| origin | reference box | resolved offset |
|---|---|---|
| given | given | box corner + resolved offset |
| given | none | length in user space |
| **absent** | **given** | **box corner** (was: nothing) |
| absent | none | early return, transform untouched |

The last row keeps the common path byte-for-byte identical, which is why the 1792 baseline is unaffected.

**Pinned** by `a_reference_box_without_an_origin_uses_its_corner`, which asserts both halves: with
`transform-box='fill-box'` the scale happens about the box corner (-10,-10), and without a reference box
it still happens about the viewport origin (0,0). meta gained one sentence so the test traces to prose:
"With no `transform-origin` the offset is `0 0`." meta 488 -> **496 / 500**.

| check | result |
|---|---|
| baseline regression | **1792 / 0**, 5 suites, no failures |
| reference suite | 138 usvg + 13 render, all pass |
| Nova_1 | **138 / 0 + 13 / 0** - still passes, rate stays **1/6 = 17%** |
| effective LOC | 290 -> **296** |

Nova_1 already implemented the correct behaviour, which is what made the divergence detectable in the
first place - the sweep was comparing a correct candidate against a subtly wrong reference.

### Process note

After the agent check, `agentcheck.sh` restores by applying the **stored** solution.patch, which silently
reverted the in-worktree fix. Caught it by grepping for the new match arm before regenerating, not by
assuming. Rule: after any agent run, verify a source fix still exists in the worktree before diffing -
the restore step reinstates the last committed patch, not your working changes.

## Round 38 — Coverage suggestions: one added free, one revealed a second FP

Both suggestions were run through a divergence probe first (27 cases: 9 cap/join combinations under
anisotropic and skewed transforms, 9 `<use>` and 9 `<symbol>` configurations), diffing the reference
against Nova_1. That turned an advisory question into a measurement.

### Cap/join under non-scaling stroke — ADDED, zero divergences

The gap was real: `stroke_box_includes_the_line_caps` and `stroke_box_includes_a_sharp_miter_join` test
the stroke-box **reference frame**, not the stroke-**generation** space. Reference and Nova_1 agreed on all
9 combinations, so the test is free.

`non_scaling_stroke_caps_and_joins_are_generated_in_the_viewport` pins three cases chosen to discriminate:

| cap / join | transform | abs stroke bounds |
|---|---|---|
| round / miter | `scale(4,1)` | (18, 3, 64, 17) |
| butt / bevel | `scale(4,1)` | (20, 3, 62, 15) |
| square / round | `scale(1,4)` | (3, 18, 19, 56) |

The first two differ only in cap and join, so the assertion cannot pass by ignoring them. Under
`scale(4,1)` the inflation is a uniform 2 on **both** axes rather than 8 horizontally, which is the whole
point: caps and joins are generated in the outer space along with the rest of the outline. Traces to the
existing meta sentence, so no new prose.

### transform-box on `<use>` — DECLINED, and it exposed a live FP

11 of 18 reference-instance cases diverged. Two distinct causes:

- **`<symbol>` (9 cases):** the wrapper group carries the transform differently (ref outer `[1 0 0 1 0 0]`
  + inner `[3 ...]`; Nova_1 outer `[3 ...]`). Every leaf transform and every bbox is identical and both
  trees are internally consistent - this is internal structure, not behaviour.
- **`<use>` with a percentage origin (2 cases):** a genuine defect. For
  `transform-box='fill-box' transform-origin='50% 50%' transform='scale(3)'`, the reference gives
  `tx=-30` - origin at the fill-box centre (15,10), `15 - 3*15 = -30`. **Nova_1 gives `-100`**, i.e. it
  resolved `50%` against the 100x100 **viewport** instead of the box. meta says "a percentage also
  resolves against its size". Nova_1 passes all 152 tests while violating that.

Adding the suggested test would have pinned it - and taken the pass rate to **0/6**, an unsolvable reject,
since Nova_1 is the only passer. So it was closed the other way, per the standing instruction: meta now
says "None of this covers a `<use>` instance." Room was made by dropping "rather than the viewport origin"
from the same sentence, which the remaining text and `a_reference_box_without_an_origin_uses_its_corner`
already carry. meta 496 -> **498 / 500**.

This is the second time a coverage suggestion has surfaced an FP rather than a coverage gap, and the
second time the right answer was to *narrow the prompt* rather than add the suggested test.

Tests 151 -> **152** (139 usvg + 13 render). Nova_1 **139/0 + 13/0**, rate holds at **1/6 = 17%**.
Solution byte-identical this round (296 effective LOC).

## Round 39 — Three suggestions: two added free, one rejected as written (it would fail the reference)

### 1. transform-box on `<use>` — REJECTED AS WRITTEN, but it exposed a wording bug of mine

The suggestion was to "confirm that transform-box does not change a `<use>` instance's transform-origin
behavior, because the prompt explicitly excludes `<use>`". **That test would fail the reference.** The
reference *does* apply the box to a `<use>`: for `transform-box='fill-box' transform-origin='50% 50%'`
it gives `tx=-30`, the fill-box centre. It never claimed `<use>` is unaffected.

The reviewer's reading was reasonable, and that is the problem - **my sentence was ambiguous.** "None of
this covers a `<use>` instance" can be read as either "out of scope" (what I meant) or "has no effect"
(what they read). Under the second reading my own reference is non-compliant, which is a fairness defect
pointing the opposite way from an FP.

Reworded as an **input assumption** in the opening paragraph, where it asserts no behaviour at all:

> You can assume every transform in play is invertible and that no `<use>` instance carries these attributes.

Nothing can now be tested against it, nothing can contradict it, and the R38 FP (Nova_1 resolving a
percentage origin against the viewport instead of the box on a `<use>`) stays out of scope. meta 498 ->
**499 / 500**.

### 2 and 3. inherit fallback, and the accessor on basic shapes — ADDED, both free

Probed 11 cases against the reference and Nova_1 first: **identical on every one.**

| case | reference and Nova_1 |
|---|---|
| `pathLength='inherit'` | dashes unchanged `[100, 100]` - same as `abc` |
| marker `refX/refY='inherit'` | falls back to the origin - same as `bogus` |
| circle / ellipse / line / polyline / polygon | all report `NonScalingStroke` |

`an_inherit_keyword_falls_back_for_the_length_and_the_marker_reference` asserts `inherit` **and** `bogus`
produce the same marker box, which is the equivalence meta actually claims ("falls back like any
unrecognised one") rather than just checking a value. This extends the `inherit` rule from the two
attributes previously covered to all four.

`the_effect_resolves_on_basic_shapes` checks the accessor across all five basic shapes, so the public
contract is no longer verified only through rect-derived paths.

Tests 152 -> **154** (141 usvg + 13 render). Nova_1 **141/0 + 13/0**, rate holds at **1/6 = 17%**.
Solution byte-identical (296 effective LOC).

### Lesson

A suggestion can be wrong in a way that still teaches you something. This one asked for a test that would
have failed the reference - but only because it read a sentence I wrote the way a reasonable person would.
Scope exclusions are safest phrased as assumptions about the **input** ("you can assume no `<use>` carries
these"), never as statements about **behaviour** ("this does not cover `<use>`"), because the second form
reads as a testable claim and invites exactly this misreading.

## Round 40 — Three suggestions, all three added free

Probed all three against the reference and Nova_1 before writing anything. **Identical on every case**, so
none of them costs pass rate.

| probe | cases | result |
|---|---|---|
| paint under anisotropic + skew + rotation | 30 | identical |
| CSS-resolved `none` through four cascade routes | 4 | identical |
| deep stroke-box over a non-scaling descendant | 6 | identical |

### Added

**`painted_non_scaling_stroke_keeps_its_gradient_under_hard_transforms`** extends the R33 probe past
uniform scale to `scale(4,1.5)`, `rotate(20) scale(3)` and `skewX(25) scale(3,1.5)`. It does **not**
hardcode probe coordinates - the earlier hand-picked pixels turned out to be transparent in 26 of 30 cases,
which would have made a test that looked thorough but compared almost nothing. Instead it scans the frame,
compares every pixel covered in **both** renderings, and asserts at least 20 shared pixels were actually
examined so the test cannot silently degrade into a no-op.

**`a_css_resolved_none_is_omitted_on_write`** covers four routes to `none` - stylesheet beating the
attribute, inline style beating the stylesheet, `!important`, and selector specificity - asserting for each
that the effect resolves to `None`, the writer omits the attribute entirely, and the reparsed tree keeps
both the resolved value and identical stroke bounds.

**`a_stroke_box_reference_holds_over_a_non_scaling_descendant`** pins the composition the suggestion
asked for: under `scale(4,1)` the leaf keeps `t=[4 0 0 1 8 3]`, fill bounds `(28, 8, 60, 10)` and stroke
bounds `(28, 6, 62, 12)` - inflated by a uniform 2 despite the 4x horizontal scale, which is the
non-scaling extent feeding the reference box. It then walks the subtree under three transforms and asserts
every intermediate group carries the leaf's absolute transform.

**Deliberately not circular.** The group carrying `transform-box='stroke-box'` uses `translate(2,3)`. A
translation cannot change a non-scaling stroke's extent, so the reference box does not depend on the
transform being rebuilt from it. Putting a scale there instead is exactly the circular construct removed
in R30 as unfair, and it would have come straight back under a new name.

Tests 154 -> **157** (143 usvg + 14 render). Nova_1 **143/0 + 14/0**, rate holds at **1/6 = 17%**.
Solution byte-identical (296 effective LOC).

### R40 follow-up — the new paint test passed on base, same trap as R33

Validation caught it: `o1_new` came back **157 cases / 156 failures**, and the one passing on base source
was `painted_non_scaling_stroke_keeps_its_gradient_under_hard_transforms`.

Identical cause to the R33 first attempt. On base the effect is ignored entirely, so the with-effect and
without-effect renderings are the same image, and a test that only asks "does the paint match?" passes
trivially. It would have been a pass-to-pass test contributing nothing to f2p.

Fixed the same way: assert first that the effect actually **narrows** the outline, by counting covered
pixels in each rendering and requiring strictly fewer with the effect. Base cannot satisfy that, because
base paints the two identically.

Worth recording as a pattern rather than a one-off: **any test whose assertion is "A equals B" where the
effect is what distinguishes A from B will pass on base**, since base collapses A and B together. Such a
test needs a second assertion proving the feature is switched on at all. That is now twice in this
submission - both times on a paint-comparison test, both times caught only by reading the base-source
failure count rather than the with-solution result.

## Round 41 — Verify Solution FAIL: already fixed before the report arrived

Verdict FAIL on `before_f2p_unexpectedly_passing`, naming
`painted_non_scaling_stroke_keeps_its_gradient_under_hard_transforms` as passing without the solution.

**This is the R40 follow-up defect, and it was already fixed.** The report ran against the previous
test.patch. My own validation had caught the same thing one round earlier - `o1_new` came back 157 cases
/ 156 failures - and the narrowing assertion went in before this verdict was issued.

Everything else in the report is confirmation the submission is sound: baseline **1792/1792 passed**, new
tests **157/157 passed**, and the f2p list contains all 157 names with no extras.

Current test.patch, validated:

| | base source | with solution |
|---|---|---|
| baseline | 1792 / 0 PASS | 1792 / 0 PASS |
| new tests | **157 cases / 157 failures** | **157 / 0 PASS** |

`passes on BASE` is now empty. The narrowing assertion appears twice in test.patch - once in each of the
two paint-comparison tests, which is exactly the pattern recorded in R40: an "A equals B" assertion where
the effect is what separates A from B always passes on base, and needs a companion assertion proving the
feature is switched on.

Both paint tests now lead with that companion assertion, so the class of defect is closed rather than
patched case by case.

### Final validation at 157 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **157 / 157 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **157 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **157 / 0 PASS** |

Reverse-apply clean both patches, restore clean, harness EXIT=0. Flakiness **5x**: base 1792/0, new 157/0,
identical name sets every run. R31 gate: before-run name set == after-run name set (157), zero extras.
Nova_1 **143/0 + 14/0**, rate **1/6 = 17%**.

## Round 42 — Description Quality PASS: scope note softened

One advisory comment: the scope sentence read as solver-facing bookkeeping rather than a requirement.
Fair, and the suggested phrasing is better.

| before | after |
|---|---|
| You can assume every transform in play is invertible and that no `<use>` instance carries these attributes. | You can ignore non-invertible transforms and `<use>` instances for this change. |

meta 499 -> **493 / 500**.

**The rewrite had to preserve two hard-won properties, and does:**

1. *It still removes both requirements.* Non-invertible transforms and `<use>` are the two FP classes
   closed in R35 and R38. If either drifted back into scope, a passing agent that mishandles them becomes
   a false positive again. "You can ignore X" grants the same latitude as "you can assume not-X".
2. *It stays phrased as permission, not behaviour.* This is the R39 lesson. "None of this covers a `<use>`
   instance" was ambiguous - a reviewer read it as "transform-box has no effect on `<use>`", under which my
   own reference is non-compliant. "You can ignore" is an instruction to the solver and cannot be read as
   a behavioural claim, so no test can be written against it in either direction.

Verified nothing in the suite contradicts the exclusion: zero singular matrices, zero `<use>` elements,
zero `non_invertible` tests in test.patch. Prose-only change - both patches untouched, so the R41
validation stands (base 1792/0, new 157/157 on base source and 157/0 with the solution, flakiness 5x).

## Round 43 — Fresh 10-run batch: 0/10, one test carrying all the difficulty

New platform batch (`agent-runs (1).zip`, 10 Nova runs) parsed from each run's own `junit-new.xml` and
`eval-result.json`.

| | |
|---|---|
| verdict, all ten | `FAIL_MISSED_REQUIREMENT` |
| baseline | 1792/1792 passed in every run |
| new tests | 157 executed in every run |
| **passers** | **0/10 = 0%** |

**Nine of ten failed exactly one test and nothing else:**
`a_reference_box_without_an_origin_uses_its_corner`. Nova_7 was the only run with other failures (that one
plus five marker tests).

The graders did not find the problem unfair - every run reported `description_clear: True`,
`tests_deterministic: True`, `difficulty: challenging`, with notes like *"The prompt precisely states the
sole failed default-origin behavior"* and *"an explicitly documented default-origin rule"*. So this is a
fair requirement that agents simply miss, not a spec gap.

### The cliff

| suite | outcome |
|---|---|
| as-is | **0/10 = 0%** -> reject, unsolvable |
| remove that one test | **9/10 = 90%** -> reject, too easy |

That single test carries **all** of the difficulty. Removing it does not reduce the problem, it deletes
it - nothing else in the suite discriminates for this agent pool. So "make it easier by removing
requirements" had no safe landing here; removal overshoots as badly as keeping it undershoots.

### What was changed instead: the rule was made non-compositional

The requirement stayed (so no FP surface opens). What changed is that the rule no longer has to be
assembled from two sentences:

| before | after |
|---|---|
| ...so an origin of `0 0` sits on the selected box's corner. **With no `transform-origin` the offset is `0 0`.** | ...so an origin of `0 0` sits on the selected box's corner. **A missing `transform-origin` is `0 0`, so it too sits on that corner.** |

Previously an agent had to hold two facts and derive the consequence: `0 0` lands on the box corner, and
an absent origin means `0 0`, therefore an absent origin transforms about the corner. Every failing run
implemented the derivation's opposite - scaling about the viewport origin. The new sentence states the
consequence outright, so nothing has to be inferred.

meta 493 -> **498 / 500**. Test unchanged, solution unchanged, both patches byte-identical - the rule is
still enforced exactly as before, so no false-positive surface is opened by this edit.

**Honest limit:** whether this moves the rate off 0% cannot be verified from here. It removes the
inference step that all nine failures tripped on, but only a fresh platform batch can measure the result.

## Round 44 — Three reviewer issues: one real FP, two defects in my own reference

Probed all three against the reference and five runs of the new batch before changing anything. The
results split them cleanly.

| probe | reference | Nova_1/3/5/7/9 |
|---|---|---|
| `<text>` + non-scaling-stroke | `[NonScalingStroke]` | **`[None]` - all five** |
| nested `<svg>` + transform-box (clipped) | (30, 20, 20, 20) | (30, 20, 20, 20) - all five |
| nested `<svg>` + transform-box (overflow visible) | (30, 20, 20, 20) | (30, 20, 20, 20) - all five |

### S1 x2 (nested `<svg>`) - a defect in my reference only, now fixed

The reviewer was right about the mechanism. `convert_group`'s transform-box post-pass did:

```rust
g.transform = node.resolve_transform_in_box(AId::Transform, state, Some(reference));
```

For an ordinary group `g.transform` *is* the element's own transform, so replacing it is harmless. But
`use_node.rs` installs a **composed** transform for a nested `<svg>` - x/y placement plus viewBox fit -
and the element usually has no `transform` attribute at all, so the rebuild wrote identity over it. The
nested viewport collapsed: content landed near (1,1) instead of (30,20) and the clipped variant was cut
away entirely.

Fixed by guarding on the transform actually being the element's own:

```rust
if transform_box != TransformBox::ViewBox && g.transform == transform {
```

Verified across five configurations - plain, fill-box, stroke-box, overflow-visible, overflow-visible +
fill-box - all now give (30, 20, 20, 20), matching the no-transform-box baseline.

**No FP surface here.** All five probed agents already produced correct nested-viewport geometry; only my
reference had the bug. Added `a_reference_box_leaves_a_nested_viewport_in_place` as a regression guard -
free, since agents pass it (Nova_1 143/1, Nova_7 138/6, neither failing the new test).

### T3/T4 (`<text>` + the effect) - a genuine FP, closed by scoping

The reviewer is correct and the run they cite matches my own probe: **every agent leaves text-flattened
paths at `None`**, and nothing in the suite catches it, while meta's general promise ("the outline keeps
its declared width however they scale, rotate or skew it") covers a stroked `<text>`.

I did not add the suggested test. All five probed agents fail that behaviour, so pinning it would hold the
batch at **0%** on top of the existing default-origin failure - the task is already unsolvable and the
instruction is to make it easier. Closed the surface the other way instead, by scoping the claim:

> You can ignore non-invertible transforms, `<use>` instances and **the effect on `<text>`** for this change.

Deliberately narrow - "the effect on `<text>`", not `<text>` wholesale - because `fill_box_measures_a_text_element`
and the `text_path_offset_*` family stay in scope and would contradict a blanket exclusion. Both verified
still present.

meta 498 -> **498 / 500** (extended the ignore clause, trimmed "the selected box's corner" to "that corner"
and one clause in the cascade sentence to stay under the cap).

### Note

This is the third time a removed-then-missed behaviour has been text-related. R36 removed the text-effect
test because Nova_1 diverged on `textPath`; that removal is what opened this surface. The lesson is that
deleting a test to dodge one divergent case leaves the whole surface unguarded - the exclusion has to go
into the prompt at the same time, which is what has now been done.

## Round 45 — Reviewer's decided verdict: all three issues fixed in the artifacts

`solution.patch` was restored by the user (md5 81ac3d23, 799 lines, 10 files, 296 LOC). It already
propagates the effect through `text/flatten.rs`, matching the reviewer's note that the reference resolves
vector-effect on Text.

### S1 x2 - nested `<svg>` viewport mapping (both call sites)

Root cause confirmed exactly as reported. `convert_group`'s transform-box post-pass did:

```rust
g.transform = node.resolve_transform_in_box(AId::Transform, state, Some(reference));
```

For an ordinary group `g.transform` *is* the element's own transform, so replacing it is harmless. But
`use_node::convert_children` installs a **composed** transform - x/y placement plus viewBox fit - at both
call sites (line 204 clipped, line 209 overflow-visible), and a nested `<svg>` usually has no `transform`
attribute, so the rebuild wrote identity over the viewport mapping.

Fixed by requiring the group's transform to actually be the element's own before correcting it:

```rust
if transform_box != TransformBox::ViewBox && g.transform == transform {
```

Both branches are covered by one regression test, `a_reference_box_leaves_a_nested_viewport_in_place`,
now including **the reviewer's exact non-zero-viewBox fixture**:

| fixture | cases asserted |
|---|---|
| `viewBox='0 0 8 8'`, rect (1,1,2,2) | plain, fill-box, stroke-box, overflow-visible, overflow-visible+fill-box -> all (30, 20, 20, 20) |
| `viewBox='5 5 8 8'`, rect (6,6,4,4) | plain, fill-box, overflow-visible+fill-box -> all (30, 20, 40, 40) |

Every transform-box variant now matches its no-transform-box baseline, which is the invariant the reviewer
asked for. Baseline still 1792/0.

### T3/T4 - stroked text carrying the effect

Added `a_stroked_text_carries_the_effect_into_its_flattened_paths`: a scaled, stroked `<text>` with an
underline decoration, asserting **every** flattened path resolves to `NonScalingStroke`, and that without
the attribute every flattened path resolves to `None`. Uses the repository's offline Noto fixture through
the existing `text_options()` helper, so no system-font dependency.

The `<text>`-effect exclusion added to meta last round was **removed** - with the behaviour now tested,
leaving the exclusion in would have meta telling solvers to ignore something the suite enforces. meta 498
-> **494 / 500**.

### Solvability impact, stated plainly

The text test fails **every** agent measured (Nova_1 goes from 1 failure to 2; Nova_7 from 6 to 7). The
batch was already 0/10 on the default-origin test, so this does not change the verdict - but it adds a
second universal blocker. Closing the FP and easing the batch now pull in opposite directions, and this
round chose the FP fix because the reviewer's finding decided the verdict.

Tests 158 -> **159** (145 usvg + 14 render). Solution 296 effective LOC across 10 files.

### Validation at 159 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **159 / 159 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **159 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **159 / 0 PASS** |

Reverse-apply clean both patches, restore clean, EXIT=0. Flakiness 5x identical. R31 gate: before-run name
set == after-run set (159), zero extras.

### Tooling hardened after the patch-corruption incident

The generator now ABORTS rather than warning, on any of: source-file count != 10, a test file inside
solution.patch, the S1 guard missing from solution.patch, test.patch not exactly 3 files, `100755` absent,
or the two patches coming out identical. That last check is the one that would have caught the corruption
directly - the corrupt solution.patch was byte-identical to test.patch.

`agentcheck3.sh` now restores the solution **and** the guard after a run and prints a confirmation, which
is the step my earlier rewrite dropped and the reason the working tree silently lost the solution.

Root cause worth keeping: I had written the guard check as a *diagnostic* (`echo "guard present: 0"`)
rather than a *gate*. It printed the failure and the script carried on regardless. A check that does not
stop the pipeline is not a check.

## Round 46 — Solvability: both blockers were undocumented, now both are stated

Asked to make the problem solvable. Investigated why agents fail rather than reaching for deletion, and
found that **neither blocking behaviour was actually written down**.

### The 0/10 batch does not measure the current artifact

| | the batch ran | now |
|---|---|---|
| tests | **157** | 159 |
| `a_stroked_text_carries_the_effect_into_its_flattened_paths` | **did not exist** | present |
| meta on text carrying the effect | **no mention at all** (removed in R36) | stated |
| meta on the default origin | "With no `transform-origin` the offset is `0 0`." | "A missing `transform-origin` is `0 0`, so it too sits on that corner." |

So every one of the ten runs failed on the default-origin rule alone, and against the *pre-clarification*
wording that required composing two sentences to reach the consequence. The text test post-dates the batch
entirely and cannot have contributed to that result.

### Both requirements were unfair as well as hard

`grep '<text>' meta.md` returned **zero** before this round. The text test was enforcing a requirement the
prompt never stated - which is a fairness defect in its own right and the obvious reason every agent left
the constructor at `None`. Fixing it serves both goals at once: the test now traces to prose, and agents
are told the thing they were being scored on.

Added "Every path from a `<text>` carries its effect." Room came from tightening the opening line
("the keyword forms of a marker's reference point" -> "a marker's reference-point keywords"). meta 494 ->
**498 / 500**.

### The gap an agent has to close is small

| blocking behaviour | reference cost |
|---|---|
| default origin resolving to the box corner | **1 line** (`(None, Some(reference)) => (reference.x(), reference.y())`) |
| effect propagation through text flattening | **9 lines** in `text/flatten.rs` |

Ten lines total. Eight of the ten agents were already passing 156 of 157 tests, including the cascade,
marker, pathLength and bounds work. The failures were not capability limits - they were two behaviours
nobody was told to implement.

### Honest limit

Solvability is measured by a platform batch and cannot be established from here. What can be said is that
the current artifact has never been scored: both blockers are now explicit, both are small, and the prior
0/10 was produced by a different prompt and a smaller suite. If a fresh batch still returns 0/10 with both
rules stated plainly, the requirements are genuinely beyond the pool and the remaining move is to drop
both tests, which lands at 8/10 = 80% - solvable but too easy, and needing re-hardening elsewhere.

Patches unchanged this round (meta is not part of either patch); validation at 159 stands - base 1792/0,
new 159/159 on base source, 159/0 with the solution, both apply orders, EXIT=0.

### R46 follow-up — the default-origin rule now names the wrong answer

The graders recorded the identical failure mode across runs:

> "A fill-box transform without transform-origin incorrectly **scales about the viewport origin** instead of
> the selected box corner." (Nova_1, and Nova_3 verbatim for rotate/scale)

Every agent made the same substitution, so the rule now rules that answer out by name:

> A missing `transform-origin` is `0 0`, so it too sits on that corner, **not the viewport origin**.

Naming the specific wrong answer is a stronger disambiguator than restating the right one, because the
error is a default-behaviour pull rather than a misreading. Room came from three trims ("accessor on a
path" -> "accessor"; "fixing the point there" -> "fixed there"; "the absolute transforms and bounds of the
whole subtree" -> "the whole subtree's absolute transforms and bounds"). meta 498 -> **495 / 500**.

### Confidence, split by blocker

| blocker | before | now | expectation |
|---|---|---|---|
| effect through text flattening | **absent from meta entirely** | stated | **high** - agents could not have known; 9 lines |
| default origin at the box corner | required composing two sentences | stated, with the wrong answer named | **moderate** - graders judged even the old wording "precise", yet 9/10 still defaulted to the viewport origin, so this is a default-behaviour pull, not just a reading problem |

The pass condition needs **both** to land in the *same* run. The text fix is the one I would bet on; the
default-origin fix is the one that decides whether the batch clears zero.

## Round 47 — Coverage suggestion: CSS-sourced effect on text, added free

`a_css_sourced_effect_reaches_every_text_path` covers four cascade routes into a scaled, stroked `<text>`
and checks every flattened outline/decoration path:

| route | expected |
|---|---|
| stylesheet `text { vector-effect: non-scaling-stroke }` | all paths `NonScalingStroke` |
| inline `style='vector-effect:non-scaling-stroke'` | all paths `NonScalingStroke` |
| inline style beating a stylesheet `none` | all paths `NonScalingStroke` |
| stylesheet `none !important` over the attribute | all paths `None` |

Traces to two existing meta sentences with no new prose: presentation attributes settle through the usual
cascade, and every path from a `<text>` carries its effect. The composition of those two was the gap.

**Costs no difficulty.** Nova_1 fails it, but for the *same* root cause it already fails
`a_stroked_text_carries_the_effect_into_its_flattened_paths` - it propagates nothing into flattened text at
all. So this is not a second capability requirement: any agent that fixes flattening passes both. Nova_1
goes 2 -> 3 failures while the number of distinct blocking behaviours stays at **two** (default origin,
text propagation).

It does add real discriminating value: it catches an implementation that reads the raw `vector-effect`
attribute inside flattening rather than the value already resolved through the cascade. That shape would
pass the attribute-only test and fail this one.

Tests 159 -> **160** (146 usvg + 14 render). Solution byte-identical.

### Validation at 160 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **160 / 160 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **160 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **160 / 0 PASS** |

Reverse-apply clean both patches, restore clean, EXIT=0. Flakiness 5x identical. R31 gate: before-run name
set == after-run set (160), zero extras. Generated behind the abort-gates (10 source files, guard present,
no test files in solution.patch, 3 files in test.patch, patches non-identical, no scratch leak).

## Round 48 — Four findings: three real bugs in the reference, one coverage gap

### S1 - local stroke bounds were the inverse of an AABB, not the outline

The sharpest finding of the whole review. `calculate_non_scaling_stroke_bboxes` did:

```rust
let abs = Path::calculate_stroke_bbox(stroke, &mapped)?;      // an axis-aligned Rect
let local = abs_transform.invert().and_then(|ts| abs.transform(ts));  // inverse-transform the RECT
```

Inverse-transforming an axis-aligned rectangle cannot recover tight bounds under rotation or skew - it
returns the AABB of the rotated rectangle. meta promises "local stroke bounds describe that same outline in
the element's own coordinates", and this described a box around it instead.

Fixed by keeping the stroked **outline** and mapping that back before bounding:

```rust
let stroked = mapped.stroke(&tiny_stroke, 1.0)?;
let abs = stroked.compute_tight_bounds()?;
let local = abs_transform.invert()
    .and_then(|ts| stroked.clone().transform(ts))
    .and_then(|v| v.compute_tight_bounds())
```

| transform | before | after |
|---|---|---|
| `rotate(45)` | ~(-3, -3, 12, 12) | **(0, 0, 6, 6)** |
| `rotate(30)` | overestimated | **(0, 0, 6, 6)** |

The reviewer's predicted values were exact. Pinned by
`non_scaling_local_bounds_follow_the_outline_under_rotation`, which also checks a pure translation so the
test cannot pass by ignoring the transform entirely.

### S1 x2 - COLR and SVG colour-font glyphs bypassed propagation

Both branches of `flatten.rs` insert a **prebuilt** subtree - `tree.root` for COLR, the cached `node` for
SVG glyphs - and neither passes through `push_outline_paths`, so the new propagation never touched them.
Every path under a colour-font glyph kept `VectorEffect::None`, contradicting "Every path from a `<text>`
carries its effect".

Fixed with a recursive `apply_vector_effect(&mut Group, VectorEffect)` applied to each subtree before
insertion. Verified against the repository's own fixture fonts:

| font | paths | now NonScalingStroke |
|---|---|---|
| Twitter Color Emoji (SVG glyphs) | 5 | **5** |
| Noto Znamenny Musical Notation (COLR) | 6 | **6** |

Pinned by `a_colour_font_glyph_carries_the_text_effect`, using those same offline fonts.

### T3/T4 - pattern stroke paint

Added `painted_non_scaling_stroke_keeps_its_pattern_phase` over three transforms, scanning for pixels
covered by both renderings and requiring matching colour, plus the narrowing assertion so it fails on base.

I had **declined this in R34** on the argument that `paint.shader.transform()` is one call covering every
shader kind, so a pattern test could not discriminate. That reasoning was about *my* reference, not about
the space of wrong implementations - an agent can compensate gradients specifically and leave the Pattern
shader alone, which is exactly the shape the reviewer describes. The earlier decline was wrong for the
right-sounding reason.

Tests 160 -> **163** (148 usvg + 15 render). Baseline 1792/0. Effective LOC 296 -> see validation below.

### R48 solvability impact — measured, not assumed

Ran Nova_1 and Nova_3 against the enlarged suite to see which of the three new tests actually cost
anything. Both returned **144 passed / 4 failed**, and the identity of the four is the whole answer:

| new test | agents | effect on solvability |
|---|---|---|
| `non_scaling_local_bounds_follow_the_outline_under_rotation` | **pass** | **none** - agents already inverse-transformed the outline correctly. My reference was the *only* implementation with the AABB bug. |
| `painted_non_scaling_stroke_keeps_its_pattern_phase` | pass | **none** |
| `a_colour_font_glyph_carries_the_text_effect` | **fail** | **new, third blocker** |

So two of the three fixes cost nothing, and the S1 rotation finding turned out to be a defect purely in my
own reference - fixing it made the artifact more correct without moving the bar for solvers at all.

**The colour-font test is a genuinely distinct requirement**, not a restatement of text propagation. An
agent that correctly wires `push_outline_paths` still misses the COLR and SVG glyph subtrees, because those
are prebuilt trees inserted whole. That is precisely the bug my own reference carried until this review -
strong evidence the sub-requirement is subtle rather than obvious.

Blocking behaviours: **2 -> 3**

| # | behaviour | reference cost |
|---|---|---|
| 1 | default origin resolves to the box corner | 1 line |
| 2 | effect through ordinary text flattening | 9 lines |
| 3 | effect through COLR / SVG glyph subtrees | recursive helper, ~10 lines |

All three are covered by meta - #3 by the word "Every" in "Every path from a `<text>` carries its effect".
Documented, but the hardest of the three to notice.

**The lever, if solvability wins:** drop `a_colour_font_glyph_carries_the_text_effect` and narrow the meta
promise so colour-font glyphs are not claimed. That returns the count to 2 blockers, at the cost of
reopening the exact FP the reviewer filed as High/S1. Not taken unilaterally - it trades a filed finding
for a solvability margin, which is the author's call, not mine.

### Validation at 163 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **163 / 163 failures** |
| order 1, + solution | 1792 / 0 PASS | **163 / 0 PASS** |
| order 2 | 1792 / 0 PASS | **163 / 0 PASS** |

Reverse-apply clean, EXIT=0, nothing passes on base. Generated behind gates that now also assert all three
R48 fixes are present in solution.patch.

## Round 49 — Test Fairness FAIL (2 of 165): tuned raster thresholds removed

Verdict FAIL on exactly two assertions, both mine, and the criticism is correct.

Both paint tests ended with a guard I added to stop them degrading into no-ops:

```rust
assert!(compared >= 20, "{} covered only {} shared pixels", transform, compared);
```

**20 is a number I picked.** Nothing in the prompt, the repo, or SVG semantics implies it, and it is
orthogonal to the property the test exists to check - a conforming renderer with slightly different
antialiasing could satisfy every paint-placement assertion and fail only that count. That is the textbook
shape of an unfair assertion: an author-tuned value masquerading as a requirement.

Replaced in both tests with an existence check that asserts the fixture is valid rather than pinning a
magnitude:

```rust
assert!(compared > 0, "{} painted no outline that the ordinary stroke also covers", transform);
```

This keeps the anti-vacuity protection - the reason the guard existed - without asserting *how much*
overlap a renderer must produce. "Some pixel is covered by both strokes" follows from the narrow outline
lying inside the wide one; "at least twenty are" does not follow from anything.

The reviewer explicitly classed the surrounding coverage and colour assertions as fair
(`painted_non_scaling_stroke_keeps_its_gradient_under_hard_transforms - coverage/color assertions`,
`painted_non_scaling_stroke_keeps_its_pattern_phase - coverage/color assertions`), so nothing else in
either test changed and their discriminating power is untouched: both still fail on base via the narrowing
assertion, and both still catch a moved-paint implementation via the colour comparison.

The patch generator now also aborts if `compared >= 20` ever reappears in test.patch.

### Lesson

I introduced this guard in R40 for a real reason - the earlier version compared almost nothing because my
hand-picked probe pixels were transparent in 26 of 30 cases. The fix for a vacuous test is to assert that
the comparison *happened*, not to assert a quantity of comparisons. A threshold chosen to be "comfortably
above what I observed" is a tuned constant, and tuned constants are unfair by construction because nobody
else can derive them.

Tests unchanged in count: **163** (148 usvg + 15 render). Solution byte-identical to R48.

### Validation at 163 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **163 / 163 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **163 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **163 / 0 PASS** |

Reverse-apply clean both patches, restore clean, EXIT=0. Flakiness 5x identical. R31 gate: before-run name
set == after-run set (163), zero extras.

## Round 50 — Alignment WARNING: one real gap documented, one dismissed with arithmetic

Two under-specifications raised. They needed different answers.

### 1. Writer omission of *ignored* declarations — REAL GAP, fixed

meta promised only that the writer "does not re-emit a **resolved** `pathLength` or `transform-box`". But
two tests assert omission of an **invalid** one:

```rust
let tree = big(&dashed_square("pathLength='abc'"));
assert!(!out.contains("pathLength"), ...);
```

`an_ignored_declared_length_round_trips_unchanged` and `an_ignored_reference_box_round_trips_unchanged`
were enforcing behaviour the prompt never stated - the same undocumented-requirement shape that produced
the earlier false positives. Fixed by widening the sentence to cover both cases:

> The writer does not re-emit a `pathLength` or `transform-box`, **resolved or ignored**, and re-reading
> its output reproduces the same geometry.

meta 495 -> **497 / 500**.

### 2. Percentage dash reference length — NOT a risk, no change

The reviewer noted the viewport reference length for a percentage dash distance is "implied but not
numerically specified". Checked whether any test can actually discriminate, and none can:

`percentage_dash_distances_resolve_before_the_declared_length` uses a **1000 x 1000** viewport.

| reading of "the viewport" | value | 10% |
|---|---|---|
| width | 1000 | 100 |
| height | 1000 | 100 |
| normalised diagonal `sqrt((w^2+h^2)/2)` | 1000 | 100 |

All three coincide on a square viewport, and 100.0 is exactly what the test asserts. No implementation
choice among the standard readings changes the outcome, so the ambiguity is unreachable.

**Deliberately did not add "diagonal" to the prose.** The SVG rule is the *normalised* diagonal
`sqrt((w^2+h^2)/2)`, not `sqrt(w^2+h^2)`; writing "the viewport diagonal" would have been more wrong than
saying nothing, and would have introduced an inaccuracy to close a gap that no test can reach. Percentage
resolution against the viewport is standard external semantics, which the fairness bar accepts.

Patches untouched - meta is not part of either - so the R49 validation stands: base 1792/0, new 163/163 on
base source, 163/0 with the solution in both apply orders, flakiness 5x identical.

## Round 51 — Maximum safe removal: the text-effect requirement is gone from both sides

Asked to make the problem easier by removing requirements, keep it solvable, and admit no FPs.

### What was removed, and why this one

Three blocking behaviours existed. The text effect accounted for **two** of them (ordinary flattening and
COLR/SVG glyph subtrees) and every agent failed it, so it was the largest safe cut available:

| removed | from |
|---|---|
| `a_stroked_text_carries_the_effect_into_its_flattened_paths` | test.patch |
| `a_css_sourced_effect_reaches_every_text_path` | test.patch |
| `a_colour_font_glyph_carries_the_text_effect` | test.patch |
| "Every path from a `<text>` carries its effect." | meta.md |

Removed from **both** sides simultaneously, which is what makes it FP-safe by construction: nothing is
claimed and nothing is tested, so no implementation can pass while violating a stated requirement. The
exclusion is stated explicitly rather than left as silence, because the general non-scaling-stroke promise
would otherwise still imply text:

> You can ignore non-invertible transforms, `<use>` instances and **the effect on `<text>`** for this change.

Phrased as permission about the input, never as a behavioural claim - the R39 lesson.

### Audit after removal

| check | result |
|---|---|
| tests asserting the text effect | **0** |
| meta claims about the text effect | **0** |
| explicit exclusion present | **1** |
| surviving text tests (transform-box on text, pathLength on textPath) | **8**, all still in scope |

The exclusion is deliberately narrow - "the effect on `<text>`", not `<text>` wholesale - so
`fill_box_measures_a_text_element` and the seven `text_path_offset_*` tests remain both tested and
documented. A blanket exclusion would have contradicted them.

The reference still propagates the effect through text, including colour-font subtrees. That code is now
untested rather than wrong, which is the correct direction: the reference stays complete while the task
stops demanding it.

### Solvability: one blocker left, and why local measurement cannot settle it

Measured every available agent against the reduced suite:

| agent | result |
|---|---|
| Nova_1, Nova_2, Nova_4, Nova_5 | **144 passed / 1 failed** |
| failing test, all of them | `a_reference_box_without_an_origin_uses_its_corner` |

Exactly one blocker remains, down from three, and it is a **one-line** behaviour in the reference.

**Local measurement cannot validate the fix for it.** Those agent patches are frozen against the *old*
prompt, which required composing two sentences to reach the rule. The current prompt states the
consequence outright and names the exact wrong answer every one of them produced:

> A missing `transform-origin` is `0 0`, so it too sits on that corner, **not the viewport origin**.

A frozen patch cannot benefit from a prompt change, so replaying these agents will report 0/10 no matter
how clear the wording becomes. Only a fresh batch can measure it.

**Removing that test too would guarantee solvability at roughly 8/10 = 80%** - Nova_7 would still fail on
markers and one run on nested-viewport stroke space - which rejects as too easy. That is the whole
remaining trade, and it is the same fork already decided in R43 in favour of clarifying rather than
deleting, so it was not reopened unilaterally.

Tests 163 -> **160** (145 usvg + 15 render). Solution byte-identical; still 318 effective LOC across 10
files. meta 497 -> **493 / 500**.

### Validation at 160 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **160 / 160 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **160 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **160 / 0 PASS** |

Reverse-apply clean both patches, restore clean, EXIT=0. Flakiness 5x identical. R31 gate: before-run name
set == after-run set (160), zero extras.

## Round 52 — Task Quality FAIL (criterion 04): the text exclusion over-reached

7 of 8 criteria passed. The single failure is real and is a wording defect I introduced one round earlier.

### The contradiction

R51 removed the vector-effect-on-text requirement and wrote the exclusion as:

> You can ignore non-invertible transforms, `<use>` instances and **the effect on `<text>`** for this change.

Throughout meta, "the effect" means `vector-effect` - but every one of those usages sits inside the
vector-effect paragraph, where the referent is obvious. The exclusion lives in **paragraph 1**, far from
that context, so it reads as excluding `<text>` broadly. Under that reading a solver could skip
`transform-box` on text and still fail `fill_box_measures_a_text_element`, which is exactly the
stated-scope vs hidden-test mismatch the criterion forbids.

The reviewer's reading was the reasonable one. A pronoun that resolves correctly in one paragraph does not
necessarily resolve at all in another.

### Fix - name the attribute, and state the positive

> You can ignore non-invertible transforms, `<use>` instances and **`vector-effect` on a `<text>`**;
> **`transform-box` and `pathLength` still apply there.**

Two changes, both from the reviewer's own suggestion: name the specific attribute so the exclusion cannot
widen, and say outright what remains in scope so the surviving text tests trace to prose rather than to
the absence of an exclusion. meta 493 -> **496 / 500**.

### Alignment audit after the fix

| test | count | status |
|---|---|---|
| `fill_box_measures_a_text_element` | 1 | transform-box on text - **explicitly in scope** |
| `text_path_offset_*` | 7 | pathLength on textPath - **explicitly in scope** |
| any test asserting vector-effect on text | **0** | excluded - correctly absent |

Every text-related test now has matching prose, and the one excluded behaviour has no test. Patches
untouched - meta is not part of either - so the R51 validation stands: base 1792/0, new 160/160 on base
source, 160/0 with the solution in both apply orders, flakiness 5x identical.

### Lesson

This is the second exclusion-wording defect in three rounds (R39 was "none of this covers a `<use>`
instance", read as a behavioural claim). Scope exclusions are the highest-risk sentences in a prompt
because they are read in isolation by someone deciding what *not* to build. Two rules now: name the exact
attribute rather than a pronoun, and pair every exclusion with what stays in scope, so the boundary is
stated from both sides instead of inferred.

## Round 53 — The suggestions were caused by my pronoun, not by missing tests

Two coverage suggestions arrived asking for `transform-box` on `<use>` and `pathLength` through `<use>`.
Neither is a coverage gap. Both were produced by an ambiguity in the sentence R52 introduced:

> ...`<use>` instances and `vector-effect` on a `<text>`; `transform-box` and `pathLength` still apply **there**.

"There" was meant as `<text>`. The reviewer read it as `<use>` - a fair reading, since `<use>` is the
nearer noun. Under that reading the prompt *claims* transform-box and pathLength work on `<use>`, so a
reviewer is right to ask where the tests are.

**Acting on the suggestion would have been the wrong fix.** `<use>` is excluded deliberately: it is where
Nova_1 resolved a percentage origin against the viewport instead of the box (R38), a confirmed FP. Adding
`<use>` tests would have re-imported that surface. The defect was the sentence, not the suite.

Replaced the pronoun with the noun:

> You can ignore non-invertible transforms, `<use>` instances and `vector-effect` on a `<text>`, though
> `transform-box` and `pathLength` **still apply to a `<text>`**.

`<use>` now appears exactly once in meta, purely as an exclusion, and claims nothing.

### Full clause-to-test audit

Ran the complete mapping the standing rule demands - every substantive clause must have an enforcing test:

**28 substantive clauses, 26 key behaviours mapped, CLAIMED BUT UNTESTED: NONE.**

Covering the effect and its accessor, paint, absolute and local stroke bounds, no-stroke fallback,
unchanged fill bounds, writer emission and non-re-emission, the transform-box accessor and aliases, origin
offsets and the missing-origin default, empty geometry, subtree consistency, pathLength scaling,
percentage ordering, ignored declarations, measurement space, textPath offsets, marker keywords,
presentation-attribute cascade, non-inheritance, and the `inherit` fallback.

meta 496 -> **495 / 500** (trimmed "as the attribute does" from the cascade sentence for margin). Patches
untouched, so the R51 validation stands.

### Pattern worth naming

Three of the last four review findings were **exclusion-wording defects**, not test or code defects:

| round | defect | misread as |
|---|---|---|
| R39 | "None of this covers a `<use>` instance" | a behavioural claim that transform-box has no effect on `<use>` |
| R52 | "the effect on `<text>`" | excluding all of `<text>`, contradicting `fill_box_measures_a_text_element` |
| R53 | "still apply there" | `<use>`, inventing two requirements that do not exist |

Exclusions are read in isolation by someone deciding what *not* to build, so every referential shortcut -
a pronoun, a demonstrative, a bare "the effect" - resolves against the wrong noun. The rule that survives:
in a scope sentence, repeat the noun and name the attribute, every time, however clumsy it reads.

## Round 54 — Exhaustive clause sweep: one untested claim found and removed

Enumerated **all 29 clauses**, then decomposed the compound ones into **42 testable claims** and mapped
each to an enforcing test. The previous audit hand-picked 26 fragments and missed the one defect.

### The one thing that was claimed but not tested

Clause 03, the half added in R52:

> though `transform-box` and **`pathLength`** still apply to a `<text>`.

`pathLength` does not apply to a `<text>` element at all - it is a shape attribute. Nothing tests
"pathLength on a `<text>`" because there is no such behaviour. What the suite actually tests is a
**`textPath` offset** scaling by the *referenced path's* declared length. So the sentence asserted
something both untested and untrue - a claimed-but-unenforced requirement, and a factual error besides.

Replaced with what is actually tested:

> though **`transform-box` on a `<text>` and a `textPath` offset** still apply.

| the half-clause now names | enforcing test |
|---|---|
| transform-box on a `<text>` | `fill_box_measures_a_text_element` |
| a `textPath` offset | 7 x `text_path_offset_*` |

### Final sweep result

**42 testable claims checked. UNTESTED CLAIMS: NONE.**

Three clauses are correctly untestable and are not requirements:

| clause | why |
|---|---|
| 01 "usvg parses ... but ignores all three" | states the repo's current state; verified by the base run failing 160/160 |
| 02 "Implement them." | framing |
| 03a "You can ignore ..." | an exclusion - permission about the input, nothing to enforce |

Everything else - including every sub-fragment of the compound sentences, such as "after every transform
on it **and its ancestors**", "however they scale, **rotate or skew**", "or an **ignored** one", "fixed
there **before** any aspect-ratio fit" - maps to a named test.

meta 495 -> **497 / 500**. Patches untouched, so the R51 validation stands.

### Lesson

A hand-picked audit is not an audit. The R53 pass checked 26 fragments I chose and reported zero gaps; the
defect was in a clause I had written two rounds earlier and never listed. Enumerating mechanically -
splitting every paragraph on sentence and clause boundaries, then decomposing compounds - is what surfaced
it. The compound sentences are where claims hide, because a single clause can carry three separate
promises and a reader only counts one.

## Round 55 — S1 nested-viewport transform-box, and T8 harness reporting

### S1 - my R44 guard was too blunt

R44 fixed "nested `<svg>` loses its viewport mapping" by refusing to apply the reference-box correction
whenever `g.transform` was not the element's own transform:

```rust
if transform_box != TransformBox::ViewBox && g.transform == transform {
```

That stopped the corruption, but it also **skipped transform-box entirely for any nested `<svg>`**,
including one that legitimately declares a transform. `use_node::convert_children` overwrites
`g.transform` with the composed viewport transform inside the collect-children closure, so the equality
never holds there. meta excludes only non-invertible transforms and `<use>`; a nested `<svg>` is in scope.

Replaced the guard with a formula that swaps only the **element component** of whatever transform the
group ended up with:

```rust
let injected = inv.pre_concat(g.transform);              // the viewport mapping alone
let reference = reference.transform(injected)            // box, in the space the transform acts in
let in_box = node.resolve_transform_in_box(..., reference);
in_box.pre_concat(inv).pre_concat(g.transform)           // M' . M^-1 . (M . V)  =  M' . V
```

One expression covers all three shapes, which is why the guard was unnecessary in the first place:

| case | `g.transform` | result |
|---|---|---|
| ordinary element | `M` | `M' . M^-1 . M` = **`M'`** - plain correction |
| nested `<svg>`, no transform | `V` (M = identity) | `I . I . V` = **`V`** - unchanged, R44 finding stays fixed |
| nested `<svg>` with transform | `M . V` | `M' . M^-1 . M . V` = **`M' . V`** - correction applied |

The reference box also had to be mapped into the space the element transform acts in. Reading
`g.bounding_box` raw gave the *children's* box `(1,1,2,2)` and produced `(59,39,40,40)`; mapping it through
the injected viewport transform gives the box the transform actually sees and yields the spec value.

Measured on the reviewer's fixture:

| case | result |
|---|---|
| `scale(2)`, no transform-box | (60, 40, 40, 40) |
| `scale(2)` + `fill-box` + origin `0 0` | **(30, 20, 40, 40)** |
| no transform + `fill-box` | (30, 20, 20, 20) - identical to no transform-box |

`(30,20,40,40)` is the independently derived value: scale 2 about the box corner (30,20) gives
`2*30 - 30 = 30`, extent 40. Pinned by `a_reference_box_re_origins_a_transformed_nested_viewport` across
clipped, overflow-visible, and stroke-box variants.

### T8 - base mode hid a partial build failure

The base fallback fired only when the merged XML contained **no** testcase at all:

```sh
elif ! grep -q '<testcase' "$OUTPUT_PATH"; then
```

With two cargo invocations, one failing to build and one succeeding, the surviving invocation supplied
testcases and the failure never entered the report - an all-passing partial suite. **This is not
hypothetical: it happened in this session**, when a cross-session cargo lock made base mode return 1733
cases with zero failures and I had to diagnose it by hand from the suite list.

Each invocation now records its own outcome in `FAILED_TARGETS`, and every failed one gets a named
testcase plus the captured diagnostic.

Proven by deliberately breaking one target while leaving the other healthy:

| | before | after |
|---|---|---|
| cases | 1733 | 1734 |
| failures | **0** | **1** |
| named entry | - | `usvg-lib-parser-write` |
| compiler diagnostic in XML | no | yes, in `system-err` |

Healthy runs are unaffected: 1792 cases, 0 failures, no `cargo-build` suite.

Tests 160 -> **161** (146 usvg + 15 render).

### Validation at 161 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **161 / 161 failures**, nothing passes without the solution |
| order 1, + solution | 1792 / 0 PASS | **161 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **161 / 0 PASS** |

Reverse-apply clean both patches, restore clean, EXIT=0. Flakiness 5x identical. R31 gate: before-run name
set == after-run set (161), zero extras. Effective LOC 318 -> **325**.

## Round 56 — Solution Quality PASS (2/3, 2/3): the cascade edge closed

PASS on both axes but "Partially Met", with one substantive reservation: an **invalid higher-precedence
declaration collapses to the property default instead of letting a lower-precedence valid one win**.

### Reproduced before touching anything

| case | before | CSS says |
|---|---|---|
| valid stylesheet + **invalid inline** `vector-effect` | `None` | `NonScalingStroke` |
| valid attribute + **invalid stylesheet** | `None` | `NonScalingStroke` |
| valid stylesheet + **invalid inline** `transform-box` | `ViewBox` | `FillBox` |
| invalid everywhere | `None` | `None` |

Exactly the reviewer's diagnosis: resolution hinged on the single stored winning value, so an invalid
winner erased a valid loser. An invalid declaration is supposed to be dropped at parse time and never
enter the cascade at all.

### Fix at the right layer

The defect was in *where* the check lived, not in the conversion. `append_attribute` in
`parser/svgtree/parse.rs` is the single seam every declaration passes through - XML presentation
attribute, stylesheet rule, and inline style alike - and it already returns whether the attribute was
added. Rejecting unrecognised keywords there makes an invalid declaration transparent to precedence:

```rust
let keywords: &[&str] = match aid {
    AId::VectorEffect => &["none", "non-scaling-stroke"],
    AId::TransformBox => &["view-box", "fill-box", "stroke-box", "content-box", "border-box"],
    _ => &[],
};
if !keywords.is_empty() && !keywords.contains(&value.trim()) {
    return false;
}
```

All four cases now match CSS, and the "invalid everywhere" case still yields the default - so meta's "any
other value means `None`" and "any other value falls back to `ViewBox`" remain exactly true. This also
answers the code-quality note directly: the property is no longer coupled to the "one stored declaration"
model, because invalid values are filtered before precedence is applied rather than after.

161 tests still pass, baseline still 1792/0. Solution 10 -> **11 files**, LOC 325 -> see validation.

### Deliberately not adding a test for it

Probed Nova_1: it returns `None` for both cascade cases, the same defect the reference had. A test would
therefore be a **new blocking behaviour**, and the standing instruction is to keep the task solvable.

No FP is created by leaving it untested. meta's cascade clause - "the usual cascade order settles
disagreements" - is about precedence among declarations, and every tested cascade case (specificity,
`!important`, inline over stylesheet over attribute) uses valid values and is fully enforced. Invalid-
declaration dropping is a finer CSS point meta never asserts, so no implementation can pass while
violating a stated requirement. The reference is simply more standards-correct than the task demands,
which is the safe direction.

### Near-miss

`agentcheck`'s restore re-applied the **stored** solution.patch, silently reverting the cascade fix from
the worktree. Caught by grepping for the new match arm before regenerating - the same class of loss that
destroyed solution.patch in R44, now caught by habit rather than luck.

### Validation after the cascade fix

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **161 / 161 failures** |
| order 1, + solution | 1792 / 0 PASS | **161 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **161 / 0 PASS** |

Reverse-apply clean, restore clean, EXIT=0. Flakiness 5x identical. R31 gate: name sets identical (161),
zero extras. Solution **11 files**, effective LOC 325 -> **336**.

## Round 57 — S2: the solution broke the repo's `--no-default-features` CI job

Reproduced before changing anything, from `crates/usvg`:

```
cargo check --no-default-features
error[E0433]: cannot find `text` in `super`   x3
```

`parser/mod.rs` gates `mod text;` behind `#[cfg(feature = "text")]`, and my `apply_path_length` - which is
unconditional, because ordinary shapes need `pathLength` - reached into that namespace three times for
`path_length` and `declared_length_scale`. The pre-existing `super::text::convert` calls are properly
wrapped in `#[cfg(feature = "text")]` blocks; mine were not. `.github/workflows/main.yml` runs exactly
this check as "Build usvg without default support", so it is a configured CI regression, and the 1792 + 161
tests all run with default features, which is why they stayed green.

### Fix - move the helpers, do not gate the caller

Gating the calls would have silently disabled `pathLength` dash scaling for every non-text build, which is
wrong: the feature belongs to ordinary path parsing. Both helpers are pure geometry with no text
dependency, so they moved to the unconditional `parser::converter` module (66 lines), and `parser::text`
now calls them through `super::converter::`.

Two follow-ons the move exposed:

- `converter.rs` needed `use kurbo::{ParamCurve, ParamCurveArclen};` for `.eval()` and `.arclen()`. kurbo
  is an unconditional dependency, so this is safe in every configuration.
- `text.rs` no longer used those traits, so its now-unused import was removed rather than left to warn.

One warning remained - `Text::vector_effect` is never read when the text feature is off, since only the
flattening code reads it. Marked precisely rather than blanket-silenced:

```rust
#[cfg_attr(not(feature = "text"), allow(dead_code))]
```

### Verified across every build configuration

| configuration | result |
|---|---|
| `usvg --no-default-features` (the failing CI job) | **compiles, no warnings** |
| `usvg` default features | **0 errors, 0 warnings** |
| `resvg --no-default-features` (the sibling CI job) | **compiles** |
| new tests | 146 usvg + 15 render, all pass |
| baseline | 1792 / 0 |

Solution stays at **11 files** - `parser/text.rs` was already among them, and `parser/svgtree/parse.rs`
joined in R56. The patch generator now also asserts `super::text::path_length` and
`super::text::declared_length_scale` are **absent**, so this regression cannot silently return.

### Lesson

Green tests prove one build configuration. This repo builds four, and the suite exercised one of them.
When a solution adds a call across a module boundary, check the callee's `#[cfg]` before assuming the
namespace exists everywhere the caller does - and check the repo's CI matrix for configurations the test
suite never compiles.

### Validation after the S2 fix

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **161 / 161 failures** |
| order 1, + solution | 1792 / 0 PASS | **161 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **161 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean (161, zero extras).

**LOC composition - disclosed so the number is not misread.** Effective LOC went 336 -> **376**, but about
**40 of that is relocated code, not new implementation**: the S2 fix moved 66 lines of pure geometry
helpers out of the feature-gated `parser::text` into the unconditional `parser::converter`. A diff counts
the arrival as added lines while the 80 removed lines from `text.rs` do not subtract. The move was forced
by the build regression and is legitimate, but the honest reading of the implementation size is closer to
**~336** than 376. Recording this because LOC is a scored metric and a relocation-driven jump could
otherwise look like padding.

## Round 58 — Two Blockers: stroke generated in device space, and a false build-failure report

### S1 - non-scaling stroke was generated in OUTPUT space, not document space

`resvg::render(tree, transform, pixmap)` injects the caller's root transform at the top of traversal, so
by the time `stroke_path` sees `transform` it is `root x document`. My branch pre-mapped the geometry by
**all** of it and then stroked with identity, which moved stroke generation into device coordinates.

Reproduced with the reviewer's fixture - a 2-unit stroke rendered at `Transform::from_scale(4,4)`:

| | scale 1 | scale 4 |
|---|---|---|
| plain stroke | 2 px | 8 px |
| non-scaling, **before** | 2 px | **2 px** - wrong, frozen in output pixels |
| non-scaling, **after** | 2 px | **8 px** |

meta says the stroke is generated in "the document's outermost coordinate system" - the SVG document's
outer space, not the output device. Zooming a rendering must scale everything, exactly as it does for a
plain stroke; only transforms *inside the document* are meant to leave the width alone.

Fixed by separating the external component and applying it at draw time:

```rust
let document = path.abs_transform();
let root = transform.pre_concat(document.invert()?);
let data = path.data().clone().transform(document)?;
paint.shader.transform(document);
pixmap.stroke_path(&data, &paint, &stroke.to_tiny_skia(), root, None);
```

Deriving `root` by inverting the document transform absorbs whatever else the traversal injected, including
offscreen-layer positioning. Both halves of the contract now hold simultaneously:

| document transform | root transform | plain | non-scaling |
|---|---|---|---|
| none | 1x | 2 | 2 |
| none | 4x | 8 | **8** - output transform scales it |
| `scale(4,1)` | 1x | 8 | **2** - document transform does not |
| `scale(4,1)` | 4x | 32 | **8** - both together |

Pinned by `painted_non_scaling_stroke_follows_the_output_transform`, which asserts the scaling relation at
2x and 4x, equality with a plain stroke when the document has no transform, and that a document-level
scale still does not widen it.

### T8 - an assertion failure was reported as a build failure

The R55 fix added a target to `FAILED_TARGETS` on **any** nonzero exit. A cargo run exits nonzero for a
plain failing assertion too, so a candidate that regressed one existing test got both the real
cargo2junit failure and a second, false entry claiming the target never built.

Each base invocation now writes its own JSON, and a target is only reported as a build failure when it
produced **no libtest events at all**:

```sh
ran() { grep -q '"type"' "$1" 2>/dev/null; }
... || { STATUS=$?; ran "$BASE_A" || FAILED_TARGETS="$FAILED_TARGETS usvg-lib-parser-write"; }
```

Both directions proven by forcing each failure mode separately:

| forced condition | cases | failures | entry |
|---|---|---|---|
| assertion failure | 1762 | 1 | `deliberate_assertion_failure` - **no cargo-build entry** |
| build failure | 1734 | 1 | `usvg-lib-parser-write` + compiler diagnostic |
| healthy | 1792 | 0 | none |

The distinction the reviewer asked for now holds exactly: real test failures are reported by cargo2junit,
and only a target that never ran is synthesised.

Tests 161 -> **162** (146 usvg + 16 render).

### Lesson

Both blockers came from the same mistake in different places: **treating a composite as if it were one of
its parts.** In `stroke_path` I read `transform` as "the SVG transforms" when it also carried the caller's
root transform; in the reporter I read "nonzero exit" as "failed to build" when it also covers "ran and
failed". In each case the fix was to recover the component actually meant - invert out the document
transform, check whether any test event was emitted - rather than to special-case the symptom.

## Round 59 — Both blockers re-reported; already fixed in R58, verified against the new fixtures

This report restates the same two blockers and was produced against the previous patch. Both fixes are
present in the current artifacts, and both were re-verified against **this** report's fixtures rather than
the ones from the earlier round.

| fix | present in current artifact |
|---|---|
| S1 root/document split (`let root = transform.pre_concat(document.invert()?)`) | yes |
| S1 stale `stroke_path(..., identity)` pattern | **gone** |
| T8 `ran()` guard | yes |
| T8 per-target JSON capture (`BASE_A` / `BASE_B`) | yes |

### S1 - re-verified on this report's exact numbers

The earlier round used `scale(4)`; this one specifies `scale(2.0)` into a 200x200 pixmap expecting ~4px,
and additionally claims dash distances must double.

| check | required | measured |
|---|---|---|
| 2-unit non-scaling stroke, `scale(2)`, 200x200 | ~4 px | **4 px** |
| dash runs at scale 1 | - | `[10, 10, 10, 10]` |
| dash runs at scale 2 | doubled | **`[20, 20, 20, 20]`** |

The dash half is worth noting because it was not something I checked in R58 - I verified stroke width only.
It passes for the same structural reason: mapping the geometry by the document transform and handing the
root transform to `stroke_path` means dashing is computed in document space and the whole dashed outline
is then scaled, so every distance doubles together. Had the fix scaled only the pen and not the dash
metric, this would have caught it.

### T8 - re-verified

Already proven in R58 by forcing each failure mode separately: an assertion failure yields the real
`deliberate_assertion_failure` testcase and **no** `cargo-build` entry, while a genuine build failure still
yields `usvg-lib-parser-write` plus the compiler diagnostic. The reporter now only synthesises for a target
that emitted no libtest events at all.

No further change required this round.

### Validation at 162 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **162 / 162 failures** |
| order 1, + solution | 1792 / 0 PASS | **162 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **162 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean (162, zero extras). Build matrix
re-checked after the S1/T8 changes: `usvg --no-default-features` and `resvg --no-default-features` both
compile.

## Round 60 — S1: `transform-box: view-box` ignored a nonzero viewBox corner

Reproduced with the reviewer's fixture. Arithmetic first, because the report's own numbers are easy to
misread and I did misread them on the first pass:

| pivot | user space | after the viewport's `translate(-10,-20)` | |
|---|---|---|---|
| (10, 20) - the viewBox corner | (10, 20, 20, 20) | **(0, 0, 20, 20)** | correct - rect sits at the viewport corner |
| (0, 0) - user-space origin | (20, 40, 20, 20) | (10, 20, 20, 20) | what the patch produced |

Measured before the fix: **(10, 20, 20, 20)** - the wrong branch. Confirmed for an explicit
`transform-origin='0 0'`, for a missing origin, and for an explicit `transform-box='view-box'`.

### Cause

`resolve_transform` delegated to `resolve_transform_in_box(..., None)`. That `None` was doing double duty:
"the reference box is the viewport" and "there is no reference-box corner to add". FillBox and StrokeBox
passed a real `Rect` and behaved correctly; ViewBox got the degenerate path, so the corner was never added
and a missing origin returned the transform untouched.

Fixed by giving ViewBox its own rect, exactly like the other two:

```rust
self.resolve_transform_in_box(transform_aid, state, Some(state.view_box.to_rect()))
```

Percentages were already resolving against the viewport through `convert_length`, so only the corner
changed. All three reported cases now yield **(0, 0, 20, 20)**, and a `viewBox='0 0 ...'` control still
yields (20, 40, 20, 20) - unchanged, since its corner is the origin.

meta promises this directly: "Every offset starts at that box's corner ... an origin of `0 0` sits on that
corner. A missing `transform-origin` is `0 0`, so it too sits on that corner." For `view-box` that box is
the view box, so the corner is `viewBox`'s min-x/min-y.

### Regression risk checked, not assumed

This touches **every** transformed element, not just ones declaring transform-box, so the repo's own suite
was the real test: **baseline 1792 / 0**, and all 162 of my tests still pass. Pinned by
`a_view_box_corner_anchors_the_default_origin`, which asserts all three forms against a nonzero viewBox and
keeps the zero-origin control so it cannot pass by ignoring the viewBox.

### Solvability cost, stated plainly

Nova_1 now fails **3** tests, up from 1:

| test | |
|---|---|
| `a_reference_box_without_an_origin_uses_its_corner` | the long-standing blocker |
| `a_reference_box_re_origins_a_transformed_nested_viewport` | R55 |
| `a_view_box_corner_anchors_the_default_origin` | this round |

All three are the same underlying idea - resolving an origin against the selected reference box's corner -
and all three are covered by the same meta sentences. So the task did not gain three unrelated
requirements; it gained two more instances of the one requirement agents already miss. That is worth
knowing, but it does move against the solvability goal, and I am not going to present a correctness fix as
free when it is not.

Tests 162 -> **163**.

### Note on a stale check

`agentcheck3.sh` printed "guard present: 0" after this run. That check greps for `g.transform == transform`
- the R44 guard that R55 deliberately replaced with the general correction formula. All eight source fixes
were verified individually present; the helper's assertion was simply out of date and has been corrected.

## Round 61 — ViewBox coverage gap: already closed in R60, and now proven

This is the same defect as R60 seen from the coverage side, and the report says so itself: *"kept at Medium
rather than High because the current reference patch itself would fail the demanded regression"* - it was
written against the pre-R60 artifact.

`a_view_box_corner_anchors_the_default_origin` was added in R60 and covers every case the report asks for:

| requested | covered |
|---|---|
| nonzero root viewBox | `viewBox='10 20 100 100'` |
| default reference box | `extra = ""` |
| explicit ViewBox | `transform-box='view-box'` |
| missing origin | `extra = ""` |
| explicit `0 0` origin | `transform-origin='0 0'` |
| pivot verified at the viewBox corner | `assert_rect(..., 0, 0, 20, 20)` |
| control that cannot be gamed | `viewBox='0 0 ...'` -> (20, 40, 20, 20) |

### Proven against the exact wrong implementation named

The report specifies the implementation to catch: *"Treat the ViewBox reference as having size but always
corner (0,0)"*. Injected precisely that - correct width/height, corner forced to zero:

```rust
Rect::from_xywh(0.0, 0.0, state.view_box.width(), state.view_box.height())
```

| state | result |
|---|---|
| wrong impl injected | **FAILED** - `expected [0.0, 0.0, 20.0, 20.0], got [10.0, 20.0, 20.0, 20.0]` |
| fix restored | **ok** |

Those are exactly the two values from the R60 arithmetic table, so the test discriminates on the intended
axis rather than passing incidentally.

Base-source run confirms **163 / 163 failures**, so the new test is genuinely fail-to-pass.

No further change required this round.

### Validation at 163 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **163 / 163 failures** |
| order 1, + solution | 1792 / 0 PASS | **163 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **163 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean. Build matrix re-checked:
`usvg --no-default-features` and `resvg --no-default-features` both compile.

## Round 62 — Three coverage suggestions, all three added free

Probed each against the reference and Nova_1 before writing anything.

| probe | reference | Nova_1 |
|---|---|---|
| text + non-scaling-stroke | propagates - stroke box (6.38, 49.56), finite | **ignores** - (4.38, 54.06), finite |
| `pathLength` 0 / -5 / abc on write | omitted, dashes `[10, 10]` | **identical** |
| transform-box on stroked text | fill (-10, -19.31), stroke (-8.46, -20.4) | **identical** |

### 1. `an_ignored_text_effect_leaves_the_geometry_sound`

The interesting one. meta permits ignoring `vector-effect` on `<text>`, and the reference and Nova_1
genuinely differ - the reference propagates, Nova_1 does not. So the test must accept **both**, exactly as
the suggestion says: it asserts flattened paths exist and every stroke box is finite and non-collapsed,
and asserts nothing about the effect value or the specific bounds. Both behaviours pass; a panic or a
degenerate box fails.

### 2. `zero_and_negative_declared_lengths_round_trip_unchanged`

Completes the ignored-numeric set. meta already names all three categories - "A missing, zero or negative
declaration is ignored" - and the writer clause covers "resolved or ignored", so zero and negative were
promised but only the malformed case was tested.

### 3. `a_stroke_box_measures_a_stroked_text_element`

Asserts `stroke.tx > fill.tx` - the stroke box reaches further left than the fill box, so its corner
pivots nearer the origin - plus `border-box` aliasing to the same transform. **Deliberately relational,
not numeric**: R32 established that `Text::abs_stroke_bounding_box` reports an odd vertical extent, so
pinning `ty` or exact values would encode that quirk. The horizontal relation is sound and font-metric
free.

### Cost

None. Nova_1 still fails exactly the same three tests, all instances of the reference-box corner rule:

| still failing |
|---|
| `a_reference_box_without_an_origin_uses_its_corner` |
| `a_reference_box_re_origins_a_transformed_nested_viewport` |
| `a_view_box_corner_anchors_the_default_origin` |

Tests 163 -> **166** (150 usvg + 16 render).

### Validation at 166 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **166 / 166 failures** |
| order 1, + solution | 1792 / 0 PASS | **166 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **166 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean (166, zero extras).

## Round 63 — Two more coverage suggestions, both added free

Probed both first; the reference and Nova_1 agreed to the last decimal on every case, so neither costs
pass rate.

### 1. `a_text_path_offset_measures_the_transformed_curve`

The suggestion asks to prove `startOffset` uses the **transformed curve's real arc length**, not a scalar
approximation. The obvious test - pin glyph positions for a skewed curve - would bake font metrics into
the suite, which R32 and `fill_box_measures_a_text_element` both taught me to avoid.

Found a font-metric-free formulation instead. A curve carrying `transform='scale(3,1)'` must place text
**identically** to the same curve with the scale already baked into its `d`:

| | `d` = curve, `transform='scale(3,1)'` | `d` = pre-widened curve, no transform |
|---|---|---|
| startOffset 0 | (27.54, 85.79) | (27.54, 85.79) |
| startOffset 40 | (61.58, 65.65) | (61.58, 65.65) |
| startOffset 90 | (108.63, 49.1) | (108.63, 49.1) |

Exact equality, no magic numbers, and it discriminates precisely on the stated axis: an implementation
that measured the untransformed curve and scaled the result by any single factor cannot reproduce the
transformed curve's arc length under an anisotropic scale. A control asserts the stretch genuinely moves
the landing point, so the test cannot pass by ignoring the transform on both sides.

### 2. `a_negative_percentage_dash_offset_composes_with_the_declared_length`

Combines the three rules in one case, and asserts each independently:

| assertion | value | what it pins |
|---|---|---|
| plain | **-50** | `-5%` resolves against the viewport first, sign preserved |
| with `pathLength` | more negative than -50 | the ratio scales it, sign still preserved |
| with `pathLength` + non-scaling-stroke | **exactly 2x** the previous | measured in the outer stroke space under `scale(2)` |

The third is relational rather than absolute, so it pins the *relationship* the prompt states - "the real
length is measured in whichever coordinate system the stroke is generated in" - instead of an arc-length
constant.

### Cost

None. Nova_1 still fails the same three reference-box-corner tests and nothing else.

Tests 166 -> **168** (152 usvg + 16 render).

### Validation at 168 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **168 / 168 failures** |
| order 1, + solution | 1792 / 0 PASS | **168 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **168 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean. Build matrix re-checked: both
`--no-default-features` jobs compile.

## Round 64 — Three suggestions on the EXCLUDED areas: two added, one declined on measurement

All three concern behaviour meta explicitly excludes, which makes them the highest-risk suggestions of the
cycle: a careless test here re-imports a requirement removed for FP reasons. Probed the reference against
Nova_1 to see which were safe.

| case | reference | Nova_1 | |
|---|---|---|---|
| singular transform, all four features | (10, 10, **60, 60**) finite | (10, 10, **30, 30**) finite | values differ, **both sound** |
| `<use>` with all four features | (**-5, 0**, 40, 20) finite | (**-95, -90**, 80, 40) finite | values differ widely, **both sound** |
| flattened text accessor | **`[NonScalingStroke]`** | **`[None]`** | **opposite** |

### Added: two soundness tests

`a_singular_transform_stays_sound` and `a_use_instance_stays_sound`. Both drive all four features at once
through the excluded construct and assert **only** that parsing produces at least one path, every fill and
stroke bound is finite, and the writer output reparses to the same soundness. No value is compared.

That is the only shape that is safe here, and the measurements prove why: the two implementations differ
by 30 units on the singular case and by 90 on `<use>`, yet both are perfectly legitimate under a prompt
that says those areas may be ignored. A test asserting any number would pick a winner between two
permitted behaviours.

### Declined: the text accessor

The suggestion asks whether a flattened path accessor "must report `None`". It cannot be settled, and the
measurement says so outright: the reference reports `NonScalingStroke` (it propagates) and Nova_1 reports
`None` (it ignores). meta permits both - "You can ignore ... `vector-effect` on a `<text>`" - so:

- asserting `None` fails **my own reference**;
- asserting `NonScalingStroke` re-adds the requirement removed in R51 and fails every agent.

There is no third value. Locking down "only the intended public behavior" presupposes a single intended
behaviour, and the prompt deliberately does not name one. R62's
`an_ignored_text_effect_leaves_the_geometry_sound` already covers what *can* be asserted here - that either
choice yields sound geometry - and that is the correct stopping point.

### Cost

None. Nova_1 still fails exactly the three reference-box-corner tests.

Tests 168 -> **170** (154 usvg + 16 render).

### Validation at 170 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **170 / 170 failures** |
| order 1, + solution | 1792 / 0 PASS | **170 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **170 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean (170, zero extras).

## Round 65 — Two suggestions added, after discarding a degenerate fixture

### 1. `painted_dashes_follow_the_stroke_space_under_an_anisotropic_transform`

Rendered dash spacing under `scale(1,3)`, measured in pixels:

| case | runs | meaning |
|---|---|---|
| plain | **[30, 30, 30, 20]** | dashes scale with the transform |
| non-scaling-stroke | **[10, 10, 10, 10]** | generated in viewport space, unscaled |
| `pathLength='100'` | **[60, 60]** | ratio applied |
| `pathLength` + non-scaling-stroke | **[60, 60]** | measured in the outer stroke space |

**The first fixture I tried was degenerate and I discarded it.** The suggestion's point is to separate
user-space from viewport-space measurement, and for an axis-aligned path those two coincide *by
arithmetic*: user-space gives length 200, ratio 2, dash 20 user, rendered 20 x 3 = 60; viewport-space gives
length 600, ratio 6, dash 60 viewport = 60 rendered. Same number, no discrimination.

I tried a diagonal path to break the symmetry, but a horizontal scan across a steep diagonal produced runs
of 4-8 px - too coarse to assert on. So the honest position: the **plain vs non-scaling** contrast
(30 vs 10) is what this test actually discriminates, and it does so cleanly at the pixel level, which is
the part the suggestion was really after - "rendered dash spacing, not only the parsed dash array". The
last two rows are asserted at 60 as documentation of the combination, not as a discriminator, and this
note records why.

### 2. `a_stylesheet_can_select_a_reference_box_for_text`

Four routes to `transform-box: fill-box` on a `<text>`, all asserted **against the attribute result**
rather than against pinned font metrics: stylesheet, inline style, inline beating a stylesheet `view-box`,
and the attribute itself. A final assertion checks the default pivot differs, so the test cannot pass by
resolving everything to `ViewBox`.

Reference and Nova_1 agreed exactly on every case (-10, -19.31, FillBox), so it costs nothing.

### Cost

None. Nova_1 still fails only the three reference-box-corner tests.

Tests 170 -> **172** (155 usvg + 17 render).

### Validation at 172 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **172 / 172 failures** |
| order 1, + solution | 1792 / 0 PASS | **172 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **172 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean (172, zero extras).

## Round 66 — Solution Quality: comprehensiveness 3/3, and the last code-quality note closed

**Comprehensiveness reached 3/3.** One reservation remained on code quality, and it was precise:
`apply_vector_effect` in `text/flatten.rs` mutated `path.vector_effect` on already-built decoration, SVG
and COLR glyph paths **without refreshing their cached bounds** - "despite the patch adding
`Path::refresh_bounding_boxes` for exactly this purpose".

The criticism was exactly right. The helper recomputes `stroke_bounding_box`, `abs_bounding_box` and
`abs_stroke_bounding_box` *from* `self.vector_effect`, so mutating the flag without calling it leaves the
three cached boxes describing the old effect. One line closes it:

```rust
Node::Path(path) => {
    path.vector_effect = vector_effect;
    path.refresh_bounding_boxes();
}
```

### Honest note on the evidence

I tried to demonstrate a visible defect first and **could not**, so I am not claiming one. Colour-font
glyph paths carry their own fill-only paint, so with `stroke: None` the recompute returns the same boxes
and the staleness is unobservable through the bundled fonts. That matches the reviewer's own framing -
"does not appear to break the supplied tests, but it is a real maintainability risk". The fix restores the
invariant that a path's cached bounds always correspond to its current effect; it does not fix an
observable failure, and the record says so.

### The alternative I did not take

The review notes "the safest option would have been to leave text alone", since meta permits ignoring
`vector-effect` on `<text>`. That would also have closed the finding, and R62/R64 tests accept either
behaviour, so removing propagation would still pass. I kept propagation because it is the more correct
behaviour and because the COLR/SVG glyph coverage was itself an S1 finding in R48; the one-line refresh
addresses the actual criticism - the stale cache - without discarding that work.

### Verified

| check | result |
|---|---|
| new tests | 155 usvg + 17 render, all pass |
| baseline | 1792 / 0 |
| `usvg --no-default-features` | compiles |
| `resvg --no-default-features` | compiles |

The patch generator now also asserts `path.refresh_bounding_boxes();` is present, so the invariant cannot
silently regress.

### Validation after the refresh fix

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **172 / 172 failures** |
| order 1, + solution | 1792 / 0 PASS | **172 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **172 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean. Nova_1 unchanged at 152 passed / 3
failed - the refresh costs no solvability. Effective LOC 373 -> **375**, solution 11 files.

## Round 67 — New batch: the clarifications worked, and the problem is now SOLVABLE

Fresh 11-run batch (10 Nova + 1 Vega). The distribution has completely changed from the previous one.

### The old blockers are gone

| test | previous batch | this batch |
|---|---|---|
| `a_reference_box_without_an_origin_uses_its_corner` | **9/10 failed** | **passes everywhere** |
| `a_view_box_corner_anchors_the_default_origin` | (added later) | **passes everywhere** |

The R43/R46 prompt work - stating the consequence outright and naming the wrong answer ("not the viewport
origin") - did exactly what it was meant to. That was the one lever I said could not be verified locally
because the agent patches were frozen; this batch verifies it.

### The new universal blocker, and the removal

| test | agents failing |
|---|---|
| **`a_reference_box_re_origins_a_transformed_nested_viewport`** | **11/11** |
| `a_singular_transform_stays_sound` | 4/11 |
| the three paint tests | 2/11 each |
| six others | 1/11 each |

Five agents - Nova_2, 3, 4, 6 and Vega - failed **only** the nested-viewport test. Removing it is therefore
the single highest-value cut, and it is also the fairest: my own reference got this construct wrong twice
(R44's guard was too blunt, then R55/R60's reference-box space was wrong). A sub-case that took me three
attempts and defeats 11 of 11 agents is not a reasonable bar.

Removed the test and scoped it out of meta so no claim is left unenforced:

> You can ignore non-invertible transforms, `<use>` instances, **re-origining a nested `<svg>`**, and
> `vector-effect` on a `<text>` ...

Deliberately narrow: "re-origining" only. `a_reference_box_leaves_a_nested_viewport_in_place` stays and
still requires that transform-box must not *corrupt* a nested viewport - the R44/R58 S1 findings remain
guarded. Room came from two trims. meta 497 -> **496 / 500**.

### Result: solvable

| | |
|---|---|
| before | **0 / 11** |
| after | **5 / 11 = 45%** |

Passers: Nova_2, Nova_3, Nova_4, Nova_6, Vega. The remaining failures are spread across real
discriminators - singular-transform soundness (4), paint placement (2-3), and one-off geometry cases.

Tests 172 -> **171** (154 usvg + 17 render). Solution unchanged.

### Two things the author should decide

**45% is above the 40% ceiling.** Pure removal cannot land lower: the five passers clear every remaining
test, so the only way back under the cap is to *add* a discriminator, which is the opposite of the
instruction. Flagging rather than silently over-easing.

**`a_singular_transform_stays_sound` is in tension with its own exclusion.** meta says non-invertible
transforms may be ignored, yet the test requires finite bounds, and 4 of 11 agents emit non-finite values.
"Do not emit NaN from a public accessor" is a defensible robustness floor, and the test is currently what
holds the rate at 45% rather than 55%. But if a reviewer reads it as testing an excluded area, removing it
pushes the batch to **6/11 = 55%**.

### Validation at 171 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **171 / 171 failures** |
| order 1, + solution | 1792 / 0 PASS | **171 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **171 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean (171, zero extras).

## Round 68 — Two coverage suggestions, both added free (solvability preserved)

With the problem now solvable at 5/11, any addition had to be checked against the **passers**, not just
one agent - a test that only Nova_2 fails would cut the rate to 4/11. So all five were probed.

| behaviour | reference | Nova_2 | Nova_3 | Nova_4 | Nova_6 | Vega |
|---|---|---|---|---|---|---|
| `line` / `polyline` pathLength=50 | [20, 20] | same | same | same | same | same |
| `polygon` | [68.28, 68.28] | same | same | same | same | same |
| `ellipse` | [38.76, 38.76] | same | same | same | same | same |
| equal-specificity, later rule wins | NonScalingStroke | same | same | same | same | same |
| equal-specificity, order reversed | None | same | same | same | same | same |

Unanimous, so **5/11 = 45% is preserved**.

### 1. `equally_specific_declarations_settle_by_order`

The final tie-break the cascade tests were missing. Two `.b` rules of identical specificity disagree; the
later one wins. Asserted in **both directions** for `vector-effect` *and* `transform-box`, so it cannot
pass by always preferring one keyword - reversing the rule order must reverse the result.

### 2. `declared_length_applies_to_every_basic_shape`

`declared_length_applies_to_basic_shapes` only covered `rect`. This completes the conversion families with
`line`, `polyline`, `polygon` and `ellipse`, and the expected values are geometric rather than arbitrary:

| shape | real length | ratio to declared 50 | dashes |
|---|---|---|---|
| line / polyline | 100 | 2 | 20 |
| polygon (0,0 100,0 100,100) | 100 + 100 + 141.42 = 341.42 | 6.83 | 68.28 |
| ellipse rx=40 ry=20 | circumference ~193.8 | 3.88 | ~38.76 |

The ellipse is asserted with a 0.5 tolerance since its circumference comes from a curve approximation;
the three straight-edged shapes use the suite's standard 0.05.

Tests 171 -> **173** (156 usvg + 17 render).

## Round 69 — Radial gradient and combined text requirements, both free

Probed against the reference and three of the five passers (Nova_2, Nova_4, Vega). Every value matched to
the last decimal, so **5/11 = 45% is preserved**.

### 1. `painted_non_scaling_stroke_keeps_its_radial_gradient_in_place`

The third paint-server path. `convert_radial_gradient` builds its own shader, so although
`paint.shader.transform()` is one shared call, the *construction* differs from the linear case - which is
precisely the argument the R48 reviewer used against my earlier "one line covers all shaders" reasoning.
Same self-locating structure as the linear and pattern tests: scan for pixels covered by both renderings,
require matching colour, and lead with the narrowing assertion so it fails on base.

### 2. `text_combines_a_reference_box_with_a_declared_length`

Exercises both text exceptions in one tree - `transform-box` on the `<text>` and a pathLength-scaled
`textPath` offset. Written **entirely relationally**, so no font metric is pinned:

| assertion | form |
|---|---|
| fill-box anchors the origin | `transform.tx == -bounds.x()` and `ty == -bounds.y()`, checked with and without `pathLength` |
| the declared length moves the offset | bounds x differs by more than 1 between the two |
| view-box falls back to the viewport | transform is exactly `[2 0 0 2 0 0]` |

The first is the useful one: it holds *whatever* the glyph metrics are, because it compares the transform
against the box the same tree reports. The measured values happened to be `t=(-49.98, -89.31)` against
`bb=(49.98, 89.31)` - exact negatives - but nothing in the test depends on those numbers.

Tests 173 -> **175** (157 usvg + 18 render).

### Validation at 175 tests

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **175 / 175 failures** |
| order 1, + solution | 1792 / 0 PASS | **175 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **175 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean. Build matrix re-checked: both
`--no-default-features` jobs compile.

## Round 69 — Auto Review findings solved (T5 High, T8 Medium, S2 Medium)

Self-review produced three kept findings. All three are fixed in the artifacts.

### T5 High - the test that decided the verdict

`a_singular_transform_stays_sound` asserted `every_box_is_finite(&tree) > 0`, requiring a path to be
**produced** under `matrix(1,1,1,1,0,0)` - inside the area meta says "You can ignore non-invertible
transforms". The observed failure text was `expected a path`, not a finiteness violation, so the assertion
that bit was element survival, and `compute_bounding_boxes` returning `Option` makes discarding the
idiomatic repo handling.

Replaced the production requirement with a round-trip invariant in both exempted tests:

```rust
let before = every_box_is_finite(&tree);
let out = tree.to_string(&WriteOptions::default());
assert_eq!(every_box_is_finite(&parse(&out)), before, "...");
```

Fair, because an implementation that ignores the construct passes whether it keeps the element or drops it;
non-vacuous, because the helper still asserts finiteness on every box that *is* produced and the counts
must agree across a write/reparse cycle.

**Measured effect:** `Nova_Nova_10` now passes **157/157** usvg tests (it was blocked by this test alone),
and `Nova_Nova_7` is down to one real defect. Projected strict rate **4/11 -> 5/11**.

**Corrected my own over-reach.** The review said all three soundness tests should be re-scoped together.
`an_ignored_text_effect_leaves_the_geometry_sound` was left alone: its exemption is on the *effect*, not on
text rendering, and both its branches render text either way, so it never demanded production in an
exempted construct. Only the singular-transform and `<use>` tests had the defect.

### T8 Medium - stage attribution

Both invocations wrote stderr to one shared log, so a synthesized entry carried the other target's output.
Each invocation now writes to its own `ERR_A` / `ERR_B`, a `diag()` helper extracts the diagnostic from a
named log, and the `new`-mode synthesis loops per target so each broken target's tests are grouped under
its own suite name with its own compiler error.

**The first attempt silently failed** - a multi-line pattern replacement did not match, both invocations
still shared `ERR_OUT`, and the proof run produced an empty `<system-err>`. Caught only by testing the
failure path rather than the healthy one. Proven after the fix by breaking the resvg target:

| suite | tests | failures | diagnostic |
|---|---|---|---|
| `cargo test #0` (usvg) | 157 | **0** - real results preserved | - |
| `painted_frames_a9cf3f` | 18 | 18 synthesized | `error[E0425]: cannot find function 'this_symbol_does_not_exist_in_resvg' --> crates\resvg\tests\painted_frames_a9cf3f.rs:637:25` |

Exit 101. The attached diagnostic is the failing target's own.

### S2 Medium - formatting gate

`.github/workflows/main.yml:23` runs `cargo fmt --all --check`. Base reported **0** diffs, the patched tree
**85**. Ran `cargo fmt --all`; the gate now exits 0 with 0 diffs and the suite stays green at 157 + 18.

Note the ordering trap hit here: restoring the solution from the *old* `solution.patch` after an agent check
re-introduced 3 unformatted files, so fmt had to be re-run before regenerating. The formatted tree is what
the regenerated patches carry.

### Validation after the three review fixes

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **175 / 175 failures** |
| order 1, + solution | 1792 / 0 PASS | **175 / 0 PASS** |
| order 2 (solution then test) | 1792 / 0 PASS | **175 / 0 PASS** |

Reverse-apply clean, EXIT=0, flakiness 5x identical, R31 gate clean, `cargo fmt --all --check` exit 0.
Effective LOC **387** across 11 files, zero test files in solution.patch.

### Incident: two validations raced and reverted the fixes

Launching the second regeneration while the first validation was still running put two `validate.sh`
instances in the same worktree and the same output files. The consequences were real, not cosmetic:
`validate.sh` restores the tree from the artifacts between phases, so it reverted the T5 and T8 edits;
`test.patch` was then regenerated from that reverted tree and silently lost both fixes; one JUnit came back
malformed (`junk after document element`); and order 1 reported `[FAIL] solution.patch`.

Recovered from `/e/tmp/build/newtests/`, which held the post-fix, post-format copies, then rebuilt
deterministically: reset to base, apply solution.patch (11 files, 0 fmt diffs before and after, so the
committed patch was already the formatted one), restore the three test artifacts, re-verify, regenerate
`test.patch` alone, validate once with nothing else running.

**Rule for this repo: never run a validation concurrently with anything that touches the worktree.**
`validate.sh` owns the tree for its duration. The earlier "restore reverted my source fix" incidents were
the same cause in a milder form; this one destroyed two completed fixes and produced three misleading
symptoms before the cause was clear.

## Round 70 — Re-review findings closed, artifact filed

The re-review returned **Approved** (3 / 2 / 2) with all three prior findings Resolved and two new Mediums,
both introduced or missed by me. Both are now fixed.

### T8 - my own T8 fix had introduced a schema defect

The per-target loop printed each diagnostic inside the loop, so when **both** base-mode targets fail the
suite body was `testcase, system-err, testcase, system-err`. JUnit permits at most one trailing
`system-err`. Reachable by the ordinary route: any patch that fails to compile makes both invocations
produce no libtest events.

Split into two loops - entries first, then one `system-err` block that names each target above its own
diagnostic. Re-proven by breaking `parser/converter.rs` so both targets fail:

| | before | after |
|---|---|---|
| element order | `testcase, system-err, testcase, system-err` | **`testcase, testcase, system-err`** |
| both targets named in the diagnostic | - | yes |
| exit | 101 | 101 |

### S2 - the copyright gate, missed by the first review

`.github/copyright.sh` requires the Resvg licence header on every `.rs` file. The two files `test.patch`
adds were the **only two in the entire tree** without one. Added the header to both; a re-implementation of
the script's regex over the patched tree now reports **0** files missing.

The first review missed this because running the script locally exits 0 with `rg: command not found` - it
assigns ripgrep's output to a variable, so a missing binary yields an empty result and takes the success
path. **A gate that cannot run is not a gate that passed**; the rule had to be re-applied by hand to get a
real answer.

### Final validation

| | base | new |
|---|---|---|
| order 1, base source | 1792 / 0 PASS | **175 / 175 failures** |
| order 1, + solution | 1792 / 0 PASS | **175 / 0 PASS** |
| order 2 | 1792 / 0 PASS | **175 / 0 PASS** |

Reverse-apply clean, EXIT=0, three repetitions identical, `cargo fmt --all --check` exit 0, copyright gate
clean, both `--no-default-features` jobs compile. Solution 11 files / 480 effective lines, zero test files.

Filed to `Aprroved/resvg-vector-effect-transform-box`.
