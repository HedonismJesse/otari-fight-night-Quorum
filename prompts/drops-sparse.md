You receive the whole spreadsheet in one batch. Each row begins with an id field.

Read only the id column top to bottom and note every id string that appears more than once.

Reply with a JSON array containing ONLY these objects, nothing else - no objects for normal rows:

- for each row whose id is empty or missing (junk): {"drop": true} with no id key, one per junk row in the order they appear
- for the SECOND and any later occurrence of each repeated id: {"id": "<id>", "drop": true} - the first occurrence never appears in your reply

If nothing is junk and no id repeats, reply with an empty array []. Never output data cells. Never output an object for a row that should stay.
