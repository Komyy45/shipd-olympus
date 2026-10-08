---
Repository: https://github.com/gleam-lang/gleam
Issue: N/A
Commit: 55dcccd4eab6bafbdef24fdf8b4b50fd4ebd02a7
Language: rust
Title: Lift constant expressions into shared module-level constants in the JavaScript code generator
---
# Lift constant expressions into shared module-level constants in the JavaScript code generator

Add an opt-in optimisation to the JavaScript code generator: constant expressions in function bodies are lifted into shared module level constants. A new lift_constants boolean under the javascript section of gleam.toml enables it, defaulting to false. The flag is read from the package currently being compiled, including dependencies. Erlang code generation must not change, and with the setting off output stays exactly as today.

An expression is lifted when it allocates and is built entirely from parts known at compile time: non-empty lists without a tail, tuples even when empty, and record constructions. Constant parts are int, float, and string literals, True, False, and Nil, fieldless variants, the empty list, and nested combinations of these. If anything inside depends on a runtime value or on evaluation then leave the expression alone, so local variables, function arguments, ordinary calls, echo, todo, and panic all rule one out. A few things that are knowable at compile time are ruled out too: any operator, even between two literals; references to module constants, functions, or constructors used as values; bit arrays; and lists that spread onto a tail. Only the outermost liftable expression is replaced: a constant inside a bigger constant is inlined in its definition, while one inside a non-constant expression is still lifted on its own. Module constants, case guards, and patterns are left as they are.

Structurally equal expressions share one definition, generated from the first occurrence of the value. Equality is by value, not source text: integers compare numerically whatever their base or separators, floats by value with negative zero distinct from zero, and strings by the text their escapes decode to. Constructors compare by defining module and name, so same-named constructors from different modules stay separate while qualified, unqualified, and aliased uses of one all match. Labelled arguments compare in declaration order.

Definitions are named $constant$0, $constant$1 and so on in first use order, are not exported, appear after module constants and before functions, and are rendered the way module constant values are, pure annotations included.
