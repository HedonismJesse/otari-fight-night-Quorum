# Shot list — what to record

The contest asks for a screen recording. The strongest take is the **demo
service** because it *is* the fight, wrapped — a judge sees the real pipeline
decide a file, not a retelling. Two options; A is better.

## Option A — screen record the demo, LIVE (recommended, ~4 min of footage)

The cast file is `demo/presentation.csv` — 10 rows drawn from the real
scored file that hit every corruption class: the verbatim duplicate pair,
the fake-header junk row, the `office supplies`/`37.36` swapped row, a
digits date, a month-name date, the `01/07` ambiguous date the tail-hunt
was fought over, case-mangled vendors, synonym categories.

Prep (one terminal, needs Ollama + Otari running — check the two pills
top-right go green when the page loads):

```bash
uv run python demo/server.py          # LIVE — the real pipeline, real models
```

Record (OBS/ShareX/Xbox Game Bar, 1080p):

1. **0–10s** — the empty UI at `localhost:8090`, pills green. Say: "This is
   the service the team runs behind — same pipeline the card measures,
   every call metered through the local gateway."
2. **10–15s** — drag `demo/presentation.csv` onto the drop zone.
3. **15s–3min** — let the feed scroll (it auto-scrolls). Ten rows means
   ~130 real model calls over three to four minutes. Narrate the stage
   chips as they light: "drops scans the whole file for duplicates first;
   swaps puts the exchanged cells back before any ballot can see them;
   then every column is voted, three seats each — and the vendors and
   dates ballots are anchored by a different model family on purpose."
4. **result panel** — the money shot. Scroll the per-cell diff slowly:
   `office supplies` back in category, `37.36` back in amount, the dup
   copy struck through, the junk row gone, `01/07/2026` landing as
   `2026-01-07`. End on `download clean.csv`.
5. Optional button — open `SUBMISSION.md` §1: "the card this pipeline
   produced on the scored seed: 100.0%, zero clean cells broken, answer-key
   clean."

If a genuinely live take is too risky for the occasion,
`uv run python demo/server.py --replay` plays the recorded 686-call
perfect run in about 60 seconds with zero dependencies — same UI, pills
honestly labeled "replay".

## Option B — talking head over the film (~45s, webcam or phone)

Paste the rendered MP4 in a corner/behind you; talk over the card scene.

Script (plain English, ~40s at conversation pace):

> "The contest: a messy spreadsheet, one YAML file of local models, whoever
> cleans it best. Our team doesn't let any model *write* the data — every
> cell is decided by a vote from a fixed list of legal answers.
> Ambiguous date? Three different model families vote on it. Swapped
> columns? A dedicated stage puts the cells back before the ballots run —
> because a category should never contain a digit.
> Five small models, ten stages, 686 calls, all local. On the scored run:
> a hundred percent. Every problem fixed, nothing clean broken, zero
> duplicates left behind. The code, the prompts, and the service you can
> poke are all in the repo."

## If you only do one thing

Option A with no voice at all still counts as "a screen recording of the
fight running" — the feed + result diff tells the story by itself.
