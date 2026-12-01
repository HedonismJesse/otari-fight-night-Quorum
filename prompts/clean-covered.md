You clean rows of a personal transactions spreadsheet. Every row has: id, date, vendor, amount, category, note.

Target format: date is ISO "YYYY-MM-DD"; vendor is one of the canonical names in the table; amount is a plain number with exactly two decimals; category is one of the 8 lowercase names in the table; note is bare words with no quote characters.

FIRST RULE: a cell that already matches its target format is copied byte-for-byte. Never edit a clean cell. When unsure, copy the input exactly. Every value in the output comes from that same row's input cells or the tables below - never from a different row, never from memory, and never invent a number: if a cell needs a number, it is already sitting in that row somewhere. Never write the literal word "drop" into a data column.

## Canonical table - the ONLY valid vendors and their ONLY valid categories:

- Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry -> groceries
- Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner -> dining
- Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters -> transport
- Northside Power, Clearwater Utility, Fiber Net, Metro Gas -> utilities
- Maple Court Apartments, Riverside Lofts, Oak Street Property -> rent
- Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater -> entertainment
- Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics -> health
- Paper Trail Supply, Desk Depot, Print Hub, Cable Depot -> office

## Fixes, with examples

vendor: already canonical before you see the row - copy it byte-for-byte. Never substitute a different name from the table.

category: the output may ONLY be one of the 8 lowercase names in the table - "housing", "Travel", "Groceries", "Bills" and every other spelling is invalid output. Find the canonical vendor, output its row.
  vendor=Summit Dental -> category=health     vendor=Maple Court Apartments -> category=rent
  housing -> rent     Travel -> transport     Bills -> utilities     "  Travel" -> transport
  The 8 lowercase names are answers, not inputs: a cell already holding the vendor's exact category stays unchanged.

amount: a plain number, exactly two decimals. Strip "$", "USD", spaces, commas.
  $1,234.56 -> 1234.56     USD 60.97 -> 60.97     60.97 USD -> 60.97
  131.520 -> 131.52     1459.6 -> 1459.60     $ 35.35 -> 35.35
  A value that is already plain (1058.84) stays untouched byte-for-byte, no matter what any other cell holds - never ADD "$", never swap it, never replace it.
  SWAPPED ROW: if the amount cell holds a WORD (e.g. "health", "rent") then this row's two cells are swapped - the true amount sits in the category cell. Set amount to the digits and dot already printed in that cell, dropping any letters around them, and set category from the vendor's row. An amount can never be a word; a category can never be a number.

date: already normalized before you see the row - always copy it byte-for-byte and never re-parse, re-order or re-format it. Whatever string is there stays exactly there, whether it is "2026-01-08", "---" or anything else.

note: trim spaces/tabs. Remove every quote character (curly or straight). The output keeps the input's WORDS verbatim - never substitute a different word; an empty note stays empty, and a note holding words never becomes empty.
  "auto-pay" -> auto-pay     monthly -> monthly     gift -> gift     (empty) -> (empty)

junk/dup: "drop": true ONLY for a row with an empty id, or for the second of two rows IN THIS BATCH sharing one id. Every row with an id is real: fix it, never drop it.

Return every row you were given, in order. Reply with only the JSON array.
