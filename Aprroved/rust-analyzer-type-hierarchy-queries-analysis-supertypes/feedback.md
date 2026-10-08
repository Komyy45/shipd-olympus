# feedback.md - rust-analyzer-type-hierarchy-queries-analysis-supertypes

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh77zqhr8298vyarhzzpaw2ben8b0mqv`
- Title: Type-hierarchy queries for Analysis: supertypes/subtypes over trait and field relations
- Repo: rust-lang/rust-analyzer @ `1174734d9c6453d13d2b5e3d578512c579ca37f1`
- Language: rust
- Category: feature_request
- Status: accepted (version 2, review state `accepted_as_final`)
- Submitted: 2026-07-27
- Accepted: 2026-07-27
- Payout breakdown: `{"amount":328,"combinedScore":0.8888888888888888,"computedAt":1785180287883,"max":350,"medians":{"files":2,"loc":1010,"messages":93},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":0.6666666666666666,"min":150,"passRate":0.1,"passRateDefault":false,"passRateScore":1,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 2, solution 3, tests 2

Problem Description: P6 - sentences 1-2 inline the full return-type generics where prose reads cleaner; P4 - "with cursor arguments" / "exact-list" are a touch terse (both recommended).

Tests: two recommended harness nits - the base-mode regression set runs only 3 unrelated file_structure tests, and the JUnit report is hand-assembled from stdout rather than nextest's native output.

Other notes: Also remove comments like header from the test.patch and solutipn.patch (blocking)

### Review 2

Bands: description 3, solution 3, tests 3

Other notes: lgtm
