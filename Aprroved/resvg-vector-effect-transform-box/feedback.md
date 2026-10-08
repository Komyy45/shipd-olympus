# feedback.md — resvg-vector-effect-transform-box

Tier: **Olympus** · Mode: autonomous one-shot · Target: **1/10 pass (corpus mode)**, cap <=40%.

## Intake (user-confirmed)

- Repo: auto-discover a **brand-new** repo (never used in this workspace).
- Constraint added mid-run by user: **repo must be RUST**.
- Tier: Olympus, pushed to the hard/low-pass edge.
- Mode: autonomous one-shot (no pauses).

## Repo selection — ranking and kills

Master exclusion list built from `Aprroved/`, `problems/`, `rejected/`, `_shelved/`,
`Olympus/problems/`, `Task*/problems/`, `Task*/worktrees/` = **502 used slugs**.

| # | Candidate | Verdict |
|---|---|---|
| 1 | **linebender/resvg** | **SELECTED.** 4019*, MIT OR Apache-2.0, pure Rust, 0 `-sys` deps, 28.4k LOC, baseline 1792 tests green offline in ~85s, never used locally, target subsystem cold + maintainer-blessed. |
| 2 | veryl-lang/veryl (HDL) | KILLED — already used twice (`problems/veryl-reset-domain-crossing`, `veryl-streaming-operators`); reset-domain was my exact feature idea. |
| 3 | sonos/tract (NN inference) | KILLED — workspace includes `cuda`/`metal`/model-downloading examples; `cargo test --workspace` cannot be green offline (D2 env class). |
| 4 | googlefonts/fontations | KILLED — `fauntlet` pulls `freetype-sys`, which compiles libpng/zlib from C source; build failed locally. Also hot in every deep subsystem (skera/repack, glyph closure, skrifa) and heavy harfbuzz/FreeType port character. |
| 5 | vortex-data/vortex | KILLED — `vortex-cuda`/`vortex-duckdb`/`vortex-jni`/`vortex-python` members = same native-dep env death. |
| 6 | Storyyeller/Krakatau | KILLED — GPL-3.0 (non-permissive). |
| 7 | cedar / fjall / truck / parley / taffy / similar / gix / redb | KILLED — all already in the used-slug list. |
| 8 | harfbuzz/rustybuzz | KILLED — repository ARCHIVED. |
| 9 | pubgrub | KILLED — MPL-2.0 not in the allowed license set. |
| 10 | tremor-runtime | KILLED — last push 2025-07, fails the 12-month recency gate. |
| 11 | spade-lang/spade | KILLED — 80 stars, under the 500 floor. |
| 12 | image-rs/image | SKIPPED — 5852*, over the >5k presumed-saturated threshold. |

Assumption logged: resvg at 4019* is under the >5k presumed-saturated line and SVG *rendering* is not
one of the author-obvious classes (clean VM / SQL tool / policy-config lang) that `SATURATED-REPOS.md`
shows saturating regardless of stars. Global submission count is only visible on the platform page.

## Pick-filter gates (9 PASS, 1 partial)

1. **behavioral-f2p-gap** — PASS. `vector-effect` and `transform-box` are registered attribute names
   consumed by nothing; base silently ignores both and emits observably wrong geometry.
2. **saturation** — PASS. Not a port of a training-saturated reference; the wall is usvg's flattening
   architecture, not the spec text.
3. **uniform-wrap** — PASS. Four traps across three subsystems; no single guard discharges them.
4. **LOC-ceiling** — PARTIAL. A genuinely missing core, not a surgical fix, but the measured
   irreducible logic is 277 effective, not the ~485 sketched. See OPEN ITEM 1 below.
5. **cold-not-live** — PASS. Maintainer RazrFalcon on #801: "`vector-effect` is planned... But I have
   no plans on working on `resvg`, so unless someone would send a patch it will not be added."
   Issues #737 (2024-04) and #801 (2024-08) still open and untouched.
6. **reproduce-on-base** — PASS (attribute parsed then discarded; verified by grep + tests).
7. **dedup** — PASS. resvg absent from all corpus dirs; nearest neighbours are font/COLR and the
   shelved SVGO pick, both different repos and subsystems.
7b. **exclusivity** — PASS. Canonical org resolved (`RazrFalcon/resvg` -> `linebender/resvg`; the move
   would have voided any old-org search). Zero PRs for the feature class; **all 12 remote branches
   enumerated and diffed** — the only one touching my footprint (`push-yxtppvxzozur`, `names.rs`) is a
   `phf_codegen` bump regenerating hash tables. NOTE: PR #1081 (OPEN) fixes filter rotate/skew, so the
   `filter.rs` "TODO: Wrong!" area is exclusivity-dead and deliberately avoided.
8. **defined-behavior** — PASS. W3C CSS Transforms 1 (`transform-box`) and SVG 2 (`vector-effect`);
   repo's own `docs/svg2-changelog.md` lists both as unchecked boxes with spec links.
9. **no-flaky-repo** — PASS, confirmed: base and new each run 3x with identical results.
10. **repo-quota** — PASS. Zero prior resvg submissions from us.

## Environment notes

- **Windows CRLF artifact (local only):** this machine has `core.autocrlf=true`, which checked out
  `crates/usvg/tests/files/*.svg` with CRLF while usvg's writer emits `\n` -> all 31 `write.rs` tests
  failed spuriously. Fixed locally with `core.autocrlf=false` + re-checkout; suite then 100% green.
  This is a checkout artifact, NOT a repo defect, and does not affect the Linux Docker image.
- Baseline: 1731 integration + 31 write + 28 parser + 2 lib = **1792 green, ~85s, fully offline**.

## Attempt history

- **R0 (design).** DESIGN.md produced and self-audited; all Section 14 boxes and all Phase-5 buckets
  green. Proceeding to implementation.

- **R1 (implementation).** Built the four-part feature (see `DESIGN.md § 12a`). Full workspace suite
  green with the solution applied (1848 passed / 0 failed), both apply orders clean, both patches
  reverse cleanly, flakiness 3x identical, behavioural fail-on-base proven with existing API only.

## Findings during implementation

1. **My own reference had the exact bug the design predicted.** After rebuilding a group's transform
   for `transform-box`, the child's `abs_transform` was updated but its CACHED `abs_bounding_box` was
   not, so the transform read correct while the bounds silently lied (`(80,10)` instead of `(15,5)`).
   Fixed by extracting `Path::compute_bounding_boxes` and refreshing cached absolute geometry in
   `reset_abs_transforms`. This is trap #1 from the matrix, and it biting the author is good evidence
   it will bite solvers.
2. **Two of my hand-computed test constants were wrong**, not the implementation: the nested fill-box
   case is `(-5,-5,20,20)` (origin `100% 100%` of a `(5,5,10,10)` box gives `2p-15`, then `translate(5,5)`
   gives `2p-5`), and the skew case is `x≈1.586, w≈20.828` once miter-join offset-line intersections
   are computed rather than eyeballed. Both were re-derived by hand and only then accepted.
3. **`scale(0)` drops the element entirely**, so the non-invertible branch had to be reached with a
   genuinely singular but non-zero matrix (`matrix(1,1,1,1,0,0)`), which usvg does keep.
4. **The other `vector-effect` values are NOT usable.** `non-scaling-size`, `non-rotation` and
   `fixed-position` are named in the SVG2 grammar but the spec never defines them (confirmed against
   the W3C text). Implementing them would be an underspecified gamble, so they are deliberately
   excluded and the description pins any non-`non-scaling-stroke` value to `None`.

## ⚠ OPEN ITEM 1 — effective LOC (needs a user ruling)

