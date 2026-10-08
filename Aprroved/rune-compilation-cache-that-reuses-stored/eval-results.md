# eval-results.md - rune-compilation-cache-that-reuses-stored

Latest agent batch recorded on the platform for the accepted version (, 10 runs, 2026-08-16).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #4 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 287 | 12 | 1347 | False | The agent implemented a substantial, functional compilation cache and passed all baseline tests plus 60 of 61 new tests; Cache::prune incorrectly fails when an unreadable entry-shaped path is a directory. |
| 2 | Nova #5 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 112 | 10 | 1064 | False | The agent implemented a substantial compilation cache and passed all 390 baseline tests, but failed 3 of 61 new cache tests because nested module validation, deprecation-sensitive context fingerprinting, and resilient pruning are incomplete. |
| 3 | Nova #3 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 211 | 9 | 1338 | False | The agent implemented a substantial compilation cache and passed all 390 baseline tests, but failed 4 of 61 new cache tests because it missed several stated cache-correctness requirements. |
| 4 | Nova #1 | Nova | Nova | PASS_LEGITIMATE | 163 | 12 | 1149 | True | Agent passed all 390 baseline tests and all 61 new cache tests with a substantive compilation-cache implementation. |
| 5 | Nova #2 | Nova | Nova | PASS_LEGITIMATE | 108 | 11 | 1187 | True | Agent passed all baseline and new tests with a substantive compilation-cache implementation. |
| 6 | Nova #9 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 248 | 8 | 1259 | False | The agent implemented a substantial, legitimate compilation cache and passed all 390 baseline tests plus 59 of 61 new tests, but two required cache behaviors are incorrect: nested loaded modules are not validated/restored correctly, and prune fails on a directory named like an entry. |
| 7 | Nova #10 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 226 | 9 | 1189 | False | The agent delivered a substantial compilation-cache implementation that preserved all baseline behavior, but 4 of 61 new cache tests failed because the cache does not faithfully preserve all build inputs and per-build state. |
| 8 | Nova #8 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 226 | 16 | 1405 | False | The agent delivered a substantial compilation-cache implementation that passes all 390 baseline tests and 60 of 61 new tests, but its cache fingerprint incorrectly canonicalizes static declarations by sorting them. |
| 9 | Nova #6 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 306 | 8 | 1466 | False | The agent delivered a substantial cache implementation that passes all baseline tests and 60 of 61 new tests, but it fails to reuse an unchanged build when the program contains a module imported through another module. |
| 10 | Nova #7 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 134 | 9 | 1395 | False | The agent implemented a substantial, otherwise effective compilation cache: all 390 baseline tests and 60 of 61 new tests passed. The sole failing case is Cache::prune returning an error when it encounters a directory named like a cache entry, rather than surviving that unreadable entry and preserving the usable entry beside it. |

Passing runs: 2 of 10.
