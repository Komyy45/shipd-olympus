---
Repository: https://github.com/rhaiscript/rhai
Issue: N/A
Commit: 1083903e7eb6901e5542b60883b0e7514e9fec52
Language: rust
Title: Compile modules in the Grain bytecode VM
---
# Compile modules in the Grain bytecode VM

Teach the bytecode compiler about modules. An import currently costs the whole body its lowering and every namespace-qualified name stays a fragment, so nothing touching a module can become an artifact. All of it should compile, and behave as the tree walker does down to which error is raised and where.

An import evaluates its path and makes that module reachable under its alias. A path that is not a string fails as a type mismatch; one nothing answers to reports the module as not found, naming the path. The limit on modules a run may load is checked before the path is evaluated, so a side-effecting path does not run once the budget is spent; leaving a block does not refund it. An import without an alias still loads and still counts, but no name reaches it.

Imports are scoped like locals. One made inside a block is gone once the block is left, however it is left: normally, by a jump out of a loop, by a return, or by a caught error. What a function imports goes when its frame does; what the program body imports outlives it, so a function called by name afterwards still sees it. Two runs of one virtual machine never share imports. Where a script imports one alias twice, a qualified name after them means the first of the two.

A qualified read yields a module's variable. Those are constants, so assigning to one is refused, though it can be walked into. A qualified call resolves in the module the first path segment names, deeper segments narrowing the entry, not the module. A missing module is reported against the path, a missing variable against the qualified name, a missing function against the call. A plain-variable first argument is passed by reference so the callee can write to it, as for an unqualified call. Reading a top-level constant through the global namespace keeps working. An export publishes under its alias, or the variable's own name where none was given, and refuses a name not in scope.

An artifact that mentions no module is written exactly as it was before. One that does carries its module paths, and its header says so rather than leaving that to be inferred from leftover bytes: no prefix of an artifact may load, nor one with bytes behind it.
