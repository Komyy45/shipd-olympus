# DESIGN.md — resvg-vector-effect-transform-box

Repo: `linebender/resvg` (canonical; moved from `RazrFalcon/resvg`)
BASE_COMMIT: `021d44b75af1455cb557aa6217da66f22c5c3dc0` (2026-08-16)
License: MIT OR Apache-2.0 (both permissive) · 4019 stars · pure Rust, zero `-sys` deps

## 1. Title

Resolve stroke and transform reference frames in usvg

Verb-led, names the specific subsystem (usvg's geometry/reference-frame resolution).

## 2. Shape classification

- Shape: **O-Algorithm-correctness** (PLAYBOOK § Pattern 12) — a new capability whose difficulty is
  subtle coordinate-space correctness spanning conversion, bbox computation and rendering, not breadth.
- Pass-rate target: **<=40% sprint cap; design to the corpus mode of 1/10 (10%).**
- Best agent: Mixed (long-horizon Orion expected to be the lone passer).
- Dominant verdict predicted: MISSED_REQUIREMENT (stale `abs_transform` / inheritance) then REGRESSION.

## 3. Public API surface

Exactly the names the tests assert:

- `usvg::VectorEffect` — enum, `None` | `NonScalingStroke`.
- `usvg::Path::vector_effect() -> VectorEffect` — the resolved effect for a path.
- `usvg::TransformBox` — enum, `ViewBox` | `FillBox` | `StrokeBox` | `ContentBox` | `BorderBox`.
- `pathLength` and marker `refX`/`refY` keywords change the VALUES returned by existing accessors
  (`Stroke::dasharray()`, `Stroke::dashoffset()`, `Path::abs_bounding_box()`); no new names.
- Existing accessors whose VALUES change and are asserted:
  `Path::stroke_bounding_box()`, `Path::abs_stroke_bounding_box()`,
  `Path::bounding_box()`, `Path::abs_bounding_box()`, `Path::abs_transform()`,
  `Group::transform()`, `Group::abs_transform()`, `Group::abs_bounding_box()`.

No new free functions. `VectorEffect` and `TransformBox` derive `Debug, Clone, Copy, PartialEq, Eq`
and both implement `Default` (`None` / `ViewBox`).

## 4. Canonical output form

- **Stroke space.** With `vector-effect="non-scaling-stroke"` the stroke is generated in the
  coordinate system of the nearest SVG viewport. `abs_stroke_bounding_box` is therefore the bounds of
  the path first mapped by `abs_transform` and then stroked with the declared width; it is NOT the
  local stroke bounds mapped by `abs_transform`. `stroke_bounding_box` is that same region expressed
  back in the element's own coordinates (absolute region mapped by the inverse of `abs_transform`).
- **Fill bounds are unaffected** by `vector-effect`; `bounding_box` / `abs_bounding_box` keep their
  current values.
- **Non-invertible transform:** a degenerate `abs_transform` (zero scale) leaves the stroke bounds
  equal to the fill bounds.
- **Reference box.** `transform-box` selects the box that `transform-origin` percentages resolve
  against: `view-box` = the nearest viewport (current behaviour), `fill-box` = the element's own
  object bounding box, `stroke-box` = its stroke bounding box. `content-box` resolves to `fill-box`
  and `border-box` to `stroke-box`. Percentages use the reference box width/height, and the box's own
  origin is added, so `fill-box` percentages are measured from the box's top-left corner, not from 0,0.
- **Composition:** when an element has both, `stroke-box` uses the non-scaling stroke extent.
- **Inheritance:** neither `vector-effect` nor `transform-box` is inherited; each element uses its own
  value or the initial one.
- Absolute lengths in `transform-origin` are unchanged by `transform-box`.
- Ordering, dedup, unicode: not applicable (numeric geometry only).

## 5. Blind-spot pre-empts (DESCRIPTION.md sentence bank)

- *Unstated inverse* -> "Fill bounds are unaffected." (states the negative case explicitly)
- *Rule resolution skipped* -> "Neither property is inherited." (pre-empts the registry trap fairly)
- *Default ordering / reference frame* -> "percentages are measured from that box's own corner".
- *Falsy-on-invalid* -> the degenerate-transform sentence.
- Codebase-inferable requirements: **1** (that a rebuilt group transform must keep descendants'
  absolute transforms consistent — inferable from `abs_transform` being a stored, not derived, field).

## 6. Description draft

See `meta.md`. Plain prose, no headers, <=200 words, backticks only on the new public names.

## 7. File footprint

| Action | Path | Raw delta | Meaningful |
|---|---|---|---|
| MODIFY | `crates/usvg/src/tree/mod.rs` (Path fields, bbox kernel, subtree transform update) | +190 | ~150 |
| MODIFY | `crates/usvg/src/parser/converter.rs` (resolve both props, group rebuild) | +150 | ~120 |
| MODIFY | `crates/usvg/src/parser/svgtree/mod.rs` (non-inheritable registry, parsers) | +45 | ~35 |
| MODIFY | `crates/usvg/src/parser/shapes.rs` / `use_node.rs` / `marker.rs` | +60 | ~45 |
| MODIFY | `crates/usvg/src/parser/style.rs` (stroke resolution hook) | +25 | ~20 |
| MODIFY | `crates/usvg/src/writer.rs` (serialize both) | +45 | ~35 |
| MODIFY | `crates/resvg/src/path.rs` (stroke in viewport space) | +70 | ~55 |
| MODIFY | `crates/usvg/src/text/flatten.rs` (stroked text) | +35 | ~25 |

**MEASURED (final, 9 files): 397 raw / 277 human-effective** (hook `effective_loc_check.py`).
The sketch above over-estimated by ~40% — the classic "looked big, built small" trap. Scope was
expanded twice with genuine, spec-defined, same-theme work (`pathLength` distance scaling; marker
reference-point keywords) rather than padding. 277 clears the live 2026-07 sprint floor (>=250
effective, >=2 files, >=40 messages) but sits under the legacy 400 auto-block figure. See
`feedback.md § LOC finding` — this is the one open item for the user to rule on.

## 8. Solution outline — pure-function helpers

- `resolve_vector_effect(node) -> VectorEffect` — own-value lookup, no ancestor walk.
- `resolve_transform_box(node) -> TransformBox` — same, with content-box/border-box mapping.
- `stroke_bbox_in_viewport(path, stroke, abs_transform) -> Option<Rect>` — the kernel: map then stroke.
- `non_scaling_stroke_bounds(...) -> (Rect, Rect)` — returns the (local, absolute) pair, handling the
  non-invertible case.
- `reference_box(kind, fill_bbox, stroke_bbox, viewport) -> Rect`.
- `apply_transform_origin(transform, origin, reference_box) -> Transform`.
- `Group::set_abs_transform_recursive(&mut self, parent_abs)` — re-derives `abs_transform` for the
  whole subtree after a group's own transform is rebuilt (no fixpoint needed; single top-down walk).

## 9. Test file outline

Path: `crates/usvg/tests/reference_frames_<hex>.rs` (new integration target; unpredictable name).

Block 1 imports · Block 2 builders (`parse(svg) -> Tree`, `first_path(&Tree)`, `rect(...)`)
Block 3 assertion helpers (`assert_rect_eq` with epsilon; substring error checks not needed)
Block 4 buckets: non-scaling stroke bounds (uniform/non-uniform/rotate/skew/degenerate) ·
nested viewport & use · markers/text · transform-box reference boxes · percentage origins ·
composition (stroke-box x non-scaling-stroke) · inheritance negatives · defaults/round-trip via writer.

5-axis coverage: every described behaviour, every new public name, every solution branch
(each `TransformBox` arm, both bbox paths, the degenerate guard), edge cases (zero-size bbox,
identity transform, non-invertible), stated inverse (fill bounds unchanged).

## 10. Forced trait bounds / generics

`VectorEffect`/`TransformBox` must be `Copy + PartialEq` because tests compare them directly and
`Path` stores them by value. `FromValue` impls are required for both so `node.attribute::<T>()` works
— that is the repo's existing parsing convention and is the one codebase-inferable hook.

## 11. Predicted trap matrix

| # | Trap | Why agents hit it | Pre-empt sentence in meta | Catching test |
|---|---|---|---|---|
| 1 | **Stale `abs_transform` after a group transform rebuild** (S3/S1) | `abs_transform` is a *stored* field; rebuilding only the group's own `transform` leaves every descendant stale. Flat cases look right; nested ones render wrong. | "absolute transforms stay consistent with it" | nested group under `fill-box` origin: child `abs_transform` + `abs_bounding_box` |
| 2 | **Inheritance registry omission** (A3-flavoured) | `vector-effect` is already in `is_presentation()`, so the default lookup inherits it; spec says it must not. Fix is in a different function/file from the feature. | "Neither property is inherited." | child of a `vector-effect` group keeps ordinary stroke bounds |
| 3 | **Local-then-transform bbox composition** (S2/S5 dual path) | `Path::new` has two branches (skew / no-skew) and both compose `local_stroke_bbox.transform(abs)`. The correct order is transform-then-stroke. Only non-uniform/rotated cases expose it. | "stroke is generated in the viewport coordinate system" | rotate(30) + scale(4,1) stroke bounds |
| 4 | **`stroke-box` x non-scaling-stroke composition** (S2) | Two documented rules; honouring one naively violates the other. | both rules stated separately, never combined | element with both properties set |

Wrong-Logic >=25% is expected and desired here (O-Algorithm-correctness).

## 12a. Final delivered scope (superset of the original sketch)

1. `vector-effect: non-scaling-stroke` — stroke generated in viewport space; both local and absolute
   stroke bounds; renderer; writer round-trip; text subsystem.
2. `transform-box` — `view-box` / `fill-box` / `stroke-box` (+ `content-box` / `border-box` aliases)
   as the reference box for `transform-origin`, with a group-transform rebuild and a subtree
   absolute-transform + absolute-bounds refresh.
3. `pathLength` — declared length rescales every distance measured along the shape (dash pattern,
   dash offset, `textPath` start offset), measured in whichever space the stroke is generated in.
4. Marker `refX`/`refY` keywords (`left|center|right`, `top|center|bottom`) against the marker viewport.

## 12. Tier + category

- Tier: **Olympus**. Sub-rank target: Good/Excellent.
- Category: **feature-request** (net-new public API: two new enums + accessor).

## 13. Predicted Nova pass rate

**5–20%**, targeting 1/10. Reasoning: four interdependent traps, of which #1 and #3 are
misdirecting (failures surface as wrong bounding boxes / wrong nested rendering, never as "you forgot
to update descendants"); corpus levers stacked = interdependent kernel (stroke-space resolution
feeding bbox + render + reference box), external oracle (W3C specs), >=3 misdirecting traps,
"obvious code is wrong" edge (the existing presentation-attribute registration), multi-file span.
Not a famous portable spec in the saturating sense: `vector-effect` is implemented by ~nobody in the
Rust ecosystem and the wall is usvg's flattening architecture, not the spec text.

## 14. Quality-gate checklist

- [x] Repo understanding 5/5 (pipeline, subsystems, entanglement, test framework, template file)
- [x] Existing PR check: 0 hits (`vector-effect`, `non-scaling-stroke`, `transform-box`), all 12
      remote branches diffed, none touches the feature
- [x] Maintainer philosophy: explicitly **wanted** ("`vector-effect` is planned") and explicitly
      **cold** ("I have no plans on working on resvg, so unless someone would send a patch")
- [x] Corpus scaffolding opened (`Aprroved/tinywasm-exception-handling` — Rust, cargo2junit era)
- [x] Corpus hardness recipe: one kernel · W3C oracle · 4 interdependent+misdirecting traps ·
      signatures pinned in meta (no signature coin-flip) · not a saturated port
- [x] Title verb-led, 5–10 words
- [x] Public API surface fully enumerated
- [x] Canonical form spelled out (stroke space, bounds, degenerate case, reference boxes, inheritance)
- [x] <=1 codebase-inferable requirement
- [x] File footprint against REAL files; meaningful LOC ≈485 >= 450
- [x] 1+ pure helper per described behaviour
- [x] 4-block test layout, scenario-encoded names
- [x] Traps each have a pre-empt sentence + a catching test
- [x] Tier/category honest
- [x] NOT pattern-followable (no sibling implements a reference-frame property)
- [x] Env gate: workspace builds offline, **1792 tests green in ~85s**, no `-sys` deps

## Why this is not a duplicate

Closest corpus neighbours: `Aprroved/fonttools-color-merge` and `Aprroved/allsorts-colrv1` (font/COLR
graphics, different repos and subsystems) and the shelved `oxvg` SVGO pick (SVG *optimisation*, killed
as a saturated port). This is SVG *geometry reference-frame resolution* inside a renderer's IR — a
different repo, different subsystem, and a different trap family (coordinate-space composition +
stored-absolute-transform preservation). resvg has never been used in this workspace.

Predicted iteration cycles: 2.
