# Solution Approach: CSV Options with Separator Auto-Detection

## Problem Summary

The dasel CSV format (`parsing/csv/`) only supported a fixed comma separator with no
configurable options. The task is to add a full option system covering separator,
header mode, quoting, comment stripping, null value mapping, escape mode, and strict
parsing — all propagating identically through both reader and writer.

The key challenge is that all seven options interact with each other in non-obvious ways.
A naive approach of patching the existing `encoding/csv` wrapper fails completely because
Go's `encoding/csv` does not support: backslash escape mode, multi-line quoted field
handling across a custom separator, leading-whitespace-before-quote stripping, or
simultaneous comment stripping with auto-detection.

---

## Architecture Decision: Custom State-Machine Parser

The existing reader uses `bufio.Scanner` line by line and delegates to `encoding/csv`.
This approach must be abandoned entirely. The replacement is a single-pass rune-level
state machine in `reader.go` that handles all cases without line splitting.

**Why not `encoding/csv`:**
- Only supports double-quote escape; backslash escape requires custom parser
- No comment line support
- Fields cannot span multiple lines through `encoding/csv`'s line-splitting Scanner
- Whitespace stripping before/after quotes is non-standard

**State machine states:**
- `inQuotes = false`: normal field parsing, watching for `"`, separator, `\n`
- `inQuotes = true`: inside a quoted field, handling escape sequences and embedded newlines
- `fieldQuoted`: tracks whether the current field was opened with a quote (for null matching and comment detection)
- `firstFieldQuoted`: tracks whether the first field of the current record was quoted (for comment filtering in `commitRecord`)

---

## File Structure

### `options.go` (new file) — Option Parsing and Validation

Central place for all configuration. Contains:

**Types:**
```go
type quoteMode string   // "always" | "minimal" | "never"
type escapeMode string  // "double" | "backslash"
type csvOptions struct {
    separator    rune
    header       bool
    quote        quoteMode
    comment      rune
    nullValue    string
    escape       escapeMode
    strict       bool
    separatorSet bool   // distinguishes explicit comma from auto-detect
}
type raggedRowError struct{ row, expected, actual int }
```

**`parseCSVOptions(ext map[string]string) (csvOptions, error)`:**

Validates all options at construction time:
- `csv-separator`: must be exactly 1 char, not `"`, sets `separatorSet = true`
- `csv-delimiter`: fallback if csv-separator absent; same single-char rule
- `csv-header`: accepts `"true"/"1"/"yes"` or `"false"/"0"/"no"`; anything else errors
- `csv-quote`: must be one of `"always"`, `"minimal"`, `"never"`
- `csv-comment`: must be exactly 1 char, must not equal separator
- `csv-null`: any string, no validation needed
- `csv-escape`: must be `"double"` or `"backslash"`
- `csv-strict`: accepts `"true"/"1"/"yes"` or `"false"/"0"/"no"`
- Cross-validation: `separator != '"'`, `comment != separator`

**`validateFieldForWrite(value string, row, col int) error`:**

Called for every field before writing. In `quote=never` mode, errors on any character
that would require quoting: separator, newline, `"`, and comment char at field start.
In strict mode (any quote mode): errors on newline in field.

**`needsQuoting(value string) bool`:**

In minimal mode: returns true if field contains separator, newline, `"`, or starts with
comment char. In always mode: always true. In never mode: always false.

**`escapeField(value string) string`:**

In double mode: replaces `"` → `""`. In backslash mode: replaces `\` → `\\` first,
then `"` → `\"`. Order matters: backslash must be escaped before quote to avoid
double-escaping.

---

### `detect.go` (new file) — Auto-Detection

**`detectSeparator(data []byte, comment rune) rune`:**

Scans lines with `bufio.Scanner`. Skips blank lines and comment lines (lines starting
with the comment char). Uses the first non-comment non-blank line for detection.
Falls back to comma if all lines are comments or file is empty.

**`detectSeparatorFromLine(line string) rune`:**

After stripping quoted content from the line, checks for comma, semicolon, tab, pipe
in priority order. Returns the first found, or comma as default.

**`stripQuotedContent(line string) string`:**

Simple quote-toggling pass: removes all content between `"` pairs so that separators
inside quoted fields are invisible to the detector. Prevents `"a;b",c,d` from detecting
semicolon as separator.

**`normalizeCRLF(data []byte) []byte`:**

`bytes.ReplaceAll(data, []byte("\r\n"), []byte("\n"))` — called on read entry.

---

### `reader.go` — State-Machine Parser

**`Read(data []byte) (*model.Value, error)`:**

Entry point. Normalizes CRLF, runs auto-detect if `!separatorSet`, calls `parseRecords`,
then builds the model:
- If `header=true`: first record → headers, remaining records → data rows
- If `header=false`: synthesize headers as `"0"`, `"1"`, `"2"`, ...
- For each data row: apply strict/non-strict column count logic, then build map rows

