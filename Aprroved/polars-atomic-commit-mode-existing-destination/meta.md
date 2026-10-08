---
Repository: https://github.com/pola-rs/polars
Issue: N/A
Commit: 35d93c51c58a5bb7420871432d109ce8f0e478cc
Language: rust
Title: Add an atomic commit mode and an existing-destination policy to sinks
---
# Add an atomic commit mode and an existing-destination policy to sinks

Publish sink output only once the sink has finished writing all of it.

Add commit_mode and on_existing to UnifiedSinkArgs: CommitMode, Direct or Atomic, and OnExisting, Overwrite or Error; both default to the first.

Under Direct, rows go straight to their destinations and what was written before a failure stays. Under Atomic nothing at a destination changes until that sink has finished writing; then all of them are published, and a sink that fails anywhere instead leaves every one of its destinations as it found it. Unfinished output never appears at the destinations, and a sink stages it inside the directories those destinations are in, never above them, in a directory named starting with .polars-commit- that is gone once the sink settles. A failed sink also removes the directories it created, keeping any that were already there.

Overwrite replaces a file that occupies a path about to be written. Error fails the sink with an occupied-destination error that names the destination. Both read plain local paths: what sits behind a URI scheme is not knowable without going out to it, and a writer object names no path to read, so neither policy speaks for either kind of destination.

An atomic commit works on plain local paths, absolute or relative: a single-file destination, and a partitioned sink's base path along with every destination its provider names under that base. What it cannot stage it refuses before any row is written. A path carrying a URI scheme is refused with a message naming the atomic mode and the scheme, whether it arrives as the destination, as the base path, or from the provider mid-run. A writer object is refused the same way, as the destination or from the provider. A destination occupied by a directory cannot be published over, and that failure rolls the sink back like any other.

A path callback reports its destinations once all are in place, and nothing if it fails. A failing callback fails the sink; an atomic sink then puts every destination back, while a direct one keeps what it wrote. An empty input still publishes a file, from a partitioned sink as much as a single-file one, under the first name the provider gives. With directory creation enabled a single-file sink gets its destination directory made first; without it a missing one fails that sink and creates nothing. A partitioned sink makes the subdirectories its path provider names regardless of that setting. Other files in a destination directory are left alone.
