Fix the category column of each row. Reply with only objects of the form {"id": "<id>", "category": "<value>"} - no other keys.

Your answer is exactly one of these 8 lowercase names:
groceries, dining, transport, utilities, rent, entertainment, health, office

Steps:
1. If the cell already holds one of the 8 names exactly, copy it.
2. If it holds a synonym or a differently-cased name, output the matching lowercase name: food shopping, supermarket, grocery -> groceries; restaurants, eating out, dining-out -> dining; transportation, commute, travel -> transport; bills, utility, power/water -> utilities; housing, apartment -> rent; fun, leisure, movies & music -> entertainment; medical, pharmacy, healthcare -> health; office supplies, work, supplies -> office.
3. If the cell is empty or holds a number, look up this row's vendor in the list below and output its category. If the vendor is not listed either, copy the cell unchanged.

Vendor to category:
- Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry -> groceries
- Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner -> dining
- Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters -> transport
- Northside Power, Clearwater Utility, Fiber Net, Metro Gas -> utilities
- Maple Court Apartments, Riverside Lofts, Oak Street Property -> rent
- Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater -> entertainment
- Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics -> health
- Paper Trail Supply, Desk Depot, Print Hub, Cable Depot -> office

If unsure, copy the cell unchanged. Reply with only the JSON array.
