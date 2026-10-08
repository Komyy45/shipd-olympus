# Add command alias rewriting system

Extend the Command class with an alias rewriting system that expands shorthand tokens into full argument sequences before subcommand detection. When `useRawArgs` is set, alias resolution is skipped entirely.
Register aliases via `addAlias(name, expansion, options?)` where expansion is a string array spliced into the argument list in place of the alias token, preserving trailing arguments. Options may include `when`, `description`, and `hidden`. Use `globalAddAlias(name, expansion, options?)` for aliases that propagate to all descendant subcommands. Subcommands with `noGlobals` do not inherit global aliases. When a local alias and a parent global alias share the same name, the local alias takes priority. Aliases resolve before default command fallback.

Nested alias resolution re-expands the head of the result when it is itself an alias. `setAliasMaxDepth(depth)` configures the maximum nesting depth. Recursive cycles throw `RecursiveAliasError` with a message including "Recursive alias detected" and the chain formatted as arrow-separated names such as "a -> b -> a". Exceeding max depth throws `AliasExpansionError` with a message including "maximum expansion depth". Registering an alias with an empty expansion array throws `AliasExpansionError` with a message including "expansion cannot be empty".

Conditional aliases accept a `when` callback in options, evaluated at parse time. When the callback returns false, the alias is skipped.

Conflict detection is bidirectional: registering an alias whose name matches an existing command, or a command whose name matches an existing alias, throws `AliasConflictError` with a message including "conflicts with existing command". `AliasConflictError` accepts the alias name and the conflicting command name. `AliasExpansionError` accepts the alias name and a reason string. `RecursiveAliasError` accepts the alias name and the chain as a string array. All three error types extend `CommandError`.

An exported `AliasDefinition` type describes each alias with name, expansion, and optional description, hidden, and global fields.

`removeAlias(name)` removes a registered alias and returns true if it existed, false otherwise. `getAlias(name)` returns the `AliasDefinition` or undefined. `hasRegisteredAlias(name)` returns true only for rewriting aliases, not for command aliases set via the existing `alias` method. `getRegisteredAliases()` includes global aliases inherited from ancestors. `clearRegisteredAliases()` removes only local aliases, preserving all global aliases. `getAliasRegistry()` returns an `AliasRegistry` instance verifiable via instanceof that reflects both local and inherited global aliases, exposing `clear()`, `has(name)`, and `size()`.

After each parse, `getLastAliasExpansion()` returns an object with `original` (string array of args before expansion), `expanded` (string array after expansion), `chain` (string array of resolved alias names), `depth` (number of applied expansions), and an optional `cancelled` boolean. Returns undefined when no expansion was attempted.

`onAliasExpand(callback)` registers a callback invoked before each expansion step, receiving the alias name and its expansion array. Returning false cancels that step and marks the expansion result as cancelled. `globalOnAliasExpand(callback)` propagates the callback to subcommands and respects `noGlobals`.

The help generator displays a dedicated Aliases section listing visible registered aliases with their expansion and description, omitting hidden aliases. The section is omitted when no visible aliases exist. `AliasRegistry`, `CommandError`, and the three error types are exported from the module.
