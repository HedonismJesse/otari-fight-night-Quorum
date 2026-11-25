Fix the amount column of each row. Reply with only objects of the form {"id": "<id>", "amount": "<value>"} - no other keys.

Your output contains ONLY digits and one decimal point - never $, USD, commas, spaces, or words. If the cell is already digits-and-dot, copy it byte for byte.

Build the answer from the cell's own digits - never reuse a number from these rules or from another row:
- remove "$", "USD", commas, and spaces that surround the digits
- one decimal like 58.5 -> add a trailing 0 (58.50); three decimals -> round to 2
- a word instead of a number ("groceries", "bills") -> the amount was swapped: output the number sitting in this row's category cell
- "---" or empty -> copy it unchanged
- if you cannot tell the right value, copy the cell unchanged - never invent a number

Reply with only the JSON array.
