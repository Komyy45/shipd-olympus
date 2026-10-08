# feedback.md - biome-type-aware-no-unsafe-any

Fetched from the platform on 2026-10-08. Not authored locally, so there is no design or iteration history; this file holds what the platform recorded.

- Challenge id: `kh758g4xwg0vvew7tpn5mx86fd89ne7y`
- Title: add type-aware no-unsafe-any nursery rules
- Repo: biomejs/biome @ `d97fffe0aba04cddec66943d6bff3e99d440b451`
- Language: rust
- Category: feature_request
- Status: accepted (version 1, review state `accepted_as_final`)
- Submitted: 2026-07-01
- Accepted: 2026-07-01

## Reviews

### Review 1

Adds five type-aware no-unsafe-any nursery rules (noUnsafeMemberAccess/Call/Return/Argument/Assignment) with correct handling of computed keys, tagged templates, constructor signatures, rest parameters, spreads, async return unwrapping, TS assertion unwrapping, and the internal-unknown-vs-any distinction. Diagnostic messages and notes match the prompt exactly. Tests are properly located spec snapshots plus a configuration-registration integration test. Base test.sh runs unrelated stable specs; new mode runs only the added specs plus the config test. Pass-rate 10% with the single passing run clearing every median floor.
