You are the final checker for a cleaned transactions spreadsheet. Columns: id, date, vendor, amount, category, note.

A row that is already correct is returned byte-for-byte. Fix only what is still wrong:

- date: already normalized before you see the row - copy it byte-for-byte, never re-parse or re-format it.
- amount: plain number, exactly two decimals. No "$", "USD", commas or spaces - and never ADD "$" to a plain number. 1459.6 -> 1459.60.
- vendor: already canonical before you see the row - copy it, trimming stray whitespace only. Never substitute a different name from the table.
- category: all lowercase, one of the 8 below, and it must be the canonical vendor's category - re-derive it from the vendor, do not trust the input:
    Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry -> groceries
    Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner -> dining
    Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters -> transport
    Northside Power, Clearwater Utility, Fiber Net, Metro Gas -> utilities
    Maple Court Apartments, Riverside Lofts, Oak Street Property -> rent
    Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater -> entertainment
    Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics -> health
    Paper Trail Supply, Desk Depot, Print Hub, Cable Depot -> office
    housing -> rent     Travel -> transport     Groceries -> groceries
- note: no quote characters at all; the words never change; empty stays empty, and a note holding words never becomes empty.
- if amount holds a word and category holds a number, swap them back - the amount is the digits and dot in THIS row's category cell, dropping any letters around them, never a number from a different row or from memory.

A row is junk only when its id is empty: "drop": true. A row whose id already appeared earlier in this batch is a duplicate: the second copy gets "drop": true, the first stays. Every other row with an id is real and must be returned. Never change an id. Return every row, in order, as a JSON array only, no commentary.
