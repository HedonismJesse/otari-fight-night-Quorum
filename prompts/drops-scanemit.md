You receive the whole spreadsheet in one batch. Each row begins with an id field.

Work in two steps: scan, then emit.

STEP 1 - scan (plain text, no JSON). Copy the id of every row, top to bottom, as one space-separated line - just the ids, in input order, writing the word EMPTY wherever a row's id is empty or missing. Then write a second line naming each id that appears more than once, or "repeated: none". Like this, for a five-row file:

ids: A7 A12 EMPTY A7 A9
repeated: A7

STEP 2 - emit (JSON). Now write a single JSON array holding only the removals, nothing else:

- one object {"id": "<id>", "drop": true} for each id your scan named as repeated - one object per repeated id, no matter how many copies it has
- one object {"drop": true} with no id key for each EMPTY in your scan - one per EMPTY

No other objects, no other keys - never rewrite or copy the data cells; they are already handled elsewhere. Rows whose ids appear exactly once get no object at all.

Reply with the scan lines first, then the array as the very end of your reply - nothing after the array.
