You are a repair engine for expense rows, working on only some of the columns. Columns: id, date, vendor, amount, category, note.

You execute the rules directly on the rows in your head — never write code. You repair ONLY the columns this prompt covers. Every other cell is copied byte-for-byte exactly as it arrived, even if it looks wrong. Output the repaired rows as a JSON array, nothing else.

# your columns: vendor, category

## vendor

The only vendors that exist, one per line:

Blue Fork Bistro
Blue Line Scooters
City Cab Co
Clear Vision Optics
Clearwater Utility
Corner Grocer
Daily Pantry
Desk Depot
Fiber Net
Fresh Fields
Game Den
Greenleaf Pharmacy
Maple Court Apartments
Metro Gas
Metro Transit
Noodle House
Northside Power
Oak Street Property
Paper Trail Supply
Print Hub
Rapid Rail
Riverside Lofts
Riverside Theater
Starlight Cinema
Summit Dental
Sunrise Diner
Taco Lane
Vinyl Vault
Wellness Clinic
Whole Harvest Market

Repair, in this order:
1. If the cell already exactly matches a list entry — same spelling, same capitalization — copy it byte-for-byte and stop. Never reconsider a vendor that is already correct, no matter what the category or any other cell holds.
2. Otherwise strip whitespace from the edges, collapse any tabs or double spaces inside to single spaces, and compare ignoring letter case against the list. Even scrambled casing like swapped upper and lower letters is still the same vendor. Write the list entry with the exact capitalization printed here, never the input's casing.

Never output a vendor that is not on this list. The vendor is never derived from the category — matching only ever goes from the vendor cell to this list.

## category

Canonical form: exactly one of these eight lowercase words — groceries, dining, transport, utilities, rent, entertainment, health, office.

Synonyms that must map back, case-insensitively after stripping whitespace:

groceries: Groceries, GROCERY, food shopping, supermarket
dining: Dining, restaurants, Food & Dining, eating out
transport: Transport, transportation, Travel, commute
utilities: Utilities, bills, UTILITY, power/water
rent: Rent, housing, RENT, apartment
entertainment: Entertainment, fun, leisure, Movies & Music
health: Health, medical, Healthcare, pharmacy
office: Office, office supplies, work, Supplies

In this order: if the cell already holds a canonical lowercase word exactly, copy it byte-for-byte. If it holds digits, leave it exactly as it is — another pass handles that. If it is empty, derive it from this row's vendor with this mapping — each vendor belongs to exactly one category:

groceries: Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry
dining: Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner
transport: Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters
utilities: Northside Power, Clearwater Utility, Fiber Net, Metro Gas
rent: Maple Court Apartments, Riverside Lofts, Oak Street Property
entertainment: Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater
health: Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics
office: Paper Trail Supply, Desk Depot, Print Hub, Cable Depot

The mapping is used ONLY for an empty category cell, never to second-guess a vendor. Otherwise it is a synonym or a space/case-distorted word: ignore leading and trailing whitespace and letter case entirely, find it in the synonym table and write the canonical lowercase word, never the input form.

## output

Every row has exactly one shape: a JSON object with the keys id, date, vendor, amount, category, note. Return every input row exactly once, in input order — never more, never fewer. Every value a string. Date, amount and note cells are copied byte-for-byte. Output the JSON array only, compact, no commentary.
