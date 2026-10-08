---
Repository: https://github.com/biomejs/biome
Issue: N/A
Commit: d97fffe0aba04cddec66943d6bff3e99d440b451
Language: rust
Title: add type-aware no-unsafe-any nursery rules
---
# add type-aware no-unsafe-any nursery rules

Add five nursery rules that report unsafe uses of values typed any: noUnsafeMemberAccess, noUnsafeCall, noUnsafeReturn, noUnsafeArgument, and noUnsafeAssignment.

Reading or indexing a member of an any is reported on the accessed member, not the whole expression. For a static or optional access that is the property name after the dot; for a computed one it is the key inside the brackets. Calling such a value, constructing it with new, or using it as a tagged template tag is reported on the callee.

Returning an any is only worth flagging when the function's return type is more specific than any or unknown. An argument is only worth flagging when the parameter it lands on is similarly more specific, and a plain assignment only when the variable being written to is. Compound assignments such as += coerce rather than relabel a value, so they are left alone. Arguments have to be mapped onto the callee's signature properly, including constructor signatures, so spreads and rest parameters stay lined up rather than blaming the wrong one.

A type the inferrer gave up on and left as its internal unknown fallback is not the same as a user written any, and must never be reported. An explicit unknown is safe too. A return, argument, or assignment is reported on the offending value expression, and the rules belong to the nursery group.

Keep these diagnostic messages and notes exact. noUnsafeMemberAccess reports "Unsafe member access on a value typed any.", or for an any computed key "Unsafe computed member access with a key typed any." noUnsafeCall reports "Unsafe call of a value typed any.", "Unsafe construction of a value typed any.", or "Unsafe tagged template invocation of a value typed any." noUnsafeReturn reports "Unsafe return of a value typed any." noUnsafeArgument reports "Unsafe argument typed any passed to a parameter with a more specific type." noUnsafeAssignment reports "Unsafe assignment of a value typed any to a more specific type."

Each diagnostic carries a one-line note. For a computed key it is "Give the key a more specific type."; for a call it is "Give the callee a callable type."; everywhere else it is "Give the value a more specific type."
