---
Repository: https://github.com/pola-rs/polars
Issue: N/A
Commit: 8a078c3f2b5bf0d451a5ce6474d39ac99d4eae73
Language: rust
Title: Value-aware JSON schema inference with a type-reconciliation lattice
---
# Value-aware JSON schema inference with a type-reconciliation lattice

Add opt-in, value-aware JSON schema inference to polars-json, and wire it through the JSON-array reader.

Expose options-aware companions to infer: infer_with_options(&BorrowedValue, &InferOptions) types one value, infer_records(&[BorrowedValue], &InferOptions, Option<usize>) folds a record slice (reading at most that count), coerce_pair(&ArrowDataType, &ArrowDataType, &InferOptions) joins two types, and common_supertype(&[ArrowDataType], &InferOptions) folds a set; each returns PolarsResult<ArrowDataType>. InferOptions is a Default struct of public bool switches, all off; infer equals infer_with_options under defaults. The reader gains options-aware deserialization, coercing string numbers, booleans and nulls when a switch is on; JsonReader::with_infer_options(InferOptions) makes the JSON-array reader honor them during inference and, with a string-parsing switch, deserialization.

Reconcile differing types thus. A null is absorbed by anything, and irreconcilable types fall back to string. A boolean combines with a number as that number. Two numbers combine to the narrowest holding both: an integer with a float becomes Float64; a signed with an unsigned widens to a signed type covering it (128 bit max), never a lossy float. Offset-aware timestamps in different zones reconcile to UTC (+00:00) at the finer unit; a date and a timestamp reconcile to that timestamp; a naive and an offset-aware one do not mix. An array becomes a list of its elements; structs union fields in first-seen order. The join is commutative, associative (decimals apart), monotone, and yields the tightest supertype of both, so the merged type is order-independent. A decimal meeting an integer stays a decimal; meeting a float, or over 38 digits, becomes Float64.

Each switch adds one behavior. try_parse_dates reads ISO-8601 date, time or date-time strings (T or space) as Date32, a nanosecond Time64, or a microsecond Timestamp (nanosecond with sub-microsecond digits); offset-aware ones normalize to UTC. shrink_integers types an array's integers by observed range: narrowest unsigned when all non-negative, else narrowest signed. infer_decimals reads fixed-point strings as a decimal (largest scale seen, precision for the integer digits), before parse_numeric_strings; an integer-shaped or exponent string is not one. parse_numeric_strings and parse_bool_strings read numeric and true/false strings as numbers and booleans, though a zero-padded integer stays text and a whole number beyond the signed 128-bit range (even if it fits u128) becomes float. parse_null_strings treats an empty or literal null as null. track_nullability marks a field or element non-nullable unless a record leaves it null or absent. strict turns a conflict into an error naming the field.
