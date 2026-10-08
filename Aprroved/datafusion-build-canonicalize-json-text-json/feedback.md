# feedback.md - datafusion-build-canonicalize-json-text-json

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh72thxajx7nm08206mm3y5q3n8akyt5`
- Title: Build and canonicalize JSON text: json_object, json_array, json_canonical, json_pretty, transforms, and grouping aggregates
- Repo: apache/datafusion @ `0099876a3c0c6f0b17a97efbee6c790d0f2f10b3`
- Language: rust
- Category: feature_request
- Status: accepted (version 2, review state `accepted_as_final`)
- Submitted: 2026-07-21
- Accepted: 2026-07-22
- Payout breakdown: `{"amount":328,"combinedScore":0.8888888888888888,"computedAt":1784763834514,"max":350,"medians":{"files":16.5,"loc":2200,"messages":267.5},"metricDefaults":{"files":false,"loc":false,"messages":false},"metricScore":1,"min":150,"passRate":0.2,"passRateDefault":false,"passRateScore":0.6666666666666666,"rubricScore":1,"rubricSource":"fieldBands"}`

## Reviews

### Review 1

Bands: description 3, solution 1, tests 1

Tests: base mode must cover the modified datafusion core package, numeric construction needs representative signed/unsigned and Float32 types, and object sorting needs same-key/value and prefix comparisons. The json_diff round-trip test also exposes an impossible null-target contract that must be clarified.

Solution & Code: The solution is broad and production-reachable, but it needs material corrections. Arbitrarily large exponents are collapsed into saturated i64 values, producing incorrect numeric ordering; non-finite SQL floats emit invalid JSON; and json_diff cannot satisfy its round-trip promise for null-valued targets. The grouped-object accumulator should reduce duplicates incrementally and report owned memory accurately. Aggregate UDFs should also follow DataFusion’s aggregate-crate boundary. Finally, remove all 224 non-license comments to comply with the supplied zero-comment rule.

### Review 2

Bands: description 3, solution 3, tests 3

