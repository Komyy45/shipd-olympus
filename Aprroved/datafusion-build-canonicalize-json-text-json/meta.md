---
Repository: https://github.com/apache/datafusion
Issue: N/A
Commit: 0099876a3c0c6f0b17a97efbee6c790d0f2f10b3
Language: rust
Title: Build and canonicalize JSON text: json_object, json_array, json_canonical, json_pretty, transforms, and grouping aggregates
---
# Build and canonicalize JSON text: json_object, json_array, json_canonical, json_pretty, transforms, and grouping aggregates

Add functions that build and canonicalize JSON text. json_object takes alternating key/value arguments, returning a JSON object; json_array takes values, returning a JSON array in order; empty calls give {} and []. Each value is encoded by SQL type: an integer or finite float becomes a JSON number, a boolean a JSON boolean, a string a quoted JSON string, null or a non-finite float becomes JSON null. In json_object a repeated key keeps its last value, a null key drops that pair, an odd count errors.

All emitted JSON is canonical: insignificant whitespace dropped, object members ordered by their keys' UTF-16 code units, array order kept, number tokens reproduced exactly (2e2 stays 2e2), strings minimally escaped. json_canonical(document) applies this, ordering keys recursively. json_pretty(document) spans lines: one member or element per line, two-space indent per depth, a colon-space after each key, empty containers inline, no trailing newline. json_quote(value) encodes one value by type.

json_concat merges its arguments when all objects (a later winning a shared key), concatenates them when all arrays; mixed shapes error. json_deep_merge(a, b) merges recursively, b replacing a where not both objects, a null kept as a value; json_merge_all folds left to right. json_strip_nulls(document) recursively drops object members whose value is null, keeping array nulls. json_flatten(document) flattens one level of a JSON array, splicing nested arrays; a non-array yields null. json_sort(document) canonicalizes and orders every array: null, booleans, numbers by value at any magnitude, strings by UTF-16 code units, arrays, then objects, composites compared element by element.

json_merge_patch(target, patch) applies an RFC 7396 merge patch: an object patch recurses per member, treating an absent target member as empty; a null member deletes that key, a non-object patch replaces target. json_diff(a, b) returns the RFC 7396 merge patch from a to b: a key dropped in b maps to null, a changed or added key to its diff (recursing into objects, else new value), canonically unchanged keys omitted; a non-object side yields b.

The aggregate json_group_object(key, value) builds one canonical object from a group's rows under the same rules, skipping null-key rows; on a repeated key the largest value in canonical order wins, keeping row-order-independence. json_group_array(value) builds one array following any ORDER BY. An empty or all-null-key group yields null.

For every function reading an existing document, a null argument yields null, checked before parsing; an invalid document yields null, or an error under datafusion.execution.json_strict (default false).