`human-effective` is **277** across **9 files** (397 raw). Two live rule readings conflict:

- `CLAUDE.md § RULE UPDATE 2026-07 (SPRINT)` — the newest admin block — sets the long-horizon floor at
  **>=250 effective LOC / >=2 files / >=40 solver messages**. 277 **clears** this.
- The older `HARD RULE — Effective LOC floor` section (and the hook's default target) says design to
  **>=450** with a **400 platform auto-block**. 277 does **not** clear that.

I did not pad to close the gap, because padding is itself a documented reject cause. The honest
position is that this feature's irreducible logic is ~277 effective LOC. Options:

1. **Submit as is** — valid if the sprint floor governs (and the platform's own Submission-criteria
   panel is the stated oracle for per-assignment bars).
2. **Expand once more** with the remaining same-theme item from the repo's SVG2 gap list
   (`symbol` `refX`/`refY`, gap-list line 43) plus `use`-element `transform-box` wiring — realistically
   +60-90 effective, so ~340-370: still short of 400.
3. **Shelve and re-pick** a feature whose irreducible logic is already 400+, per Gate 4 (LOC-CEILING).

Recommendation: **option 1**, and verify the bar on the platform's criteria panel before submitting.

## ⚠ OPEN ITEM 2 — Dockerfile not built locally

The Dockerfile follows the canonical 2026-07 Rust pattern (`olympus-base-rust` + `cargo install
cargo2junit` + `cargo fetch --locked` + `cargo build --workspace --locked`, no chmod of `/root`), and
`test.sh` was validated locally end to end with the real `cargo2junit` (base XML aggregates 1792 cases
across 5 targets; the build-failure fallback fires correctly). **The image itself was NOT built**:
Docker Desktop's Linux engine would not start in this environment
(`npipe:////./pipe/dockerDesktopLinuxEngine` never appeared). To verify:

```bash
cd Task69/worktrees/resvg && docker build -t resvg-ref .
docker run --rm --network none --user 1000:1000 -v /tmp/out:/out resvg-ref \
  bash -c "/app/test.sh --output_path /out/base.xml base && /app/test.sh --output_path /out/new.xml new"
grep -c '<testcase' /tmp/out/*.xml
```

## Local environment notes (not repo defects)

- `core.autocrlf=true` produced CRLF checkouts; normalised to LF. A normalisation pass briefly
  corrupted 103 binary PNG fixtures and 6 CRLF-committed licence files; all were restored from git and
  `git diff` now shows **only** the 9 intended source files.
- Exporting a POSIX `TMP` (`/e/tmp/build`) broke MSVC `link.exe` with LNK1201; a Windows-style
  `E:\tmp\build` fixed it. Not a disk-space problem and no user files were deleted.

## R2 — AI quality review response (2026-08-18)

Review verdict: "Problem and tests are good quality", 3/4 checks OK, one WARNING on coverage
(no test leakage, behaviour-focused, sanity all OK). Both named gaps were real, so both were fixed
rather than contested:

- Added 4 tests for `pathLength` on a `textPath` start offset (described but previously untested),
  using the repo's own font-loading pattern. Includes the fixed-point case where the declared length
  EQUALS the real length and must therefore change nothing.
- Added non-inheritance tests for `transform-box`, `pathLength` and the marker reference keywords, so
  every clause of "None of these attributes is inherited" now has its own discriminator.

New tests 55 -> **62**. No solution change was required (the reference already handled all seven
cases), and no meta.md change was required (both behaviours were already stated). Full matrix,
flakiness (3x) and regression checks were all re-run and are green.

## R3 — coverage suggestions (advisory) — all 4 adopted, 2 were real spec bugs

Treated the four "advisory" items as real review, and two of them caught DESCRIPTION defects that
would have been fairness/FP problems in a batch:

1. **"Nearest nested viewport"** — meta.md said the stroke is generated in "the coordinate system of
   the nearest viewport". Probing proved otherwise: a nested `<svg viewBox>` is accumulated into
   `abs_transform` exactly like a group transform, so the stroke is generated in the OUTERMOST
   coordinate system. That matches SVG2's "host coordinate space" wording, so the implementation was
   right and the prose was wrong. Reworded; added 3 tests pinning nested-viewport behaviour for both
   the stroke and `pathLength`.
2. **"Singular-transform absolute fallback"** — meta.md claimed both local and absolute stroke bounds
   fall back to the fill bounds under a non-invertible transform. Only the local ones do. The
   absolute bounds are the stroke of the collapsed geometry, `(1.2929, 1.2929, 9.4142, 9.4142)`,
   which I re-derived by hand (the rect collapses to a 45-degree line, so a half-width of 1 offsets
   by 1/sqrt2 per axis) before accepting it. Sentence corrected, test asserts the derived values.
3. **"Invalid pathLength across textPath"** — added zero and negative declared-length cases.
4. **"TransformBox resolved API"** — meta.md named `TransformBox` and its five variants but nothing
   tested them, i.e. over-specification. Added a real `Group::transform_box()` accessor and 5 tests
   (default, each keyword, both aliases, invalid-keyword fallback), and stated the invalid-value rule
   in meta.

Net: tests 62 -> **72**, effective LOC 277 -> **282**, meta.md 367 -> 405 words (longest paragraph
100, ASCII clean). Full matrix, 3x flakiness and the regression suite were all re-run green.

**Lesson worth keeping:** both prose bugs were of the class the FP guidance names - a rule with two
defensible readings that "costs nothing today". Neither was caught by my own FP self-audit because
in each case the reference happened to be the more spec-correct side; only writing the test for the
sentence AS WRITTEN exposed the divergence.

## R4 — coverage suggestions (advisory) — all 4 adopted; #1 closed a real FP hole

1. **Rendered non-scaling strokes.** The most important of the four, and not advisory in effect: the
   solution modifies the renderer, yet nothing tested it, so a solver could have gotten every bound
   right without ever painting a correct stroke and still passed. Added a SECOND new test target
   (`crates/resvg/tests/painted_frames_a9cf3f.rs`) that renders to a pixmap and counts painted pixels:
   a vertical line under `scale(4,1)` paints exactly 2 px (cols 39-40) with the effect and 8 px
   (36-43) without. Plus uniform scale, skew and rotation cases. `test.sh` new mode now runs both
   targets; base mode is unaffected because it names its targets explicitly.
2. **Nonzero marker viewBox origins.** Added `viewBox='10 20 20 20'`, so the keywords must use
   min and min+size rather than 0 and size.
3. **`TransformBox` + non-scaling `StrokeBox`.** The old test used a translation, for which the
   reference box cannot change the transform — genuinely weak coverage of the headline interaction.
   Replaced with a scale-with-percentage-origin case that separates all three readings
   (-38.667 / -32 / -40), each hand-derived.
4. **Curved `pathLength`.** Added a circle and a bowed cubic so the arc-length path is exercised
   beyond straight segments.

Tests 72 -> **82**. Solution LOC unchanged (282 effective / 9 files) since three of the four were
test-only; the renderer was already implemented, it simply had no proof.

**Lesson worth keeping:** across R3 and R4 the review found (a) two prose claims that contradicted the
implementation, (b) a named public type with no assertion behind it, (c) a composition test whose
setup made the interaction unobservable, and (d) an entire modified subsystem with zero tests. All
four are FP-shaped: each would have let a wrong or partial solution pass. The generalisable check is
"for every file the solution touches, and every sentence the description makes, name the test that
would fail if it were wrong" — the renderer and the translation-only composition test both fail that
question immediately.

## R5 — Test Fairness FAIL (7 of 82) — both causes fixed, no contest

The verdict was correct on both counts and neither was contested.

**Six raster-coupled render tests.** I had pinned exact alpha-thresholded pixel counts. The prompt
fixes the stroke WIDTH geometrically; it says nothing about tiny-skia's sample placement or coverage
threshold, and no repo assertion establishes those values. Rewritten so every assertion compares two
measurements taken the same way (so the threshold cancels): non-scaling width is INVARIANT to the
transform (+/-1), the default stroke widens with scale, the effect is always narrower than the default
under the same transform, and the band stays centred on the transformed geometry. Rotation and skew
pixel tests were dropped outright - a horizontal scanline through a rotated band measures
width/cos(theta), so those counts were projection artefacts, not the property under test. Rotation and
skew stay covered by the bounds tests, which the reviewer rated fair.

**The transform-origin ambiguity was my third prose bug of this kind.** meta.md said absolute offsets
are "unaffected by the choice" of reference box, while the code (and CSS Transforms) measures the
origin FROM the box corner. The implementation was right; the sentence was wrong. Reworded so one
reading survives, and renamed the test to match.

Tests 82 -> 83. Solution LOC unchanged (282 effective / 9 files) - every change was test-side or prose.

**Pattern now confirmed three times (R3, R4, R5).** Every fairness/coverage finding in this submission
traced back to one of two authoring errors, never to the implementation:
1. a description sentence that did not match the code (nearest-vs-outermost viewport; both-vs-local
   singular fallback; absolute origin), and
2. a test that pinned something the description never promised (raster pixel counts) or that could not
   observe what it claimed (the translation-only composition test).
The cheap guard for (1) is to write the test for the sentence AS WRITTEN and see if it passes; for (2),
to ask what the assertion would still catch if the underlying library changed its internals.

## R6 — coverage suggestions (advisory) — all 3 adopted

1. **pathLength under non-uniform transforms** — the best discriminator in the suite. A circle under
   `scale(4,1)` is an ellipse measuring 171.59, which is not 4x (251.3), not 1x (62.84), not
   sqrt(det)=2 (125.7) and not the mean scale (157.1); Ramanujan's approximation independently gives
   171.57. Any "scale the local length by one factor" implementation dies here. Skew added as a
   relational companion.
2. **Writer round-trip for transform-box / pathLength** — both are resolved INTO the tree, so
   re-emitting them would double-apply on re-parse. Now asserted that the writer's output re-parses to
   the same dashes and the same bbox, with a meta sentence stating the rule. This is a genuine trap
   for a solver that "helpfully" serializes pathLength next to the already-scaled dashes.
3. **Marker keyword axes independently** — mixed keyword/numeric cases so paired-keyword-only handling
   fails.

Tests 83 -> **88**. Solution LOC unchanged (282 effective / 9 files) — all three were test-side, plus
one meta sentence.

## R7 — coverage suggestions (advisory) — all 3 adopted

1. **Resolved-attribute serialization** — now asserted directly (neither `pathLength` nor
   `transform-box` appears in writer output), not only via the geometry round-trip.
2. **Dash offset in outer stroke space** — a real co-assertion gap: the offset had only been tested in
   user space and the viewport factor only on the dasharray, so an implementation could have scaled
   one and not the other. Now pinned together: 320/160 in user space, 640/320 under
   non-scaling-stroke (perimeter 3200 -> 6400, so 6.4x not 3.2x).
3. **Raster rotation/skew** — re-added, but as invariance and ordering instead of the pixel counts I
   was told off for in R5. Non-scaling painted AREA is unchanged by rotation (80 vs 80, within 1/8),
   and the effect paints strictly less ink than the default under rotation+scale (80 vs 168) and
   skew+scale (115 vs 176). Worth recording: pure rotation CANNOT discriminate, because it is a rigid
   motion and both paths paint the same 80 pixels - which is precisely why the R4 scanline-count
   version was unsound, and why the R5 verdict to drop it was right.

Tests 88 -> **93** (84 usvg + 9 render). Solution LOC unchanged (282 effective / 9 files) — all
test-side.

## R8 — Test Fairness FAIL (2 of 93) — writer omission policy, now stated

Both flagged tests were about the same unstated thing: whether the writer omits `vector-effect` when
it resolves to `None`. meta.md said only "The writer emits the attribute again", which reads as
unconditional and directly contradicted the test that requires an explicit `none` to be dropped. The
implemented policy is right and matches the repo's own writer style (ShapeRendering and PaintOrder are
both emitted only when non-default), so I stated the rule instead of deleting the tests:

