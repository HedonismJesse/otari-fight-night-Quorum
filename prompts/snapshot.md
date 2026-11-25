Return every row you were given, unchanged, plus five extra keys that copy the row's own cells exactly:
"orig_date" = the row's date cell, "orig_vendor" = the vendor cell, "orig_amount" = the amount cell, "orig_category" = the category cell, "orig_note" = the note cell.

Do not fix, clean, reorder, drop, or reformat anything. Copy every cell byte for byte, including spaces, tabs and odd characters. Keep every row, keep its id, keep every column.

Reply with only the JSON array.
