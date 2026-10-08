---
Repository: https://github.com/obi1kenobi/trustfall
Language: Rust
Issue: https://github.com/obi1kenobi/trustfall/issues/341
Commit: f909e5c8f957ed7f7b58dd1a167ba3554ece13c1
Title: Export @tag values across @fold boundaries
---

# Export @tag values across @fold boundaries

A `@tag` on a property inside a `@fold` can currently only be referenced by filters inside that same fold. Allow it to be referenced by a filter in a scope that encloses the fold, where its value is the list of the tagged property's values gathered across the fold's elements, exactly as a `@fold` `@output` of that property produces. An empty fold yields an empty list, and the list preserves the fold's element order.

The exported value exists only once the fold has been expanded, so the tag is available at any vertex processed after the fold: a descendant of the fold's parent, or a sibling edge that comes later. Using the tag on the fold's own source vertex (before the fold runs), or from a parallel fold that the tagged fold does not enclose, stays rejected exactly as before.

The exported tag is used like a variable of its list type, so it pairs with list operators such as `one_of`; applying a scalar operator like `>` to it is a type error.
