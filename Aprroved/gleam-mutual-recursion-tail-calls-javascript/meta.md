---
Repository: https://github.com/gleam-lang/gleam
Issue: N/A
Commit: e242ad2440f62e966c96ad9131ee43de8a00b96a
Language: rust
Title: Mutual recursion tail calls on JavaScript
---
# Mutual recursion tail calls on JavaScript

Extend the existing self recursion loop rewrite to functions in one module that reach each other by tail calls: one shared function and `while (true)` loop per cycle.

Name it `$mutual$` plus its members' names joined by `$`, in source order. First parameter `$fn`, then one per member argument in that order, named owner and argument joined by `$`, as `is_even$n`. A discarded argument gets no parameter.

Number members from zero in that order. Compare `$fn` against every mode except the last, which a plain else reaches.

It is not exported, absent from the TypeScript declarations, and emitted ahead of its members.

Each member opens the loop body by copying its parameters into `let` bindings under the source's names, with a trailing `$` where JavaScript reserves them.

A tail call within the loop sets `$fn`, assigns the callee's parameters, and goes round the loop again. Any other tail call to a member, including from an anonymous function, calls the shared function directly.

Either way an argument to a discarded parameter is evaluated, and arguments run in the order the parameters are declared, where labels put them.

A body that moves into the loop, and the lines that copy its parameters in, keep pointing where they were written, so source map positions are unchanged and anything raised names the member, not the loop. Compiling a module twice gives the same output.

Members keep a definition with their name, visibility, arity and docs, forwarding with other parameters `undefined`. Drop it only when the function is private and nothing but a tail call reaches it. A function never emitted reaches nothing.

Group tail position cycles only. Tail position is where the result comes straight from: a block's last statement, a guarded clause's body, a pipeline's last step, and the function a `use` hands its callback to; what that callback then does is its own.

A call is not in tail position if its result is consumed first: a pipeline's earlier steps, a binding, an assertion, an `echo`, an operand of any operator, short circuiting or not.

Plain self recursion, shadowed names, external and unused functions are unaffected. A function JavaScript cannot run, such as one reaching an Erlang only external, is not emitted here and cannot be a member, though its presence does not stop others being grouped. Erlang output must not change.