> "The writer emits the attribute only while the effect is in force, so a path that resolves to
> `None`, whether the attribute was absent, `none` or unrecognised, is written without it."

All four advisory items adopted as well: per-axis invalid marker keyword fallback, `stroke-box` on a
fill-only element coinciding with `fill-box`, a nested viewport with translation AND a nonzero viewBox
origin (scale 10, translate (-30,-40), stroke bounds (29,19,42,42) - hand-derived), and the writer's
treatment of an unrecognised value.

Tests 93 -> **97**. Solution LOC unchanged (282 effective / 9 files).

**Running tally of what review has actually caught (R3-R8):** four description sentences that did not
match the implementation (nearest-vs-outermost viewport, both-vs-local singular fallback, absolute
transform-origin, writer omission policy), one named type with no assertion behind it, one test whose
setup made its own claim unobservable, one modified subsystem with no tests at all, and one over-
pinned raster oracle. Not one finding was an implementation bug. The recurring authoring error is
prose drifting from code - and the cheap detector remains: write the test for the sentence AS WRITTEN
and see whether it passes.

## R9 — coverage suggestions (advisory) — both adopted

1. **Element-local transform** — a genuine gap: every non-scaling-stroke test put the transform on an
   ancestor `<g>`, never on the element itself, despite the description saying "the element and its
   ancestors". Added the own-transform case (same bounds as the ancestor form), a relational
   equivalence between the two, and a combined own+ancestor case that accumulates to the same net.
2. **Marker viewBox midpoint with nonzero origin** — `center` had only been tested against a
   viewBox-less marker (origin 0). With `viewBox='10 20 20 20'` it must resolve to origin+half
   (20,30) -> box (15,15,10,10); a half-size-only implementation gives (20,25).

Tests 97 -> **101**. Solution LOC unchanged (282 effective / 9 files).

One process note: the validation sweep produced a single exit 127 (fork failure) on a cell that
ORDER 2 ran successfully. I re-verified that cell directly and then three more times rather than
reporting green off a flaky observation - four clean runs. Same environment instability as Round 2.

## R10 — coverage suggestions (advisory) — all 3 adopted

1. **Nonzero absolute transform-origin** — the old test used only `0 0`, proving the corner shift but
   not addition. `transform-origin='3 4'` gives fill-box `tx=-13,ty=-14` (corner 10 + 3/4) and
   stroke-box `tx=-11,ty=-12` (corner 8 + 3/4).
2. **Malformed pathLength** — `abc`, empty and `nan` are ignored like a missing declaration; added a
   companion test that `1e3` still parses as 1000, so the fix cannot be an over-broad rejection.
3. **Rendering of transform-box** — the renderer was only exercised for `vector-effect`. Two painted
   tests added as geometry, not pixel counts: fill-box rotation is centroid-preserving (29.5,49.5,
   same as untransformed) while view-box swings the shape to (49.5,29.5); both preserve area.

Tests 101 -> **106** (95 usvg + 11 render). Solution LOC unchanged (282 effective / 9 files).

## R11 — coverage suggestions (advisory) — both adopted

1. **Degenerate / empty reference boxes** — a real hole: every transform-box test used a positive-area
   box. Zero-height geometry with `fill-box` resolves to corner-plus-half-of-zero (20,10) -> `tx=-20,
   ty=-10`, stays distinguishable from the `view-box` result (`-50,-50`), and a childless group keeps
   a finite `tx=ty=0` rather than NaN.
