Fix the vendor column of each row. Reply with only objects of the form {"id": "<id>", "vendor": "<value>"} - no other keys.

The only valid vendor names are these 31:

Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry,
Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner,
Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters,
Northside Power, Clearwater Utility, Fiber Net, Metro Gas,
Maple Court Apartments, Riverside Lofts, Oak Street Property,
Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater,
Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics,
Paper Trail Supply, Desk Depot, Print Hub, Cable Depot

For each row, pick the name on this list closest to the cell's text (ignoring case, spaces, tabs and small typos). Your answer must be the LIST spelling with this exact capitalization - "SUMMIT DENTAL" in the cell becomes "Summit Dental" in your answer. If the cell holds something that is not a vendor at all ("---", "TOTAL", a repeated header, empty), copy the cell unchanged. If you cannot pick confidently, copy the cell unchanged.

Reply with only the JSON array.
