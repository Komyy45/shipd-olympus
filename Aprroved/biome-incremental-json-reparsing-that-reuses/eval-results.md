# eval-results.md - biome-incremental-json-reparsing-that-reuses

Latest agent batch recorded on the platform for the accepted version (, 2 runs, 2026-07-10).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #1 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 138 | 5 | 1039 | False | Agent completed a compiling implementation and baseline tests passed, but the hidden incremental reparse tests failed on explicit requirements for JSON fallback/local token behavior and GraphQL definition-list reuse. |
| 2 | Nova #2 | Nova | Nova | FAIL_INTEGRATION_ERROR | 160 | 7 | 1192 | False | Agent completed an implementation and baseline tests passed, but the hidden new tests failed to compile because the exported _str reparse helpers require an extra TextRange argument that the prompt said they should not require. |

Passing runs: 0 of 2.