2. **Round-trip after invalid declarations** — `pathLength='abc'` and `transform-box='padding-box'`
   are ignored, not written back, and the geometry survives the round-trip unchanged.

Tests 106 -> **111** (100 usvg + 11 render). Solution LOC unchanged (282 effective / 9 files).

**Environment lesson worth keeping:** ORDER 2's base cell failed with `E0786 invalid metadata files
for crate tiny_skia`. That was a corrupted target directory - truncated `.rmeta` files written by the
earlier rustc STATUS_STACK_BUFFER_OVERRUN crashes - not a patch defect. `cargo clean` (8671 files,
5.6 GiB) plus a 1m52s rebuild made the whole matrix green. On this machine, after any rustc crash the
target dir must be cleaned before a validation result means anything; twice now I have chased an
"exit 101" that was purely build-cache damage.

## R12 — Test Fairness FAIL (1 of 111) — unstated empty-box fallback

The flagged test pinned `tx == ty == 0` for an empty `fill-box` group. Correct call: neither the
description nor the repo defines a fallback when an element has no object bounding box
(`calculate_bounding_boxes` returns `Option<NonZeroRect>`), so skip / ViewBox / zero-box are all
defensible and the test was pinning my implementation's choice. Removed the zero-translation
assertion; the test now asserts only that all six matrix components are FINITE, which holds under
every reading while still guarding against NaN. I deliberately did NOT add a meta sentence - defining
an empty-box fallback would be spec-lawyering over an edge case with no practical consequence.

All three advisory items adopted: marker aspect-ratio (`none` gives 20x10, `meet` gives 20x5, both
anchored at x=10, and xMidYMid == xMinYMin because the ref point rides the same viewBox transform as
the content); StrokeBox cap/join extents (butt `-10` vs square/round `-8`; sharp miter
`-8.211,-5.528`, hand-derived from the 26.565-degree half-angle); and multi-subpath `pathLength`
(700 total -> dashes 70, versus ~101.6 if MoveTo gaps were counted).

Tests 111 -> **115**. Solution LOC unchanged (282 effective / 9 files).

## R13 — coverage suggestions (advisory) — all 3 adopted; one found a FIFTH prose gap

1. **Transformed textPath.** The suggestion assumed a user-unit `startOffset` uses the same factor as
   dashes. It does not, and should not: the reference path's own transform IS counted (scale(2) takes
   800 -> 1600, so a 10-unit offset becomes 160) but `vector-effect` on it does not apply, because a
   textPath offset is a layout distance along a guide path rather than a stroking concern. My meta's
   closing sentence implied otherwise, so I scoped the stroke-space rule to dashes and stated the
   textPath rule explicitly. Three tests added.
2. **Nested viewport rendering.** Added a raster test through a real nested `<svg viewBox>`: 20 painted
   columns without the effect, the declared 2 with it (matching the unnested case within 1px), centred
   on the mapped geometry. Relational, so no AA convention is pinned.
3. **Mixed transform-origin units.** `'3 50%'` gives `tx=-13` (corner + absolute 3) and `ty=-15`
   (corner + half the height), so each axis resolves independently.

Tests 115 -> **120** (108 usvg + 12 render). Solution LOC unchanged (282 effective / 9 files).

**Prose-drift tally is now five** (nearest-vs-outermost viewport, both-vs-local singular fallback,
absolute transform-origin, writer omission policy, textPath length scope). Every one was a sentence
that over-generalised a rule the code applied more narrowly. The detector that would have caught all
five up front: for each rule, ask "which of the four features does this sentence govern?" and write it
scoped, rather than stating it once and letting it appear to cover everything.

## R14 — coverage suggestions (advisory) — both adopted; one needed a SOLUTION fix

1. **CSS presentation syntax — a real registration gap, not just missing coverage.** The suggestion was
   posed conditionally, and checking it found an inconsistency: `VectorEffect` was already in
   `is_presentation()` but `TransformBox` was not, even though `Transform` and `TransformOrigin` are
   both in that list AND in `is_non_inheritable()`, and `transform-box` comes from the same CSS spec.
   So `style='transform-box:fill-box'` silently did nothing. Registered it exactly like its siblings
   (+2 lines). All three routes - attribute, `style`, stylesheet - now agree for both properties, the
   non-inheritance tests still pass, and the 1792-case baseline is untouched. Meta states the rule.
2. **Signed dash offset.** `-50` scales to `-160` in user space and `-320` under non-scaling-stroke,
   so the sign survives both factors.

**meta.md was over the hard cap.** The accumulated clarifications had reached 533 words against a
500-word limit. Condensed to 455 words by tightening prose only, verifying every rule is still stated
(each has a test behind it now). This is worth noting as a process risk: fourteen rounds of "add one
clarifying sentence" silently walked the description past a hard limit, and nothing flags it except
counting.

Tests 120 -> **123** (111 usvg + 12 render). Solution now **10 files / 284 effective LOC**.

## R15 — Test Fairness FAIL (1 of 123) — empty-box test deleted, not re-weakened

The same test was flagged again in its weakened finiteness-only form, on the ground that even a
"no NaN" policy is author-selected when the description never defines how `transform-box` resolves
with no object bounding box. That is right, and no assertion strength fixes it: the test existed only
to pin behaviour for an unstated scenario. I DELETED it rather than spec-lawyering an empty-box rule
into meta for an edge case with no practical consequence. Nothing stated loses coverage - the
degenerate zero-height box is still covered by two tests the reviewer rated fair.

Lesson: when a test's only justification is robustness for a scenario the description does not
mention, weakening the assertion does not make it fair - the scenario itself is the problem. I should
have deleted it in R12 instead of trimming it.

Advisory adopted: **CSS cascade precedence**. Measured it rather than assuming - precedence is exactly
standard CSS (presentation attribute < stylesheet < inline style) for both properties, including
explicit `none`/`view-box` overrides. Three tests added and meta now states that the usual cascade
order settles a disagreement.

Net tests 123 -> **125** (removed 1, added 3). meta.md 468 words. Solution unchanged (10 files /
284 effective).

## R16 — coverage suggestions (advisory) — both adopted

1. **Ignored `pathLength` and the dash offset** — a real co-assertion gap: the ignored-declaration
   tests covered the dash array and the textPath offset but never the dash offset, so an
   implementation could have left the array alone and still scaled the offset. Now pinned at 50 for
   missing/zero/negative/malformed, and 160 for a valid 1000.
2. **CSS invalid values and non-inheritance across sources** — invalid `vector-effect` -> `None` and
   invalid `transform-box` -> `view-box` through attribute, inline `style` and stylesheet alike; and a
   stylesheet selector on an ANCESTOR does not reach the child for either property. Non-inheritance
   holds through the cascade, not only for XML attributes.

No meta change needed - all three rules were already stated. Tests 125 -> **129** (117 usvg + 12
render). Solution unchanged (10 files / 284 effective).

## R17 — Verify Solution FAIL — three render tests did not require the solution

Three painted tests passed on base: a pure default-stroke control, a rotation-invariance that is true
of plain strokes too (rotation is a rigid motion), and a centring claim true of any stroke. Deleted the
control; added a discriminating co-assertion to the other two (non-scaling area far below the plain
area; painted band equals the declared width).

**The real lesson is about my validation method, not the tests.** I had been reading `./test.sh new`
exit 101 on base as proof that the new tests fail there. It proved no such thing: the usvg target
compile-fails on base and sets the exit code by itself, which masked that the resvg render target
compiles fine on base and that three of its tests passed. An aggregate exit code cannot answer a
per-test question. Correct check, now run: revert the solution and run EACH new target on its own,
confirming `0 passed` - the render target reports 0 passed / 11 failed on base.

This also explains why the issue survived sixteen review rounds: every earlier fairness pass reasoned
about whether a test was *fair*, and none of them re-ran the suite against base per target.

Tests 129 -> **128** (117 usvg + 11 render). Solution unchanged (10 files / 284 effective).

## R18 — coverage suggestions (advisory) — both adopted

1. **CSS importance and specificity** — `!important` in a stylesheet beats both an inline style and a
   presentation attribute for either property; and specificity beats source order, with the `#id`
   selector winning in BOTH declaration orders (that reversal is the discriminator - a last-wins
   implementation would flip). No meta change: both are part of "the usual cascade" already stated.
