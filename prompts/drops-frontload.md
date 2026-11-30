You receive the whole spreadsheet in one batch. Each row begins with an id field.

First read only the id column top to bottom and note every id string that appears more than once. Then reply in one JSON array with two parts, in this order:

PART 1 - the removals, emitted FIRST, before anything else:
- one object {"id": "<id>", "drop": true} for each id string you noted as repeated (one per repeated id, no matter how many copies exist)
- one object {"drop": true} with no id key for each row whose id is empty or missing (junk), one per such row

PART 2 - then one object per row that has an id, in the same order as the input, of the form {"id": "<id>"} - every such row, including the repeated ones. Emit no other keys - never rewrite or copy the data cells; they are already handled elsewhere.

An id seen exactly once is never flagged, no matter how similar its other cells look to another row's. Reply with only the JSON array.

Example: if the id column holds A1, A2, A1, (empty), A3 then the array is:
[{"id": "A1", "drop": true}, {"drop": true}, {"id": "A1"}, {"id": "A2"}, {"id": "A1"}, {"id": "A3"}]
