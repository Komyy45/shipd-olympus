---
Repository: https://github.com/rust-lang/rust-analyzer
Issue: N/A
Commit: 1174734d9c6453d13d2b5e3d578512c579ca37f1
Language: rust
Title: Type-hierarchy queries for Analysis: supertypes/subtypes over trait and field relations
---
# Type-hierarchy queries for Analysis: supertypes/subtypes over trait and field relations

Add type-hierarchy queries to Analysis. prepare_type_hierarchy resolves the struct, enum, union, trait, type alias or Self (followed to the type it names), or type parameter at a position and returns Cancellable<Option<RangeInfo<Vec<TypeHierarchyItem>>>> holding one item and a range covering the name. supertypes and subtypes also take a TypeHierarchyMode (Traits or Fields) and return Cancellable<Option<Vec<TypeHierarchyItem>>> of everything reachable under it, transitively, never the item itself. Every query takes &TypeHierarchyConfig and FilePosition and resolves the position this way, returning Ok(None) only when the cursor is not on such a symbol.

A TypeHierarchyItem has fields target (a navigation target with name and kind: Struct, Enum, Union, or Trait), mode, relationship, display, and detail. display renders a written impl's trait with arguments, so From<i32> and From<bool> differ; else the bare name. relationship's label() returns root, impl, supertrait, subtrait, bound, embeds, embedded-by. detail gives module path (crate::m), non-root label, and "; derived" for derives. Items are ordered by display. Every item's mode is the query's mode, or default_mode for a prepared root. TypeHierarchyConfig holds default_mode and include_auto_traits.

In Traits mode, a trait's supertypes are its supertraits, including where-clause bounds. A concrete type's are the traits it implements directly, rendered with their arguments, closed over supertraits. Auto traits and Sized with its supertraits need include_auto_traits. A trait's subtypes are implementing types and subtraits; when the cursor carries generic arguments, only implementors whose written arguments match that whole list (every element, in order) are kept. A concrete type has no subtypes; a type parameter's supertypes are its bounds, its subtypes types implementing them all.

Fields walks a type's fields, including enum variants and unions, looking through references, raw pointers, arrays, slices, tuples, function pointers, trait objects, and standard-library containers, matched by name (Vec, Option, Result, Box, Rc, Arc, PhantomData); every other named type stays opaque. It is transitive, terminating on recursion by definition. Its subtypes are the types embedding it.
