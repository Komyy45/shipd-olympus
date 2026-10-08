---
Repository: https://github.com/biomejs/biome
Issue: N/A
Commit: d97fffe0aba04cddec66943d6bff3e99d440b451
Language: rust
Title: Incremental JSON reparsing that reuses the previous syntax tree
---
# Incremental JSON reparsing that reuses the previous syntax tree

Add incremental reparsing to the biome_parser crate as language-agnostic infrastructure used by the JSON and GraphQL parsers. Given a previous parse, its text, and a change, produce the parse of the edited text, reusing unaffected parts of the tree. A change is a replaced byte range plus its replacement, the new full text, a slice of sequential changes, or several disjoint changes anchored in the original text and applied in one pass.

The result must equal parsing the edited text from scratch: the token stream (each token's range and trivia ownership), the full text, and diagnostics identical to a fresh parse, with unaffected nodes genuinely reused, keeping their identity. It reports whether the tree was reused, the rebuilt range, and the strategy used. A full reparse reports the whole document as its rebuilt range; a change that rebuilds nothing, an identical edit or an empty batch of edits, reports an empty one.

A change confined to one construct (a JSON object or array, or a GraphQL definition) stays localized: an enclosing construct is rebuilt and unaffected siblings reused, including deeply nested edits. Adding or removing a whole item a container holds is localized too, as long as the change falls within the container and leaves it well formed: a JSON member or array element with its separating comma, or a GraphQL definition between the others. Regions between disjoint edits applied in one pass are reused. In JSON, an edit strictly inside a string or number literal that stays one token of the same kind rebuilds only that token; a delimiter-like character inside a string stays in the string.

A change reparses the whole document only when it cannot be localized: the edit breaks the structure it touches (dropping a closing bracket, fusing two adjacent values into one by deleting only the comma between them, splitting a literal), or extends the document past its end, appending either stray content or a new trailing definition.

A pre-existing error does not by itself force a full reparse: a diagnostic is kept when it does not touch the rebuilt region, shifts when it follows the region, and forces one only when it overlaps.

Expose matching reparse helpers for JSON and GraphQL. The plain reparse_json and reparse_graphql take a single AnchoredEdit by value, their _str forms take the full new text, their _sequence forms take a slice of edits, and their _multi forms take disjoint edits anchored in the original text; the JSON helpers also accept parser options. AnchoredEdit comes from each parser, is built with AnchoredEdit::new from a range and replacement or AnchoredEdit::between from two texts, and applies to a string with apply. Each helper returns a value whose syntax() gives the tree, diagnostics() the diagnostics, changed_range() the rebuilt range, and reused() whether any of the previous tree was reused. A strategy() reports how the result was produced: no change, a relexed token, a rebuilt enclosing construct, or a full reparse.
