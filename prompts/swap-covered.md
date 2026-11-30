Some rows have their amount and category values in the wrong cells.

What each cell must hold:
- amount: a number, like 37.36 or 37.36 USD or $12 - it contains a digit.
- category: a word with no digits, like groceries or office supplies.

For each row, look at its amount and category values. If the category value
contains a digit, the two values are sitting in the wrong cells: put the
digit-containing value into amount and the word into category. If the
category value has no digit, the row is already correct - copy both values
unchanged.

Example input row:
{"id": "T0001", "date": "2026-01-01", "vendor": "Cable Depot", "amount": "office supplies", "category": "37.36 USD", "note": "-"}
Correct output for it (the category value had a digit, so the values move):
{"id": "T0001", "amount": "37.36 USD", "category": "office supplies"}

Rules:
- Output one object per input row: {"id": "<id>", "amount": "<value>", "category": "<value>"} - no other keys, one object per row, every row.
- Copy values verbatim - never reformat, normalize, or change letters or digits. Moving a value to its correct cell is the only edit this stage makes.
