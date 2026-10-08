---
Repository: https://github.com/swc-project/swc
Issue: N/A
Commit: 49d0b0f1ac744b04bb657a7e3147ed44ba7ecdde
Language: rust
Title: Reconstruct expando-function properties as merged namespaces in isolated declarations emit
---
# Reconstruct expando-function properties as merged namespaces in isolated declarations emit

Add expando-function support to the isolated declarations emitter. When a function, a variable annotated with a function or constructor type, or a class has properties assigned to it, reconstruct them: emit a namespace of the same name. A variable is a target only for such an annotation: one merely initialized with a function, or annotated with an object type that has a call signature, is not.

Each assigned property becomes a member, let name: T, using the inferred type of the assigned value; a value whose type cannot be inferred (for example a call or a binary expression, though a literal or template literal is fine) rejects the target. A property whose value is a function becomes a function declaration instead. Assignments like foo.a.b build nested namespaces. Only properties named by a non-reserved identifier are handled. Defined more than once, function values accumulate as overloads in source order while others keep only the last type; mixing a function and a non-function for one property is rejected. Members appear in the order first assigned. Assignments are gathered across the whole program, so one may precede its target's declaration.

Assignments through prototype describe instances; gather them into a merging interface of the same name. A target with only prototype members emits just that interface, with no empty namespace. There a function value is a method and anything else a writable property (never readonly), and repeated functions are overloads as on the static side. Only exactly target.prototype.name works (name may itself be prototype); a prototype segment anywhere else in the path, assigning prototype itself, or reaching past it, is rejected.

A target with an inline export gets export declare namespace foo, and export interface foo for prototype members; otherwise neither is exported. The namespace and interface reuse the target's name so they merge with its declaration. A member the target already declares, at any depth in an existing namespace of the same name or on a class's static side (a string-literal key names the same member as the identifier form), is left to that declaration rather than synthesized again.

On rejection, drop the reconstruction, keep the original declaration, and report a diagnostic. A value whose type cannot be inferred, a mix of a function and a non-function for one property, a computed or reserved-word key, and a name used as both a value and a namespace prefix are each rejected. An unused, unexported target of any kind, function, function-typed variable, or class, is dropped. A class is kept when referenced from a type; a function or variable only by a value reference that survives in the output (a typeof query or re-export, not a stripped initializer or body). The same reconstruction applies in a script, where a target is never dropped as unused.
