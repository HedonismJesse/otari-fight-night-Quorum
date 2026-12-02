My entry for Mozilla's Otari Fight Night. A 50-row corrupted vendor CSV, cleaned
end-to-end by a small local pipeline — one qwen2.5:7b repairing cells in 53 metered
requests, 84 seconds, 4.68 GB of weights, 100% local. Net repair 100.0% vs the stock
team's 33.7% on the same file and machine (+66.3): 83/83 dirty cells fixed, 0 clean
cells broken, 0 duplicates or junk rows kept.

The video is a real screen recording of the actual pipeline running — no mockups —
including the receipt the fight card keeps: every request metered through the Otari
gateway, every copied byte attributed.

The lesson: the work was never hard. It was just easy to do wrong in ways that look
like model limits. Five-model committee ensembles, prompt chains that fight the data,
batches too big to verify — those aren't model problems. The fix was subtraction.
