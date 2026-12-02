# Narration script — fight night video (target ~2:50, hard cap 3:00)

~140 words per minute is a relaxed, clear pace. Word counts per block below.
Brackets are stage directions — don't read them aloud.

## Pre-flight (before take one)

- `.env`: `SEED=999` (the card's seed — live fight matches the card, at 100%)
- terminal env: `PYTHONUTF8=1` set, or the referee crashes at the end of the stock run
- windows ready: terminal (big font), editor with tabs open on `fight-card.md`,
  `team.yml`, `prompts/policy-repair.md`
- gateway up FIRST: this machine runs otari from source, no docker —
  `bash C:/Users/jesse/Documents/PythonDev/otari/start-otari.sh` (or double-click
  start-otari.bat in that folder) and wait ~25s for the boot; verify
  http://localhost:8000 answers, leave that window open
- then start the fight: `PYTHONUTF8=1 uv run fight.py` in the fight repo —
  start recording while the stock phase runs; speed the footage in post

---

## BLOCK 1 — the hook [0:00–0:25] — terminal, fight just started (~65 words)

Everyone's first instinct in this fight is a bigger hammer. Mine was too —
I started with a five-model ensemble: a committee vote on every cell,
thirteen gigabytes of weights. It scored a hundred percent — at six hundred
eighty-six requests and twenty-one minutes a fight. So I measured what all
that voting was actually buying. The answer was: almost nothing. What
you're watching is what replaced it.

## BLOCK 2 — the fight [0:25–1:05] — sped-up footage (~80 words)

This is the full fight — about four minutes in real time, so I've sped this
part up. The stock team runs first: one three-billion model, one generic
prompt. Then mine — four stages, one seven-billion model, no committees.
The first three stages do exactly one job: find duplicate and junk rows,
flag them out. They never touch a cell. The fourth stage repairs what
remains, one row per request. Fifty-three requests for the whole fight.

## BLOCK 3 — the receipt [1:05–1:45] — fight-card.md in editor (~90 words)

When it finishes, the referee writes this card. Net repair: a hundred
percent — every problem fixed, zero clean cells broken, zero duplicates
kept. The delta moves around — stock is stochastic — so it's plus
fifty-some today; sixty-six on my submitted card. Never close, though. And
the cost rows are the point: fifty-some requests, about a minute and a
half, four point seven gigabytes of model weights. Down here in integrity:
a hundred percent of requests served locally, the official stock hash,
clean answer-key check. Judges rerun this themselves — the card is just
the receipt.

## BLOCK 4 — the why [1:45–2:35] — team.yml, then policy-repair.md (~110 words)

So what actually changed? Three decisions. First, ordering — drops before
repair, because the scoring is asymmetric: one surviving duplicate zeroes
out the repair on its rows, but a false-positive drop costs nothing — the
referee just refuses it. Second, batch size — repair runs one row per
request. At batch ten, the model copies cells across rows; I reproduced
that byte for byte. At batch one there's nothing to copy. Third — the
prompts never ask the model to figure anything out. They enumerate the
corruption vocabulary — thirty-one vendors, seven date shapes, the category
synonyms — so generation becomes recognition. The model isn't improvising.
It's executing a policy.

## BLOCK 5 — the punchline [2:35–2:50] — back to the card (~40 words)

Same hundred percent as the ensemble. Fifty-three requests instead of six
hundred and eighty-six. A minute and a half instead of twenty-one minutes.
The work was never hard — it was just easy to do wrong in ways that look
like model limits.

---

Total: ~385 words ≈ 2:40 at relaxed pace, leaving ~20s of slack for ramp-in/out.

---

## Recording the voice (voice-first workflow — video conforms to you)

1. Read the script through once silently first — familiarity kills 80% of flubs.
2. Record in one continuous take — Windows Sound Recorder (built in) is fine,
   phone is fine, whatever is comfortable. Quiet room, fixed mic distance.
3. Natural pace, slightly slower than conversation. Do NOT watch any video while
   reading — the screen footage gets conformed to YOUR timing afterward.
4. Pause a beat or two of silence between blocks — those are the edit points.
5. Flub a line? Pause, re-read just that sentence, keep rolling. Never stop
   the recording — bad takes get cut in edit, that's what the pause is for.
6. If a phrase feels wrong in your mouth, say what you would actually say —
   natural wording beats my written wording, as long as the numbers stay accurate.
7. Total target: your read should land around 2:30–2:50. Under 3:00 is the hard
   cap, but the speedup ratio absorbs slack — don't rush to hit a number.

Hand the file over (any path) — takes get picked, flubs cut, block timings
measured, and the screen capture + assembly conform to them.