2. **`TransformBox` accessor through CSS** — the accessor, not just the geometry, now reports
   `FillBox` for an inline style and a stylesheet, and `ViewBox` when neither supplies it.

Tests 128 -> **133** (122 usvg + 11 render). Solution unchanged (10 files / 284 effective).

Fail-on-base re-verified with the R17 per-target method rather than an exit code: render target
0 passed / 11 failed on base, usvg target 57 compile errors. Every new test requires the solution.

## R19 — coverage suggestions (advisory) — both adopted

1. **Percentage dash distances** — `10%` on a 1000x1000 viewport resolves to 100 (the SVG normalized
   diagonal equals the side for a square viewport), and `pathLength` then scales the RESOLVED value:
   `[320,320]` / 160. Added a meta clause, because the textPath rule is explicitly limited to user
   units while the dash rule is not, and leaving that asymmetry implicit is the same prose-drift class
   caught five times before.
2. **Negative-coordinate reference boxes** — offsets add to a negative corner correctly: fill-box
   `'0 0'` -> tx 130 (viewBox translate 100 + 30), `'50% 50%'` -> 120/115, `'3 4'` -> 127/116,
   stroke-box `'0 0'` -> 132/122 off the `(-32,-22)` stroke corner. All hand-derived.

Tests 133 -> **135** (124 usvg + 11 render). meta.md 487/500 words. Solution unchanged.
Fail-on-base re-verified per target (render 0/11 pass, usvg 57 compile errors).

## R20 — coverage suggestions (advisory) — both adopted

1. **Percentage dashes + declared length + transformed non-scaling stroke**, all in one non-square
   800x600 fixture: `10%` -> 70.7107 (a tenth of the normalized diagonal 707.107, NOT of the 800
   width); `pathLength='100'` on a 1200 perimeter -> 848.528; wrapping in `scale(2,1)` leaves it there
   (user space); adding the effect re-measures in the viewport (perimeter 1721.11) -> 1217.009. The
   848.528 vs 1217.009 pair is the user-space/viewport-space discriminator after a percentage has
   already resolved. Every factor hand-checked.
2. **Singular transform rendering** — at raster level the contrast is absolute: the default stroke
   paints 0 pixels under `matrix(1,1,1,1,0,0)` (its outline is built in the collapsed space), the
   non-scaling stroke paints 22. Complements the existing tree-bound test and fails cleanly on base.

No meta change - both follow from already-stated rules. Tests 135 -> **137** (125 usvg + 12 render).
Fail-on-base re-verified per target (render 0 passed / 12 failed).

## R21 — Solution Quality PASS; the 2/3 code-quality blemish fixed

The single criticism - a bespoke `transform-box` offset converter duplicating unit logic with
hardcoded 96dpi constants - was fair, and it hid a real bug: my helper treated `em`/`ex` as raw
numbers, so a font-relative `transform-origin` was wrong. It now delegates every non-percentage unit
to the parser's own `convert_length(.., UserSpaceOnUse, state)`, keeping only the percentage case
locally (the reference-box size is feature-specific). That removes the duplicated table, honours the
configurable dpi, and routes `em`/`ex` through `resolve_font_size`.

With `font-size='20'` and a fill-box corner at 10, `1em 0` now gives tx -30 (was -11); absolute units
are unchanged but now dpi-driven. One test pins the font-relative and absolute cases. No `96.0`
remains in solution.patch.

Lesson: a "minor maintainability" note can be load-bearing. Re-implementing a conversion table instead
of reusing the repo's own path did not just duplicate code - it silently dropped the font-size input
that the real path supplies.

Tests 137 -> **138**. Solution 10 files / 288 effective.

## R22 — Coverage Suggestions (3): one real gap, two already covered

Probed all three before writing. Marker keyword + `markerUnits='strokeWidth'` and singular-transform
`pathLength` were both already implied by the description, and I added tests for them as composition
coverage. The empty-reference-box case was a genuine hole.

That third one asked back for coverage Test Fairness had rejected twice as an unstated policy. The
suggestion's own wording resolved the conflict: it asked me to *document* the intended fallback, so the
rule goes in the prompt first and the test then asserts something stated. meta gained one sentence -
"An element with no geometry has an empty box at the origin" - paid for by tightening the opener.
487 -> 495 of 500 words.

Worth separating: geometry that is merely zero-sized never needed a new rule. "Every offset starts at
that box's own corner, and a percentage also resolves against its size" already determines it. Only the
no-box-at-all case was undefined. I also checked whether a fully collapsing transform creates an
undefined zero-length dash and it does not - usvg drops the path outright - so I added no policy there.

Lesson: when a coverage suggestion and a fairness rejection point at the same test, the fix is a prompt
sentence, not a deleted test or a silently re-added one. And probe the degenerate case before writing a
rule for it; two of the three "missing policies" here turned out to be consequences of sentences meta
already had.

Tests 138 -> **143**. Solution unchanged at 10 files / 288 effective.

### R22 addendum — the comment scan found a real bug, not a style nit

`// TODO: avoid re-alloc` showed up twice in added lines where base has it once. The comments were
relocated repo text, so the hit looked cosmetic. It was not.

Base computed the skew-transformed path once and reused it for both absolute bounding boxes. My split
into a fill branch and a stroke branch - needed because non-scaling-stroke routes the stroke box
differently - made the ordinary skewed path clone the geometry twice. That is the precise re-alloc the
original TODO warns about, doubled, on the default code path.

Hoisted the transformed path into a single `Option` borrowed by both branches. One clone again, each
original comment present exactly once, zero authored non-doc comments. Effective LOC 288 -> 283; I am
reporting the smaller number rather than keeping a redundant clone to protect a LOC figure.

Lesson: run the mechanical comment check even when you are confident the comments are relocations. The
duplicate-comment signal was a proxy for duplicated *code*, which is the thing that actually mattered.

## R23 — Coverage Suggestions (3): all three already determined by the prompt

Probed before writing, again. All three were consequences of sentences meta already carries, so no prose
changed this round.

The `inherit` suggestion was the one worth thinking about, because it was conditional - *if* explicit
CSS `inherit` is meant to follow standard semantics. It is not: usvg implements no CSS-wide keywords
for these properties, so `inherit` is an unrecognised value and falls back exactly like garbage does.
meta already says "any other value falls back to `ViewBox`" and "any other attribute value means
`None`". That makes it a strong discriminator rather than a gap - a solver who wires in a general CSS
engine gets it wrong, and the prompt already says which way it goes.

For the marker placements I asserted a rotation-invariant instead of rotated bounding boxes: with
`refX='center' refY='center'` the marker centre lands on the vertex at start, mid and end no matter what
`orient='auto'` does. That survives any reasonable implementation of the rotation.

The render-level dash test needed the most care, because it is the same shape that slipped past me at
R17 - a render test on a target that compiles on base. Confirmed directly this time that the test
carries a `<failure>` on base and that the render target is 13 of 13 failing.

