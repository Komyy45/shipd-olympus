---
Repository: https://github.com/rust-lang/rust-analyzer
Issue: N/A
Commit: 693e516795941b029ecd958dd426f94a251c5156
Language: rust
Title: Item dependency graph export for crates
---
# Item dependency graph export for crates

Add a per-crate item dependency graph to the ide crate, rendered as text through three Analysis methods.

Analysis::view_item_graph(FileId, &ItemGraphConfig) renders the graph of the file's crate, returning a Cancellable<String>. Nodes are the crate's top-level items (functions, structs, enums, unions, traits, type aliases, consts, statics), the associated items of impl blocks and of traits, and macro-produced items. A node's label is its kind keyword and canonical crate-relative path, like "fn crate::foo::make". An impl item's path is anchored where its self type is defined, not the impl site; a trait-impl item's also includes the trait's canonical path.

An edge runs from an item to another it names in its signature or body, with Self meaning the impl's own type. It is a call when the callee of f(..), T(..), or <S as T>::m(..), or the method of x.m(..); a type use in type position; else a plain reference, so a type named as a value is a reference. References inside a macro expansion still count. A method call on a generic or trait-object receiver resolves to the trait method. A self-reference makes no edge but keeps its node. Parallel references collapse to one edge with the strongest kind (call or type over ref) and a count.

Edges stay within the crate unless external items are included, when a reference into a dependency crate draws an edge to a leaf node labelled by its crate-qualified path, like "fn dep::foo"; external items are never followed further.

ItemGraphConfig::new takes, in order: format and direction tokens (dot, mermaid, json; dependencies, dependents); four bools to include test-only items, include dependency-crate items, group by module, and apply a transitive reduction; a focus path (Option<String>); and a focus depth (Option<u32>). Grouping only rearranges the drawing, leaving the nodes and edges unchanged. A transitive reduction drops edges a longer path implies but keeps cycle edges. Focus keeps items at or below its path; a focus depth also keeps items within that many edges of a seed along the direction, so zero is the seeds alone. Output is reproducible, with nodes in a topological order for the chosen direction, so an edge's source precedes its target where possible; an empty crate yields an empty graph.

In dot each node has a stable id, unchanged across selection, direction, and focus, and a label attribute; an edge's label attribute is its kind as a lowercase token (call, type, ref) plus a count when it collapses several references. Mermaid and json show the same nodes, edges, and ids.

Analysis::view_item_graph_at(FilePosition, &ItemGraphConfig) returns a Cancellable<String> too, rendering the graph focused on the item enclosing the cursor, with the config's focus depth setting how far the neighborhood reaches.

Analysis::view_item_graph_reachable(FileId, &ItemGraphConfig) returns a Cancellable<String> of only the items reachable, along the direction, from the crate's public API: items that are pub with every enclosing module pub to the crate root. A pub(crate) item, or a pub item in a private module, is not.
