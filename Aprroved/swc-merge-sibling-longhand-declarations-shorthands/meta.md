---
Repository: https://github.com/swc-project/swc
Issue: N/A
Commit: 9c8e6f3c74afc28141d3cf5ff3f50bc15a972825
Language: rust
Title: Merge sibling longhand declarations into shorthands in the CSS minifier
---
# Merge sibling longhand declarations into shorthands in the CSS minifier

The CSS minifier should gain a boolean minify option named mergeLonghands, default false. When enabled, every longhand of a supported family folds into that shorthand.

A set folds only when the shorthand is exactly equivalent; a missing longhand is left alone. A set mixing important and normal is not combined; a uniform important set yields an important shorthand. The shorthand is written at the last longhand, taking each property's cascade winner: important outranks a later normal, else the last wins.

The fold is blocked when, among the longhands or after the first, the block also sets:

- the shorthand itself, a wider shorthand that resets a member (border over a border side, grid over a grid line), or the universal all.
- a var() longhand value, or a CSS-wide keyword mixed with ordinary values.

A resetter before the first longhand is dropped as dead only when the following set fully overrides it: the matching shorthand goes, all stays, and an important resetter a normal set cannot override keeps the block unfolded. A uniform CSS-wide keyword set collapses to that keyword; treat inherit, initial, unset, revert, revert-layer and the reserved default as CSS-wide keywords.

It should support these families:

- Four-sided box (margin, padding, inset, per-side border width/style/color) and border-radius contract to the shortest equivalent: equal opposite sides fall to two values, four equal sides to one. Elliptical corners keep a horizontal/vertical solidus.
- A width/style/color trio folds into border, outline, column-rule or a per-side border; border is skipped when the block sets a border image it drops. flex folds likewise as grow, shrink then basis.
- Two-value shorthands (overflow, gap, place-items, columns, contain-intrinsic-size, logical pairs like margin-block) drop a repeated second value. Paired grid lines join with a solidus: a full axis into grid-column or grid-row, all four into grid-area.
- transition and animation longhands zip item by item; the count follows the coordinating longhand (transition-property or animation-name), single-valued longhands fill every item, and surplus items drop. Each keeps standard component order, written in full. The transition members are transition-property, -duration, -timing-function and -delay; the animation members are animation-duration, -timing-function, -delay, -iteration-count, -direction, -fill-mode, -play-state and -name.
- text-decoration folds its -line, -style and -color, written in full keeping defaults like solid, produced only when the block sets no other text-decoration property the form cannot represent (text-decoration-thickness).

The HTML minifier should gain a matching top-level boolean mergeCssLonghands, default false. When enabled it merges the same way in CSS inside style elements and style attributes. Explicit CSS options for that embedded CSS take precedence.
