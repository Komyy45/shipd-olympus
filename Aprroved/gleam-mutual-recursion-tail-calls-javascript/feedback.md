# feedback.md - gleam-mutual-recursion-tail-calls-javascript

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh70rzwwx3wgtke0fp6my7nmqd8azw97`
- Title: Mutual recursion tail calls on JavaScript
- Repo: gleam-lang/gleam @ `e242ad2440f62e966c96ad9131ee43de8a00b96a`
- Language: rust
- Category: feature_request
- Status: accepted (version 1, review state `accepted_as_final`)
- Submitted: 2026-07-31
- Accepted: 2026-07-31
- Payout breakdown: `{"amount":350,"combinedScore":1,"computedAt":1785482889969,"max":350,"medians":{"files":9,"loc":1116,"messages":135},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.1,"passRateDefault":false,"passRateScore":1,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 3, solution 3, tests 3

Other notes: Agent runs indicate a difficult but fair task: one of ten implementations passed completely, while most failing implementations were close and converged on one subtle liveness mistake—failing to retain a private member wrapper when a module constant stores that function value. The description already states the governing reachability rule, and the dedicated constant-reference test confirms it. Upstream main is reported 20 commits ahead and overlaps `compiler-core/src/javascript/expression.rs`, but this is only an upstream-ahead advisory; there is no confirmation that the feature has shipped publicly and no duplicate signal.
