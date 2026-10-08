# feedback.md - sunpy-observer-aware-solar-area-measures

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh75g0pgx70qhd776bsg26q5q58ebs2n`
- Title: Add observer-aware solar area measures to maps
- Repo: sunpy/sunpy @ `62a0fbf83f8eedb5020f4633cb90dfe3e713265c`
- Language: python
- Category: feature_request
- Status: accepted (version 1, review state `accepted_as_final`)
- Submitted: 2026-09-17
- Accepted: 2026-09-17
- Payout breakdown: `{"amount":350,"combinedScore":1,"computedAt":1789622728313,"max":350,"medians":{"files":3,"loc":547,"messages":93},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.1,"passRateDefault":false,"passRateScore":1,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 3, solution 3, tests 3

Other notes: This is a genuinely difficult numerical-geometry task. Only one of ten agent runs completed the full suite; most near-misses converged on explicitly stated axis-order invariance or finite-distance limb-boundary behavior, while one made an independent square-unit error. That convergence indicates fair difficulty rather than a missing requirement. The implementation is also substantial and repository-aligned: it adds an analytic clipping/back-projection engine, coordinate utilities, standard package exports, and a conventional changelog fragment.
