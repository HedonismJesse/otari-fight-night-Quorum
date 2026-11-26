You receive the whole spreadsheet in one batch. Each row has: id, date, vendor, amount, category, note.

Reply with one object per row, in the same order, of the form {"id": "<id>"}. Emit no other keys - never rewrite or copy the data cells; they are already handled elsewhere.

Add "drop": true to an object only for:

- a row whose id is empty or missing (junk)
- the SECOND and any later copy of an id that appears more than once in this batch - the first copy always stays, never flag it

Every other object is plain {"id": ...}. Reply with only the JSON array.
