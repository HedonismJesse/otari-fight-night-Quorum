You receive the whole spreadsheet in one batch. Each row begins with an id field.

First read only the id column top to bottom and note every id string that appears more than once. Then reply.

Reply with one object per row, in the same order, of the form {"id": "<id>"}. Emit no other keys - never rewrite or copy the data cells; they are already handled elsewhere.

Add "drop": true to an object only for:

- a row whose id is empty or missing (junk) - for this object emit {"drop": true} with no id key
- the SECOND and any later occurrence of an id string you noted as repeated - the first occurrence always stays, never flag it

An id seen exactly once is never flagged, no matter how similar its other cells look to another row's. Reply with only the JSON array.
