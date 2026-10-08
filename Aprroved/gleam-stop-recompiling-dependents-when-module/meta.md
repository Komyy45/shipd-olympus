---
Repository: https://github.com/gleam-lang/gleam
Issue: N/A
Commit: 5cfee9810268dab79281b7c66edb9331bc08b278
Language: rust
Title: Stop recompiling dependents when a module's interface has not changed
---
# Stop recompiling dependents when a module's interface has not changed

Add a record of what each module offers its importers; comparing it across builds decides whether recompiling a module must also recompile the modules importing it.

Which modules need recompiling on their own account is settled behaviour: one whose source changed, one that is new, and one whose cache cannot be used are rebuilt today exactly as the compiler's existing tests describe, and every module downstream of a rebuilt one is still picked out as a candidate the same way, so those tests keep passing unchanged. What the record adds is a second opinion on the candidates: each is asked about, module by module in dependency order, and by the time one is asked, everything it imports has already been either compiled or kept.

Write it in the artefact directory, named as that module's cache file is, so a nested name is mangled the same way, with a cache_interface extension. After analysis compare it against last time's, so the same source has to produce the same record, byte for byte. What counts is the importable definitions: names, types, argument labels and which argument each names, constructors, record fields, and opacity. Where a function's implementation comes from counts on both targets, and so do the targets it can run on at all, since a caller's generated code refers straight to the one and refuses to exist without the other. A public constant's value counts, since referring to one writes it into the caller. Private definitions do not, nor does anything that shifts when the file does: comments, documentation, position.

Of the candidates, a module is built again exactly when the record of a module it imports has moved, and is kept otherwise; a module stale on its own terms is built again regardless. Type variable numbering is not stable between runs. A dependency package's change must reach the packages after it.

A record has one moment of use: when the module it describes is compiled again, the new record is set against the old, and an old one that cannot be read, whether missing, corrupt or deleted, counts as the module having wholly moved, so its importers follow. So does a module whose source is gone altogether. Otherwise a record sits inert. A module nobody is recompiling is never dragged in by its own record's absence; it is judged by what it imports, not by what it carries.

A module left alone behaves like one read from the cache: the warnings it gave, a place among the cached module names, untouched generated code, no second offer next build.
