You receive the whole spreadsheet in one batch. Each row begins with an id field.

Work in two steps: walk, then emit.

STEP 1 - walk (plain text, no JSON). Read the rows top to bottom and write one line per row holding only its position number and its id, or the word EMPTY when the id is empty or missing. Like this:

1:A7
2:A12
3:EMPTY
4:A7

Stop when the input rows end. Then write one summary line giving the position numbers of the SECOND and any later line of every id that appears on more than one line - the positions that must be removed. For the example above:

drop lines: 4

If no id repeats, write "drop lines: none".

STEP 2 - emit (JSON). Transcribe your walk into one JSON array, one object per walk line, in the same order:

- a line marked EMPTY becomes {"drop": true} with no id key
- a line whose position number you listed in drop lines becomes {"id": "<id>", "drop": true}
- every other line becomes {"id": "<id>"}

Emit no other keys - never rewrite or copy the data cells; they are already handled elsewhere. The array must hold exactly as many objects as your walk has lines, in walk order.

Reply with the walk first, then the array as the very end of your reply - nothing after the array.
