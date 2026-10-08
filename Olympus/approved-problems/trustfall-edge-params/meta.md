---
Repository: https://github.com/obi1kenobi/trustfall
Language: Rust
Issue: https://github.com/obi1kenobi/trustfall/issues/371
Commit: f909e5c8f957ed7f7b58dd1a167ba3554ece13c1
Title: Resolve variable and tagged values as edge parameters
---

# Resolve variable and tagged values as edge parameters

Edge parameters currently accept only literals. Extend them so a parameter value may also be a query variable (`$name`), resolved from the query arguments.

A query variable may instead be declared `@fromTag` on its definition, as in `query Q($k: Int @fromTag)`, to draw its value from the `@tag` of the same name; the tag name can be overridden with `@fromTag(name: "other")`. A parameter's `$name` reads a tag only when that variable is declared `@fromTag`; otherwise it is an ordinary query variable. Ordinary variables are supplied through the query arguments and need no definition; a variable definition is allowed only when it carries `@fromTag`.

A tagged parameter is evaluated per source vertex, in source order, on plain and `@fold` edges; the tag may be a property tag, a `@fold`-count tag, or a tag imported from an enclosing scope.

It is an error if a `@fromTag` variable's tag is not defined or visible, if a parameter's type is incompatible with its tag, if `@fromTag` is used on a recursive edge, if `@fromTag` receives any argument other than `name`, or if a declared `@fromTag` variable is never used as a parameter.
