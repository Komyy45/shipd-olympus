# Resolve stroke and transform reference frames in usvg

usvg parses `vector-effect`, `transform-box` and `pathLength` but ignores all three, and a marker's reference-point keywords. Implement them. You can ignore non-invertible transforms, `<use>` instances, re-origining a nested `<svg>`, and `vector-effect` on a `<text>`, though `transform-box` on a `<text>` and a `textPath` offset still apply.

A `vector-effect` of `non-scaling-stroke` generates the stroke in the document's outermost coordinate system rather than the element's own, after every transform on it and its ancestors, so the outline keeps its declared width however they scale, rotate or skew it; a nested viewport counts as one. Its paint renders as it would without the effect. A `vector_effect()` accessor reports `None` or `NonScalingStroke`; any other value means `None`.

Absolute stroke bounds then become the path mapped into the viewport and stroked there, not the local stroke bounds mapped afterwards; local stroke bounds describe that same outline in the element's own coordinates. With no stroke both fall back to the fill bounds. Fill bounds never change. The writer emits the attribute only while the effect is in force, so a path resolving to `None` is written without it.

`transform-box` selects what `transform-origin` is measured against; a `transform_box()` accessor on a group reports `TransformBox`: `ViewBox` (the default) keeps the viewport behaviour, `FillBox` uses the element's own object bounding box, `StrokeBox` its stroke bounding box; `ContentBox` and `BorderBox` resolve to those two, and any other value falls back to `ViewBox`. Every offset starts at that box's corner, and a percentage also resolves against its size, so an origin of `0 0` sits on that corner. A missing `transform-origin` is `0 0`, so it too sits on that corner, not the viewport origin. An element with no geometry has an empty box at the origin. Changing reference box keeps the whole subtree's absolute transforms and bounds consistent.

`pathLength` declares the author's length for a shape, so every distance along it scales by the real length over the declared one: a dash pattern, a dash offset, and a `textPath` start offset in user units. A percentage dash distance resolves against the viewport first, then scales like any other. A missing, zero or negative declaration is ignored. For dashes the real length is measured in whichever coordinate system the stroke is generated in; a `textPath` offset instead measures the referenced path's own geometry, including a transform of its own, with stroking effects excluded.

A marker's `refX` accepts `left`, `center` or `right` and `refY` accepts `top`, `center` or `bottom`, naming its start, middle and end, which is its `viewBox` when present, fixed there before any aspect-ratio fit.

The writer does not re-emit a `pathLength` or `transform-box`, resolved or ignored, and re-reading its output reproduces the same geometry.

Both `vector-effect` and `transform-box` are presentation attributes, so a `style` attribute or stylesheet sets them, and the usual cascade order settles disagreements.

None of these attributes is inherited, and `inherit` is not one of their values, so it falls back like any unrecognised one.
