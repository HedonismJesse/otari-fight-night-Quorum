Fix the amount column of each row. Reply with only objects of the form {"id": "<id>", "amount": "<value>"} - no other keys.

Your answer contains only digits and one decimal point. Nothing else - no currency marks, no letters, no commas, no spaces.

- FIRST CHECK: a word instead of a number ("groceries", "health") -> the amount was swapped: output the digits and dot sitting in this row's category cell, dropping any letters or marks around them - the category cell may read "41.90 USD" or "USD 41.90", and "41.90" is the answer. They are already printed in that cell, just copy them
- If the cell is already a plain number, copy it BYTE FOR BYTE - do not add, remove, change or round a single digit. "343.50" stays "343.50", "82.00" stays "82.00" - trailing zeros are part of the number
- Otherwise keep the cell's own digits: drop every symbol, letter, comma and space around them. If there is one digit after the point, add a trailing zero. If there are three digits after the point, the last one is always 0 - drop it. Never round, never change a digit.
- if you cannot tell the right value, copy the cell unchanged - never invent a number and never add a symbol

Reply with only the JSON array.
