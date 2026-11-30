# Shot list — what to record

The contest asks for a screen recording. The strongest take is the **demo
service** because it *is* the fight, wrapped — a judge sees the real pipeline
decide a file, not a retelling. Two options; A is better.

## Option A — screen record the demo (recommended, ~2 min of footage)

Prep (one terminal):

```bash
python demo/server.py --replay     # no models needed — plays the real 685-call fight
# or, for a genuinely live take:  uv run python demo/server.py
```

Record (OBS/ShareX/Xbox Game Bar, 1080p):

1. **0–10s** — the empty UI at `localhost:8090`. Say: "This is the service
   the team runs behind — same pipeline the card measures."
2. **10–15s** — drag `demo/data/messy-sample.csv` onto the drop zone
   (replay mode: any file, it plays the recorded fight).
3. **15–70s** — let the feed scroll. Point at the stage column: "every line
   is a real model call — 685 of them on the scored run." Watch the chips
   light stage by stage: drops → swaps → the ballots → clean → recheck.
4. **70–90s** — the result panel. Scroll the per-cell diff slowly:
   "`office supplies` was sitting in the amount column — the swaps stage
   put it back before a ballot ever saw it." End on `download clean.csv`.
5. Optional button — open `fight-card.md` in the repo (or SUBMISSION.md §1):
   "the card this produced: 100.0%, zero clean cells broken."

## Option B — talking head over the film (~45s, webcam or phone)

Paste the rendered MP4 in a corner/behind you; talk over the card scene.

Script (plain English, ~40s at conversation pace):

> "The contest: a messy spreadsheet, one YAML file of local models, whoever
> cleans it best. Our team doesn't let any model *write* the data — every
> cell is decided by a vote from a fixed list of legal answers.
> Ambiguous date? Three different model families vote on it. Swapped
> columns? A dedicated stage puts the cells back before the ballots run —
> because a category should never contain a digit.
> Five small models, nine stages, 685 calls, all local. On the scored run:
> a hundred percent. Every problem fixed, nothing clean broken, zero
> duplicates left behind. The code, the prompts, and the service you can
> poke are all in the repo."

## If you only do one thing

Option A with no voice at all still counts as "a screen recording of the
fight running" — the feed + result diff tells the story by itself.
