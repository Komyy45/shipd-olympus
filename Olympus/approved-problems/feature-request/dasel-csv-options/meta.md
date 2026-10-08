# Add configurable CSV parsing and writing options with separator auto-detection

Add configurable CSV options propagating through both reader and writer.

- csv-separator accepts one character (not the double-quote character); multi-character values error. csv-separator supersedes the existing csv-delimiter option; csv-delimiter also accepts one character and errors if multi-character.
- csv-header accepts true or false (default true).
- csv-quote accepts "always", "minimal", or "never" (default "minimal"). Minimal quoting also applies to fields beginning with the comment character.
- csv-comment accepts one character; multi-character values error; must not equal separator.
- csv-null specifies the null string (default empty string, meaning every unquoted empty field maps to null).
- csv-escape accepts "double" or "backslash" (default "double"). csv-escape double doubles the quote character inside quoted fields. csv-escape backslash uses backslash to escape only the quote character and the backslash itself inside quoted fields; a backslash before any other character including newline is literal and not treated as an escape sequence.
- csv-strict accepts true or false (default false).
- All options validate at construction time; invalid values return errors.
- Quoted fields may span multiple lines with embedded newlines preserved.
- Leading whitespace before an opening quote is discarded; trailing content after a closing quote is discarded; whitespace inside quotes is preserved.
- A quoted field starting with the comment character is not a comment.
- Comment line stripping has priority over null-string matching; a line beginning with the comment character is stripped as a comment even if its content matches the csv-null string.
- Only unquoted fields matching csv-null map to null; quoted fields matching csv-null remain strings.
- Comment lines are stripped before header detection.
- csv-header false treats all rows as data with zero-based integer keys.
- csv-strict true rejects ragged rows and multi-line quoted fields. Non-strict pads short rows with null values regardless of the csv-null setting and silently drops extra columns.
- Write csv-strict true requires uniform column count and rejects multi-line field values; this applies regardless of whether csv-header is true or false.
- Write quote "never" errors if any field requires quoting.
- Empty slice writes zero bytes.
- CRLF normalized to LF on read.
- When no separator is explicitly set, auto-detect from the first non-comment line ignoring quoted content with priority comma, semicolon, tab, pipe; default to comma if none found.
