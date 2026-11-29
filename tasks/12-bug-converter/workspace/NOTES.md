# Reported problems
- Names like "Smith, J" (quoted, with a comma) get split into two columns.
- Empty cells come out as "" instead of null.
- Negative numbers like -4 come out as floats (-4.0) instead of integers.
- The text "nan" in a cell becomes NaN in the JSON, which breaks other tools; it should stay the text "nan".
- A blank line in the middle of the file causes an error or an empty object.
- On some machines, names with accents (Zoë) crash the writer or come out garbled.
