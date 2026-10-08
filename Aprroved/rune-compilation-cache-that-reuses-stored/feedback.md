# feedback.md - rune-compilation-cache-that-reuses-stored

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh73w1fgz1nvr27bdzb8qkf5e98ceemt`
- Title: Add a compilation cache that reuses a stored unit when a build's inputs are unchanged
- Repo: rune-rs/rune @ `1a423577a9813406043bea15da25714eccadf37d`
- Language: rust
- Category: feature_request
- Status: accepted (version 1, review state `accepted_as_final`)
- Submitted: 2026-08-16
- Accepted: 2026-08-17
- Payout breakdown: `{"amount":328,"combinedScore":0.8888888888888888,"computedAt":1786935967267,"max":350,"medians":{"files":11.5,"loc":1168,"messages":135.5},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.2,"passRateDefault":false,"passRateScore":0.6666666666666666,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 3, solution 3, tests 3

Other notes: Agent runs indicate healthy difficulty: only two of ten implementations passed the full suite, while the remaining implementations generally reached 57–60 of 61 tests after substantial work. Their convergent misses involved transitive module tracking, non-aborting prune behavior for entry-shaped directories, declaration-ordered statics, and isolating warnings to the current build. Each point is stated or reasonably inferable from the task and repository, so this is benign difficulty rather than unfairness or a shared specification blind spot.
