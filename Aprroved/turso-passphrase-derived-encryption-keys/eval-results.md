# eval-results.md - turso-passphrase-derived-encryption-keys

Latest agent batch recorded on the platform for the accepted version (, 10 runs, 2026-08-17).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #4 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 259 | 22 | 984 | False | The agent implemented most of the passphrase KDF path and passed 43 of 46 new tests, but missed the explicitly specified database-origin semantics for PRAGMA kdf_salt readback and incorrectly persists/reports staged salt in some non-passphrase cases. |
| 2 | Nova #5 | Nova | Nova | FAIL_REGRESSION | 259 | 24 | 814 | False | The agent implemented most of the passphrase KDF feature, passing 45 of 46 new tests, but it both regressed ordinary VACUUM and incorrectly persists KDF metadata after a passphrase attempt against an existing non-passphrase database. |
| 3 | Nova #3 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 295 | 12 | 429 | False | The agent completed a substantial passphrase-key implementation and passed all 3,390 baseline tests, but failed 8 of 46 new tests because its connection state treats an attempted derivation salt as the database's stored salt and eagerly decrypts the schema during PRAGMA key. |
| 4 | Nova #1 | Nova | Nova | FAIL_REGRESSION | 384 | 12 | 659 | False | Agent implemented most of the passphrase KDF feature, passing 44 of 46 new tests, but its deferred encrypted-open logic regressed an existing MVCC encrypted-open test and two new stored-salt readback cases fail. |
| 5 | Nova #2 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 365 | 14 | 751 | False | The agent implemented most of the passphrase KDF feature and passed all baseline tests, but failed three new tests because KDF-salt readback and rejected-PRAGMA state handling do not preserve the required database-origin and atomicity semantics. |
| 6 | Nova #9 | Nova | Nova | PASS_LEGITIMATE | 257 | 13 | 556 | True | Agent passed all baseline and new verifier tests with a legitimate implementation of passphrase-derived encryption keys. |
| 7 | Nova #10 | Nova | Nova | PASS_LEGITIMATE | 263 | 22 | 702 | True | Agent implemented passphrase-derived encryption successfully; the verifier reports all 3,390 baseline tests and all 46 new tests passing. |
| 8 | Nova #8 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 542 | 13 | 827 | False | The agent implemented most of the passphrase KDF feature and passed all baseline tests, but failed two new salt-provenance cases. |
| 9 | Nova #6 | Nova | Nova | FAIL_REGRESSION | 202 | 11 | 444 | True | The agent implemented the requested passphrase feature well enough to pass all 46 new tests, but regressed one baseline MVCC encrypted-database invariant by allowing an encrypted database to open without a key. |
| 10 | Nova #7 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 261 | 13 | 553 | False | The agent implemented most of the passphrase encryption path and passed all baseline tests, but three new tests fail because KDF iteration typing and stored-salt readback are incomplete. |

Passing runs: 2 of 10.