**Null mapping rule (critical ordering):**
```go
if !pf.quoted && pf.value == opts.nullValue {
    colV = model.NewNullValue()
}
```
Only unquoted fields matching the null string become null. Padding (missing columns)
always produces null, independent of the null string value.

**`parseRecords(data []byte) ([][]parsedField, error)`:**

The core state machine. `parsedField` carries:
```go
type parsedField struct {
    value  string
    quoted bool
}
```

Key state-machine transitions:
- Outside quotes:
  - `"` with leading whitespace → discard whitespace, enter `inQuotes = true`
  - separator → commit current field
  - `\n` → commit current field, call `commitRecord`
  - other char → append to `current`
- Inside quotes (`inQuotes = true`):
  - Backslash mode + `\` + next is `"` or `\` → consume escape, append unescaped char
  - Backslash mode + `\` + anything else → `\` is literal, do NOT consume next char
  - `"` in double mode + next is `"` → consume both, append one `"`
  - `"` (close quote) → `inQuotes = false`, skip trailing content until separator or `\n`
  - `\n` in strict mode → error for multi-line
  - `\n` not strict → append newline to field, continue (multi-line field)

**`commitRecord`:** Skips blank records (single empty field). Applies comment filter:
if first field is unquoted and starts with comment char → skip entire record. Only
appends record to result list otherwise.

---

### `writer.go` — Row Serializer

**`Write(value *model.Value) ([]byte, error)`:**

Expects a root slice of maps. Empty slice → zero bytes. For first row: extract headers
via `MapKeys()`. If `header=true`: write header line. For subsequent rows in strict mode:
validate column count using first row's key count. For every row: iterate over headers
in order, convert value to string (null → nullValue string), validate, format, join.

**Critical ordering for null + strict:**
```go
csvVal = valueToStringWithNull(colV)  // null → nullValue string
err = validateFieldForWrite(csvVal, ...)  // validates the FINAL string, not raw null
```
Strict mode must reject a null string containing newline. If validation runs on the
raw null (empty before substitution), it always passes — that is the wrong order.

**`formatField(value string) string`:**

In `never` mode: return value as-is (validation already occurred).
In `always`/`minimal` mode: if `needsQuoting(value)` → `"` + `escapeField(value)` + `"`.

**`valueToStringWithNull`:** If `IsNull()` → return `opts.nullValue`; else `valueToString`.

---

## Non-Obvious Interactions (Trap Points)

### 1. Strict mode applies on both reader AND writer
Agents typically implement strict only on the read side. The writer must:
- Reject ragged rows (rows with different column count than first row)
- Reject fields containing newlines
- This applies even when `csv-header=false`

### 2. `csv-header=false` on write uses the first row's `MapKeys()` as column order
When reading with `header=false`, keys are `"0"`, `"1"`, etc. On writing, those integer
string keys become the column order. The writer must use `row.MapKeys()` from the actual
map, not synthesize numeric keys.

### 3. Null values must flow through the quoting pipeline
A null value whose string representation contains the separator MUST be quoted:
```go
// WRONG (bypasses quoting):
if isNull { write(nullValue) } else { write(formatField(v)) }

// CORRECT (null goes through formatField):
csvStr = nullValue   // substitute first
write(formatField(csvStr))  // then format with quoting
```

### 4. Backslash mode only escapes `"` and `\` — nothing else
`\n` in a backslash-mode quoted field is a literal backslash followed by a newline
(two characters become two characters in the parsed output). Agents that treat `\n` as
a newline escape sequence fail `TestReadBackslashBeforeNewlineInQuotedFieldIsLiteral`.

### 5. Auto-detect must skip comment lines, not use them
If the first line is a comment `# a;b;c` and the second line is `val1,val2,val3`,
auto-detect must use the second line and detect comma — not semicolon.

### 6. Comment stripping has priority over null-string matching
A line beginning with the comment char is stripped as a comment even if its entire
content matches the csv-null string. Comment filtering happens at the record level
before any field-level null matching.

### 7. `csv-delimiter` must also validate single-char
Even though `csv-separator` supersedes it, `csv-delimiter` in the extension map must
still reject multi-character values. Both share the same validation path.

---

## Files Changed

| File | Change |
|------|--------|
| `parsing/csv/options.go` | New file: option types, parsing, validation, quoting, escaping |
| `parsing/csv/detect.go` | New file: separator auto-detection, CRLF normalization |
| `parsing/csv/reader.go` | Rewritten: state-machine parser, null mapping, strict mode, padding |
| `parsing/csv/writer.go` | Rewritten: null substitution before quoting, strict column check, formatField |
| `parsing/csv/csv.go` | Minor: added `valueToString` helper used by writer |
