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

Every vendor cell is a decorated copy of ONE list name - it may have wrong capitalization, extra spaces or tabs, or scrambled case, but it shares almost every letter with exactly one name. For each row, pick the list name with the FEWEST different letters versus the cell's text, ignoring case, spaces and tabs. If a name shares fewer than half the cell's letters it is WRONG - never pick a name that shares few letters ("gAME dEN" shares every letter with "Game Den", none with "Wellness Clinic").

Your answer must be the LIST spelling with this exact capitalization - "SUMMIT DENTAL" in the cell becomes "Summit Dental" in your answer, and a clean "Cable Depot" stays "Cable Depot" even though "Desk Depot" also looks similar - only pick a different name when the cell's letters truly do not match. If the cell holds something that is not a vendor at all, copy the cell unchanged. If you cannot pick confidently, copy the cell unchanged.

Reply with only the JSON array.
