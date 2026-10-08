---
Title: Add a delta command that replays one RDB dump into another
Repository: https://github.com/HDT3213/rdb
Language: Go
---

# Add a delta command that replays one RDB dump into another

Add a `delta` command that writes the Redis commands a server holding the data of one RDB dump needs in order to end up with the data of another. The library call is `helper.DeltaToAOF(oldRdbFilename, newRdbFilename, aofFilename string, options ...interface{}) error`, writing the same RESP format as `ToAOF`, and the command line form `rdb -c delta -o delta.aof old.rdb new.rdb` writes exactly the same file.

Replaying the output, starting in database 0, on a server that holds exactly the old dump's data has to leave exactly the new dump's data: the same keys in the same databases with the same types and values, and the same key and hash field expirations. Expirations are absolute Unix milliseconds and are never compared with the clock. Redis's own rules apply to the replay, so remember that SET clears a key's expiration and HSET clears the expiration of each field it writes. Keys holding a stream in either dump are left out and never appear in the output.

The output is a delta, not a copy. Two identical dumps give an empty file. A key whose value and expirations did not change never appears, however either dump encodes it, and a key whose only change is its expiration gets only PEXPIREAT or PERSIST. In hashes, sets and sorted sets, a field or member whose value, score and expiration are unchanged is never mentioned. A list that only gained elements at its end, or only at its start, is extended by pushing exactly those elements.

The commands used are SELECT, DEL, SET, RPUSH, LPUSH, LTRIM, HSET, HMSET, HDEL, SADD, SREM, ZADD, ZREM, PEXPIREAT, PERSIST, HPEXPIREAT and HPERSIST, without optional flags. The two hash field commands take their Redis 7.4 form, `HPEXPIREAT key unix-time-milliseconds FIELDS numfields field [field ...]` and `HPERSIST key FIELDS numfields field [field ...]`, where numfields is the number of fields that follow. No command carries more than 100 elements, members or fields, a field with its value or a member with its score counting once, so bigger changes are split across several commands.

Running the command twice on the same dumps gives byte-identical output. The regex option, `-regex` on the command line and `helper.WithRegexOption` in the library, limits the comparison to keys it matches in either dump, and the other filter options do not apply to delta. `DeltaToAOF` returns an error when a path is empty or a dump is missing.