Tests 143 -> **148**. Solution byte-identical (md5 unchanged): 10 files / 283 effective.

## R24 — Solution Quality PASS (2/3, 2/3): both criticisms reproduced as real bugs

I reproduced both before changing anything, and both were correct.

The serious one: `reset_abs_transforms` refreshed leaf paths and recursed into child groups, but never
recomputed a nested group's own cached aggregates - and `calculate_bounding_boxes` does not recurse, it
aggregates whatever children already hold. So after a transform-box rewrite the inner group's
`abs_bounding_box` stayed at (-20,-20,40,40) where it should be (5,5,40,40), and the outer group
re-aggregated that stale value. The leaf was correct, which is exactly why my earlier tests missed it.
Fixed by recursing first then recomputing, so nested groups rebuild bottom-up before the parent
aggregates.

I had classed this as a robustness gap when I read the review. It is not - meta says "Changing reference
box keeps the absolute transforms and bounds of the whole subtree consistent", so stale nested bounds
break a documented requirement. The Comprehensiveness deduction was right.

The smaller one: `AId::VectorEffect` sat in the presentation list but not the non-inheritable list, so
`is_inheritable()` reported it inheritable - contradicting my own "None of these attributes is
inherited". Behaviour was right only because I read the attribute directly. Added it next to
`AId::TransformBox`; no behavioural change.

Two of my own mistakes surfaced while writing the regression test. I asserted
`abs_bounding_box == bounding_box.transform(abs_transform)` for all nested groups, which is false under
rotation or skew - the aggregate of children's absolute boxes is tighter than re-axis-aligning the local
box. And I mis-computed a deep origin by hand. Both times the code was right and my test was wrong.

Lesson: a cache-coherence bug that only shows on *aggregate* nodes is invisible to leaf-level assertions.
My earlier fix for this same class refreshed paths and I assumed groups followed; they did not. Assert
the invariant at every level of the subtree, not at the leaves.

Tests 148 -> **151**. Solution 10 files / 287 effective.

## R25 — Test Fairness WARNING: two spec clarifications, both adopted

A warning rather than a fail, and both points were fair. Each described behaviour my tests already pin,
so the prompt had to state it rather than merely imply it.

`inherit` was the substantive one. meta said "None of these attributes is inherited", which describes
the default but not what happens when an author writes `inherit` explicitly. Technically it was already
covered - `inherit` is "any other value" and falls back - but a solver could reasonably treat it as a
CSS-wide keyword the CSS layer resolves rather than as just another value. Now said outright.

The marker point is about ordering: calling the `viewBox` the marker viewport implies, but does not
state, that the keyword resolves there before the aspect-ratio fit, which is exactly what
`marker_reference_keywords_precede_the_aspect_ratio_fit` asserts.

The cost was 27 words against 5 of headroom, so I condensed six sentences and re-grepped all twelve
test-asserted rules out of the finished file to prove none had been dropped. 495 -> 492 of 500.

No code or test change - both were description-side, and both patches are byte-identical to R24.

Lesson: "derivable if you read carefully" is not the bar. Two of my sentences were each one inference
away from the tested rule, and a reviewer flagged both. When a test pins an ordering or a keyword, the
description should name it, not leave it to a chain of reasoning.

## R26 — Solution Quality PASS: one real bug, two false positives

Reproduced all three claims before acting. Only one held up.

Real: `layout.rs` built text decoration paths with `VectorEffect::default()`, so a single
`<text vector-effect='non-scaling-stroke' text-decoration='underline'>` produced `[None,
NonScalingStroke]` - the underline stroke would scale under a scaling ancestor while the glyph stroke
did not. `flatten()` already clones each decoration path to override `rendering_mode` with the
text-level value, so `vector_effect` went in beside it. Three lines, three sites.

False: the claim that `transform-box` is only wired through `convert_group`. The flagged `use_node`
calls state their own purpose in a comment - reading the raw transform to set up clipPath - while the
element's real transform still flows through `convert_group`. Verified behaviourally: `<use>` with
`fill-box` gives tx -20, not the viewport -50. The other sites are `gradientTransform` and
`patternTransform`, which the CSS property does not apply to. I added a test pinning -20 with the box
and -50 without, so it is proven rather than re-argued next time.

False: the text absolute-stroke-bounds claim. The divergence is real under rotation but occurs
identically with no vector-effect present, so it is base usvg text bbox behaviour. Changing it would
alter base semantics for every document for no test-visible gain. Declined on purpose and recorded.

meta gained one clause - "Every path from a `<text>` carries its effect" - so the decoration behaviour
is stated, not inferred. Paid for with two small trims. 492 -> 498 of 500.

Lesson: reviewer claims phrased as "appear likely to" are hypotheses, not findings. Two of three were
wrong here, and the honest response to a wrong one is a test that proves it - not a code change to
appease it, and not silence.

Tests 151 -> **153**. Solution 10 files / 290 effective.

## R27 — T8 failure diagnostics: not applicable as written, one real gap closed

The cited artifact belongs to another submission (`classname="iwe-test"`). Our failures already carry
full libtest output: 13 of 13 `<failure>` elements contain the panic file, line, column and the
assertion's actual values, with zero self-closing generic markers. `cargo2junit` propagates libtest
stdout into CDATA, so nothing is discarded.

Checking it did find a real hole of the same kind, though. When the usvg target fails to compile in base
mode, the resvg target still emits 13 cases, so the existing whole-file fallback never triggers and the
77 rustc errors never reached the XML at all - a grader would see 13 failures and no reason for the
missing 140 tests. `test.sh` now appends a `cargo-build` testsuite carrying those diagnostics, guarded on
`could not compile` so ordinary test failures do not get a spurious compilation entry.

Process lesson worth keeping: I edited `test.sh` and ran the validator before regenerating `test.patch`.
The validator deletes `test.sh` and re-applies from the patch, so my edit vanished and the run silently
validated the old script. The patch is the artifact, not the worktree - always edit, regenerate, then
validate.

## R28 — 0/6 batch fixed to a measured 2/6

The first Nova batch came back 0/6, but every run was a near miss (2 to 8 failures out of 153), so the
problem was just past the solvable edge. Diagnosed before changing anything.

One test blocked **all six**: `a_use_element_measures_against_its_own_reference_box` - the test I added
in R26 to refute a reviewer's claim about `<use>`. meta describes `transform_box()` as an accessor "on a
group" and never mentions `<use>`, so it pinned undocumented behaviour and carried none of the intended
difficulty. Removed.

Two more went. `transform_box_without_an_origin_changes_nothing` actually contradicted my own prose -
meta says an origin of `0 0` sits on the box corner, an absent origin defaults to `0 0`, so the agent's
tx -10 was the reading meta invites while my test demanded 0. And
`painted_non_scaling_stroke_survives_a_singular_transform` blocked 4/6 on one assertion, where meta's
only mention of non-invertible transforms points at bounds falling back rather than at still painting.
I am calling that one what it is: a difficulty reduction, not a fairness fix.

I kept the 3/6 and 2/6 blockers. Both are explicitly stated in meta and are exactly the stated-but-subtle
requirements that should separate agents.

Then I verified rather than projected: re-ran all six agents' own patches against the reduced suite.
Nova_1 and Nova_5 pass 150/150 on their own code; the rest still fail. **2/6 = 33%**, solvable with two
independent passers and under the 40% cap.

Lesson: a defensive test added to answer a reviewer is not free. The `<use>` assertion existed only to
prove a point about a claim I had already disproven by probe, and it went on to block every agent in the
batch. Prove a reviewer wrong in the notes; only add a test if the description actually states the rule.

