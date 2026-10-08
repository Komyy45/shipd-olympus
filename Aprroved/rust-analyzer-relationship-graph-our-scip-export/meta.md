---
Repository: https://github.com/rust-lang/rust-analyzer
Issue: N/A
Commit: 478b8936bb221e84718ba2aa90906c3b32dfd3c8
Language: rust
Title: Add a relationship graph to our SCIP export
---
# Add a relationship graph to our SCIP export

An associated item of a trait impl relates to the trait item it fills in as an implementation. A trait relates to its direct supertraits, and anything generic to the traits its parameters are bounded by, as references rather than implementations. A target reached more than once gets one relationship rather than several, and a symbol's relationships come out ordered by related symbol.

Every symbol named must also be described: in the document defining it, or among the external symbols when no document of the index defines it. A symbol that only a relationship names goes among the external symbols whatever defines it, and a symbol described there relates to nothing itself. Symbol names keep their current form.

Source that does not parse must still index, and a name resolving to nothing gets no occurrence, no symbol and no relationship.

The same source must produce the same index: documents in ascending lexical order of the paths the mapping returned, per-document and external symbols alike by symbol string, occurrences by position.

Give the exporter an entry point consuming an already-computed static index by value, not a workspace. build_index(db, static index, metadata, &dyn Fn(file) -> Option<String> path relative to the project root) -> SCIP index carrying the given metadata unchanged; a file the mapping gives no path contributes no document.
