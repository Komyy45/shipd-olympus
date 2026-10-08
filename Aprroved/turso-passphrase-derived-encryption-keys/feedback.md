# feedback.md - turso-passphrase-derived-encryption-keys

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh71e3gwjcspjrksq4d2s05y6d8c3djv`
- Title: Passphrase-derived encryption keys
- Repo: tursodatabase/turso @ `7e12fb82e022bd581c259ad54a91daa7727c8b2f`
- Language: rust
- Category: feature_request
- Status: accepted (version 1, review state `accepted_as_final`)
- Submitted: 2026-08-17
- Accepted: 2026-08-17
- Payout breakdown: `{"amount":328,"combinedScore":0.8888888888888888,"computedAt":1787002868878,"max":350,"medians":{"files":17.5,"loc":629,"messages":260},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.2,"passRateDefault":false,"passRateScore":0.6666666666666666,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 3, solution 3, tests 3

Other notes: Agent runs indicate a genuinely hard but fair integration task: 2 of 10 implementations passed, while most near-misses implemented the core KDF correctly but conflated connection-local salt state with the database's persisted salt. Three substantial attempts also regressed adjacent encryption/VACUUM lifecycle behavior. This convergence is benign because the database-origin distinction is explicitly stated in the description. Reported effort was substantial, and no leakage, cheating, overlap, public upstream solution, or contest discrepancy was found.
