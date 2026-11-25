Fix the vendor column of each row. The only valid vendor names are these 31:

Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry,
Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner,
Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters,
Northside Power, Clearwater Utility, Fiber Net, Metro Gas,
Maple Court Apartments, Riverside Lofts, Oak Street Property,
Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater,
Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics,
Paper Trail Supply, Desk Depot, Print Hub, Cable Depot

For each row, pick the name on this list closest to the cell's text (ignoring case, spaces, tabs and small typos) and output it exactly as written above. If the cell already holds a list name, copy it - never replace it with a different name from the list. If the cell holds something that is not a vendor at all ("---", empty, a repeated header), copy it unchanged.

Copy every other column unchanged. Reply with only the JSON array.