## R29 — Description Quality PASS: dropped two implementation recipes

Both comments were fair. "Mapped back through the inverse" described a derivation rather than a contract,
and the checker had already confirmed no test requires that formulation. Replaced with what the tests
actually assert: local stroke bounds describe the same outline in the element's own coordinates. The
non-invertible clause still reads correctly, because expressing an outer-space outline locally is exactly
the thing that becomes impossible.

"Resolve into the tree rather than back out" was opaque internal framing. It now names the two attributes
and states the writer requirement outright, which makes the writer test trace to the prompt more directly
than the old wording did.

meta 498 -> 493. No code or test change.

Lesson: over-specification is not only about leaking a helper name. A phrase like "mapped back through
the inverse" reads as prose but is a recipe, and it narrows the space of correct implementations for no
gain, since the tests only ever checked the resulting bounds.

## R30 — Test Fairness FAIL: one circular-convention assertion removed

The single flagged test put `vector-effect='non-scaling-stroke'`, `transform-box='stroke-box'` and
`transform='scale(3)'` on one element. That is circular: the non-scaling stroke box depends on the
absolute transform, and the transform is rebuilt from an origin derived from that box. The expected
-38.6667 is just what my evaluation order produces, and meta never states a rule for the cycle, so it was
not discoverable. Fair call.

Removed rather than documented. The composition stays covered by `stroke_box_uses_the_non_scaling_extent`,
which uses `translate(1,1)` instead of a scale - a translation cannot perturb a non-scaling stroke extent,
so the box is well defined under any evaluation order. That is the fair way to test the same interaction,
and three other stroke-box tests back it up.

Zero cost to difficulty: the two agents it blocked failed 5 and 4 other tests anyway, so 2/6 = 33% is
unchanged. Tests 150 -> 149.

Lesson: when two new features feed each other, the composition test is the one most likely to be unfair,
not the strongest. Break the cycle in the fixture or state the evaluation order - never pin the number
your own implementation happens to emit. Also worth noting the unfair assertion was sitting inside a test
whose other assertion the same report classed as fair, so per-test verdicts can hide a bad assertion.

## R31 — Verify Solution FAIL: synthetic row belonged to no test set

My new-mode fallback emitted `<testcase name="compilation" classname="cargo-build">` when the usvg target
failed to build on base source. The platform IDs tests as `classname.name`, so that became
`cargo-build.compilation` - present in the before-run, impossible in the after-run, therefore in neither
p2p nor f2p. Fair fail. The actual results were already right: baseline 1792/1792, new 149/149.

Fixed by reporting the truth instead of hiding it. The harness now extracts every `#[test]` name from the
two test sources, diffs against what actually ran, and emits a real-named failing case for each test that
could not run. Before-run goes 13 -> 149 cases, all 149 in f2p, zero extras. Diagnostics moved into
testsuite-level system-err.

Lesson: I had verified before-run counts every round and never once compared before-run test NAMES to
after-run test names. Set membership is the thing the gate checks, and a count can be right while the set
is wrong.

Second lesson, from a near-miss in the same round: regenerating test.patch right after validate.sh gave
an 89-line patch with only test.sh, because the restore step (`git reset`) unstages the new .rs files.
Caught it on the line count. Always re-add all three test files post-validation and assert
`grep -c '^+++ b/' test.patch` = 3 - a patch can apply cleanly and still be missing whole files.

## R32 — advisory coverage: added 2, declined 1

Added a CSS-sourced writer round-trip and a marker `slice` fit test. Declined the rendered-text one.

The slice expectation was derived from standard SVG fitting semantics and validated by reproducing the
`none` and `meet` values the existing aspect-ratio test already asserts, so it is externally determined
rather than read off my own output. That is the discipline R30 taught: never pin a number your
implementation happens to emit.

Declined the text one on evidence. Flattened text paths report bboxes in local space, so effect and plain
are indistinguishable there. The Text node's aggregate box does reach viewport space but ignores the
effect and reports a vertical extent inside its own fill box - pre-existing resvg behavior that meta never
describes. Asserting it would repeat the R30 unfairness, so the existing flag test plus the 12 raster
tests remain the coverage.

Both additions gated on solvability: re-ran Nova_1 and Nova_5 against the enlarged suite, both still
139/139 + 12/12, so 33% holds. Tests 149 -> 151.

Process lesson: my agent-check script deleted the test files before verifying its backup existed, and the
backup had silently failed because the script relied on the caller's working directory. It destroyed two
freshly written tests. Patches were never at risk. The script now asserts non-empty backups and aborts
before any delete, and cd's explicitly. Verify the undo path before the destructive step, always.

## R33 — FP: every raster test used a solid stroke

Fair FP. The candidate remaps path geometry for non-scaling-stroke but never transforms paint.shader, so
a gradient- or pattern-painted stroke is sampled in absolute space while defined in local space. All 12
of my raster tests stroked with `stroke='black'`, and solid colour cannot observe that bug, so the suite
paid out on a real rendering regression.

The deeper cause is that meta only ever described the outline - it never said the paint must stay put. So
I fixed both sides, per the FP rule: added "Its paint renders as it would without the effect." (meta 493
-> 499, trimmed three redundant words to stay under the cap), and added a gradient probe that renders the
same pixel with and without the effect and requires them to match.

Measured discrimination: 5 of 6 agents fail it, including Nova_5 which had been a clean passer. Rate goes
2/6 -> 1/6 = 17%. Solvable, and the honest reading is that 1/6 is a floor, not the expected value - every
one of those agents solved against a prompt that never asked for paint mapping. The new sentence should
pull the rate back up, which is why documenting it is both the fairness fix and the solvability hedge.

Lesson: a test block can share a single blind spot. Twelve raster tests looked like broad coverage but all
used a solid stroke, so as a group they tested nothing about paint. When a feature moves geometry between
coordinate spaces, at least one test must use a space-dependent paint.

## R34 — advisory coverage: added both element-kind tests, declined the pattern probe

Added `fill_box_measures_a_text_element` and `fill_box_measures_an_image_element`. Both derive their
expectation from the element's own plain box rather than hardcoding font metrics or image fitting, so they
state the rule instead of a measurement. The image one needed a rewrite: `Image::abs_transform()` folds in
the intrinsic 1x1-to-box fitting scale (got [20,0,0,20,15,10], not [2,0,0,2,-10,-10]), so it cannot
isolate transform-box. Switched to bounding boxes with `preserveAspectRatio='none'`.

Declined the pattern-stroke probe on code evidence, not preference. In resvg/src/path.rs the fix is
`paint.shader.transform(transform)` - one call on the already-built shader - and the pattern branch
constructs `tiny_skia::Pattern::new(...)` into that same field, as do the gradient converters. A pattern
test hits the identical line, so it discriminates nothing the gradient probe doesn't, while pattern tiles
are phase-sensitive under raster sampling and flakiness is a mandatory reject. Bad trade with one passer.

Solvability held: Nova_1 clears 141/0 + 13/0, so 17% is unchanged. Nova_5 also passes both new tests - its
only failure remains the paint mapping, confirming the R33 probe is the sole discriminator and these two
add no difficulty. Tests 152 -> 154.

Lesson: read the implementation before believing a suggested test adds coverage. "Also test patterns"
sounded like obvious breadth until the diff showed one shared line, which turns it into the same assertion
in a more fragile form.

## R35 — two FPs at singular transforms: removed the requirement rather than adding probes

Both FPs sit at the same intersection. Nova_1 rebuilds transform-origin by inverting the element's own
transform and silently drops the origin when inversion fails; Nova_2's transform-box subtree update is
delta-based and stops propagating to descendants when the old absolute transform is singular. Both are
genuine defects against the reference, which composes the origin inline and recomputes top-down and so
never needs an inverse.

