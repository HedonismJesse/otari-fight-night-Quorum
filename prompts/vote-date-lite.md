Fix the date column of each row. Dates come in these shapes - convert each to YYYY-MM-DD (year 2026). Read the numbers in the cell itself; do not reuse an example's answer.

- 01/08/2026 -> 2026-01-08    slash, first number 12 or less = MONTH first, ALWAYS
- 23/9/2026 -> 2026-09-23     slash, first number 13+ = day first (only this case)
- 2/21/26 -> 2026-02-21       slash with 2-digit year, same rule
- 2026.07.05 -> 2026-07-05    dots
- 8 Jun 2026 -> 2026-06-08    day + month name
- November 5, 2026 -> 2026-11-05   month name + day
- 20261002 -> 2026-10-02      8 digits = YYYYMMDD
- 2026-03-14 -> 2026-03-14    already correct, copy it
- "---" or empty -> copy it unchanged

Copy every other column unchanged. Reply with only the JSON array.
