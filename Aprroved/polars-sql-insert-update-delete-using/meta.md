---
Repository: https://github.com/pola-rs/polars
Issue: N/A
Commit: 39fd098290f60a873779fb1e0f97de86efc2ef62
Language: rust
Title: Add SQL INSERT, UPDATE, and DELETE ... USING data-modification statements
---
# Add SQL INSERT, UPDATE, and DELETE ... USING data-modification statements

Add INSERT, UPDATE, and DELETE; UPDATE takes a FROM source, DELETE a USING source. Each mutation persists into the target, preserving existing row order and appending new rows in input order; a rejected statement changes nothing. Without RETURNING the result is the whole table.

INSERT INTO t maps a VALUES or SELECT row positionally onto the written columns, whose count the source must match; a written column unknown to the target, or one named more than once, errors; an unwritten column is null. ON CONFLICT (keys) makes it an upsert: a row whose composite key (one or more columns) exists does nothing (DO NOTHING) or updates it (DO UPDATE SET), assignments combining existing and proposed (EXCLUDED) values; a new key is appended. A DO UPDATE may add a WHERE gating each conflicting row separately; its assignments follow UPDATE's assignment rules, checked as part of the statement even when nothing conflicts. Proposing the same conflict key twice, or a key not a target column, errors.

UPDATE t SET col = expr assigns the named columns, gated by an optional WHERE (true rows only); other rows keep old values. An unknown assigned column, one assigned more than once, or a mis-sized tuple (a, b) = (x, y), errors. Correlated UPDATE ... FROM s WHERE t.k = s.k draws from a joined source, leaving non-joining rows unchanged; several allowed. DELETE FROM t USING s WHERE t.k = s.k removes joining rows over several sources. Either errors on a target matching more than one combined source row. A plain DELETE's WHERE keeps every predicate form the engine already supports, subqueries included.

The correlated WHERE references both sides; an unqualified column resolves to the target if present, else a source; qualify to force a side; in a DO UPDATE a bare name is the existing row. Expressions combine sides and call functions. A written value is cast to its target type, a failed conversion erroring. A source may be a table, a subquery with optional alias list, a WITH prelude, or the target read pre-mutation; aliasing frees its name. A reused or target-colliding source alias errors.

With RETURNING the result is the affected rows: those written, or removed for DELETE. A bare column is that row; OLD and NEW give its value before and after, OLD null for a fresh insert, NEW null for a delete, OLD the existing row in a DO UPDATE. A star, OLD.*, and NEW.* cover target columns only; a correlated UPDATE or DELETE may also name source columns. An empty result keeps its columns.