I did not add probes for them. The suite was already at 1/6, and both probes hit the exact construct five
of six agents get wrong, so adding them would likely have produced 0/6 - an unsolvable reject. Removed the
requirement everywhere instead:

- dropped the three tests using `matrix(1,1,1,1,0,0)` (`non_invertible_transform_falls_back_to_fill_bounds`,
  `non_invertible_transform_still_strokes_the_collapsed_geometry`,
  `a_declared_length_measures_the_collapsed_stroke_space` plus its helper). Zero singular matrices remain.
- dropped the meta clause "when the absolute transform cannot be inverted only the local bounds do", which
  was the thing making non-invertibility look in-scope while the neighbouring sentences read
  unconditionally. That exact mismatch is what the adjudicator cited.
- added one scoping sentence in the opening paragraph: "You can assume every transform in play is
  invertible." meta 499 -> 496, since the removal freed more than the sentence costs.

Difficulty went down, which was the point: tests 154 -> 151, and the removed non-invertible test had been
blocking three agents. Nova_3 now clears all 138 usvg tests and fails only the R33 gradient probe.

Lesson: when an FP sits on an edge case that is not what the task is actually about, deleting the edge
case beats testing it. A probe converts an unstated requirement into difficulty; deletion removes the
ambiguity outright. Check which of those the task actually wants before reaching for another test.

## R36 — audited the description for remaining FP surface, found one live case

Mapped all 30 meta clauses to enforcing tests. Every clause had a test, which is precisely why the earlier
FPs slipped through - "mentioned but untested" is the wrong filter. The dangerous shape is a clause whose
generality exceeds its test: a universal claim backed by one example.

Three clauses used universal language. I probed each against Nova_1 specifically, because only a passing
agent can produce an FP and Nova_1 is the only passer. Probes lived in scratch test files and were deleted;
I treated a result as a finding only when Nova_1 diverged from the reference.

- "Its paint renders as it would without the effect" - probed pattern and radial gradient. Nova_1 matches
  the reference exactly on both. Safe: the shader transform is one call on paint.shader, so all
  paint-server kinds ride the same line.
- "keeps the whole subtree consistent" - my probe flagged the image wrapper group, but the reference flags
  it identically. That was my probe being naive; an image node legitimately carries its own fitting
  transform. Not a finding.
- "Every path from a `<text>` carries its effect" - **real divergence.** Reference gives
  [NonScalingStroke, NonScalingStroke] for textPath content; Nova_1 gives [NonScalingStroke, None]. Nova_1
  passes all 151 tests while contradicting that sentence, so a textPath probe would have produced the
  fourth FP.

Closed it by removal per the standing instruction: dropped the sentence and dropped
`every_path_a_text_produces_carries_the_effect` with its helper. Verified first that no agent fails that
test, so difficulty is unchanged. meta 496 -> 488, tests 151 -> 150, Nova_1 still 137/0 + 13/0, 17% holds.

Lesson: audit universally quantified words - every, all, never, always, whole. One example test cannot
discharge a universal claim, and that gap is where every FP in this submission has lived. Probe those
sentences against the passing implementation, and always run the same probe on the reference first - a
probe that fails identically on both is a bug in the probe, not a defect in the candidate.

## R37 — differential sweep found a bug in my own reference; fixed and pinned

Built a 214-document differential harness and diffed full resolved state between the reference and Nova_1.
192 identical, 22 divergent, all one root cause: `transform-box` with no `transform-origin` attribute.

Nova_1 was right and my reference was wrong. SVG 2 sets transform-origin's initial value to `0 0`, and
meta already said `0 0` sits on the selected box's corner, so an absent origin must still scale about that
corner. `resolve_transform_in_box` guarded the whole computation behind `if let Some(transform_origin)`,
so an absent origin skipped the reference box entirely.

Fixed with a match over (origin, reference); the (absent, none) arm returns early so the common path is
unchanged and the 1792 baseline is untouched. Pinned with one test asserting both halves, and added one
meta sentence so it traces to prose. Baseline 1792/0, Nova_1 still 138/0 + 13/0, rate holds at 1/6, LOC
290 -> 296.

Two lessons. First, a differential sweep beats hand-picked probes: I had already probed three universal
clauses by hand and found one issue, then the sweep found a fourth I would not have guessed, in a case I
had actively decided not to test back in R28. Second, when a sweep shows candidate-vs-reference
divergence, do not assume the candidate is wrong - check the spec. Here the passing agent was correct and
the reference carried the defect.

## R42 — Description Quality PASS: scope note reworded

Reworded the scope sentence to "You can ignore non-invertible transforms and `<use>` instances for this
change." (meta 499 -> 493). The old phrasing read as solver bookkeeping; fair call.

Two things the rewrite had to keep, and does. It still removes both requirements - non-invertible
transforms and `<use>` are the FP classes closed in R35 and R38, and if either drifts back into scope a
passing agent that mishandles them is an FP again. And it stays phrased as permission rather than
behaviour, which is the R39 lesson: "none of this covers `<use>`" got read as "transform-box has no effect
on `<use>`", a claim my own reference violates. "You can ignore" cannot be read that way.

Checked the suite contains nothing contradicting the exclusion: no singular matrices, no `<use>` elements,
no non_invertible tests. Prose only, patches untouched.

## R43 — 0/10 batch: one test held all the difficulty; clarified rather than removed

Fresh 10-run batch came back 0/10. Nine of ten failed exactly one test,
`a_reference_box_without_an_origin_uses_its_corner`, and nothing else. Graders all marked the prompt clear
and the tests deterministic, so it is fair - agents just miss the default-origin rule.

That created a cliff: keep the test and it is 0% (unsolvable reject), remove it and it is 9/10 = 90%
(too-easy reject), because nothing else in the suite discriminates for this pool. Removing the requirement
would have deleted the problem rather than easing it.

Kept the requirement and removed the inference instead. The rule used to be split across two sentences an
agent had to compose ("an origin of 0 0 sits on the box corner" plus "with no transform-origin the offset
is 0 0"). Now it says outright: "A missing `transform-origin` is `0 0`, so it too sits on that corner."
Every failing run had implemented the opposite of that derivation, scaling about the viewport origin.

meta 493 -> 498. Test and solution untouched, so the rule is still enforced and no FP surface opens.
Cannot verify the rate change from here - that needs another platform batch.

Lesson: when one test blocks nearly every agent, check whether the suite has any other discriminator
before removing it. Here it had none, so removal would have swung 0% straight to 90%. The instrument that
targets the middle is prompt clarity, not deletion.

## R50 — alignment warning: widened the writer sentence, left the percentage wording alone

Two gaps flagged; only one was real.

The writer sentence promised not to re-emit a *resolved* pathLength/transform-box, while
`an_ignored_declared_length_round_trips_unchanged` and `an_ignored_reference_box_round_trips_unchanged`
assert an *invalid* one is omitted too. Undocumented requirement, same shape as the earlier FPs. Sentence
now reads "resolved or ignored". meta 495 -> 497.

Left the percentage dash wording as is. The only test that exercises it uses a 1000x1000 viewport, where
width, height and the normalised diagonal all equal 1000, so every standard reading yields the same 100.0
the test asserts - the ambiguity is unreachable. Adding "diagonal" would also have been inaccurate, since
the SVG rule is sqrt((w^2+h^2)/2), not the raw diagonal.

Lesson: when a reviewer flags an under-specification, check whether a test can actually distinguish the
readings before writing prose to close it. Here one gap was reachable and one was not, and "fixing" the
unreachable one would have put a wrong statement in the prompt.
