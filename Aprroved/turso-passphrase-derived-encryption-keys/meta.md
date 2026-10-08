---
Repository: https://github.com/tursodatabase/turso
Issue: N/A
Commit: 7e12fb82e022bd581c259ad54a91daa7727c8b2f
Language: rust
Title: Passphrase-derived encryption keys
---
# Passphrase-derived encryption keys

Add a passphrase path to the encrypted-database key handling: a new PRAGMA key that takes a passphrase and derives the raw key from it with PBKDF2-HMAC-SHA256. The derived key drives the same encryption context, chosen with PRAGMA cipher, as a raw key would. The passphrase is taken as text, and a blank passphrase (empty or only whitespace, including non-ASCII Unicode whitespace) or a non-text value is rejected. The derived key is PBKDF2 of the passphrase's exact UTF-8 bytes, with no Unicode normalization, together with a salt and an iteration count; its length is the key size the cipher needs: sixteen bytes for the 128-bit ciphers and thirty-two for the 256-bit ones. The derived key is exactly the key a raw hexkey of the same bytes would install.

The sixteen-byte salt is stored with the database, so a later connection reopens it from the passphrase alone, without supplying the salt again. PRAGMA kdf_salt overrides it with an explicit hexadecimal value that must decode to exactly sixteen bytes, stored the same way; reading PRAGMA kdf_salt returns the database's sixteen-byte KDF salt as lower-case hexadecimal, or nothing when the database has no KDF salt. Only a database created through the passphrase path carries one, so an unencrypted database, a database created with a raw key, and a connection that has merely staged a passphrase or salt without deriving a passphrase key all report nothing.

PRAGMA kdf_iter is the iteration count, a positive integer that defaults to 200000 when never set; zero, a negative number and a non-integer are rejected. Any rejected value changes nothing and leaves whatever passphrase, salt, iteration count or cipher was already set still in force.

The key is derived, and the encryption context installed, the moment a cipher and a passphrase are both present. The salt and iteration count must be set before that point; setting either afterwards is refused. Once this passphrase-derived context is installed the key is fixed: re-setting the passphrase or the cipher, or joining a raw hexkey to it, is refused, whatever the value. A passphrase, salt or iteration count that does not reproduce the stored key makes the database fail to open with the ordinary decryption failure, not a distinct passphrase error. PRAGMA hexkey stays the raw path; supplying both a passphrase and a raw hexkey on one connection is rejected rather than letting one win.
