# feedback.md - polars-atomic-commit-mode-existing-destination

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh7b4x6ya5cstetxppfvbc673h8bew27`
- Title: Add an atomic commit mode and an existing-destination policy to sinks
- Repo: pola-rs/polars @ `35d93c51c58a5bb7420871432d109ce8f0e478cc`
- Language: rust
- Category: feature_request
- Status: accepted (version 1, review state `accepted_as_final`)
- Submitted: 2026-08-17
- Accepted: 2026-08-17
- Payout breakdown: `{"amount":328,"combinedScore":0.8888888888888888,"computedAt":1787002730171,"max":350,"medians":{"files":12.5,"loc":606.5,"messages":119.5},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.2,"passRateDefault":false,"passRateScore":0.6666666666666666,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 3, solution 3, tests 3

Other notes: This is a deliberately difficult transactional-filesystem task. Only 2 of 10 legitimate agent runs passed completely; the unsuccessful implementations typically reached 60-64 of 65 feature tests while preserving the full baseline suite. Their remaining failures clustered around cleanup after asynchronous writer teardown, bare relative-path parent handling, and ordering the occupied-directory check under OnExisting::Error. Those points are explicitly covered by the description, so the convergence is benign difficulty rather than an ambiguity or unfair hidden requirement. No leakage, trivial solve, contested run, confirmed overlap, or confirmed already-public upstream fix was reported.
