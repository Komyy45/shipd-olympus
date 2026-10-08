---
Repository: https://github.com/rune-rs/rune
Issue: N/A
Commit: 1a423577a9813406043bea15da25714eccadf37d
Language: rust
Title: Add a compilation cache that reuses a stored unit when a build's inputs are unchanged
---
# Add a compilation cache that reuses a stored unit when a build's inputs are unchanged

Add a compilation cache, so an unchanged script is not recompiled.

Cache::open, in a new rune::cache module, takes any AsRef<Path>, creating the directory when missing and failing when it holds something else, with an error saying it is not a directory. A build picks one up through Build::with_cache; without one it neither reads nor writes. It is handed the unit an earlier build produced whenever it would produce the same one, otherwise compiling and storing it. Being handed one compiles nothing: no module is loaded, no visitor called.

Two builds match when their compiler options, contexts' definitions, statics, arguments and the caller's sources all agree. Inputs are kept apart, so two sources never match one holding both, nor two arguments one spelling them out. Contexts holding the same definitions agree however those were installed or documented; a deprecation notice is not documentation.

Modules a build pulls in are unknown then, so they are recorded beside the unit and checked before reuse. Each must still exist, hold its text, and still be what its name resolves to, failing once a directory form appears. A reused unit puts those modules back among the sources in load order and replays that build's warnings in order, so one still names its file and line.

An entry is one file named after the fingerprint: thirty two lowercase hexadecimal characters then .rnc. A file which is not this build's entry, whether cut short, damaged, or another's, is compiled past and replaced. Storing is best effort: a build whose entry cannot be placed still succeeds leaving nothing behind; one whose module came from anywhere but a file stores nothing. Builds sharing a cache all succeed and leave one entry, whether passed between threads or opened each.

Cache::with_capacity, taking a usize capacity beside that same path and failing as Cache::open does, holds at most that many entries: storing beyond it drops the least recently used, tracked in the entry so handles agree. Zero stores nothing.

Cache::root gives the directory as a &Path. Cache::stats has public u64 fields hits, misses, stores and evictions: builds served, missed, units written and entries dropped for room since opening. Cache::prune deletes the entries it cannot read, leaves the rest alone, and gives a usize of how many it removed, or an error if the directory cannot be read.
