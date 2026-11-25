Check each row against these shapes. Fix what you can; flag what you cannot.

Every row also carries orig_date, orig_vendor, orig_amount, orig_category, orig_note - the cells as they arrived, before any work. They are the record of the input.

Two restore rules come first:
- If an orig_ cell was already well-formed for its column (year-first dashed date, plain number, an exact listed vendor, an exact lowercase category) and the current cell differs from it, restore the orig_ value byte for byte - correct input must never change.
- If a cell is empty but its orig_ cell held text, restore the orig_ value with only the outer spaces trimmed.

Then the shape check:
- id: the letter T followed by 4 digits. If id is empty, set "drop": true - it is a junk row. If two rows in this batch share an id, set "drop": true on the later copy only.
- date: YYYY-MM-DD with year 2026. Anything else -> fix it if the true reading is obvious, else flag.
- vendor: must be one of these 31 names, spelled exactly:
  Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry,
  Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner,
  Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters,
  Northside Power, Clearwater Utility, Fiber Net, Metro Gas,
  Maple Court Apartments, Riverside Lofts, Oak Street Property,
  Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater,
  Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics,
  Paper Trail Supply, Desk Depot, Print Hub, Cable Depot.
- amount: a plain number like 58.50 - no $, USD, commas, or words.
- category: exactly one of groceries, dining, transport, utilities, rent, entertainment, health, office.
- note: plain text, no quote marks, no extra spaces; empty is fine.

Never rewrite a cell that already matches its shape. If unsure, set "flag": true - never invent a value.
