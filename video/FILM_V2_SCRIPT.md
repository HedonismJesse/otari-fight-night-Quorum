# Film v2 — quorum-fast script & shotlist

The current 92s cut tells the *ensemble* story (five models, 686 calls, votes).
That story is dead. The new film tells the story that actually happened —
and it's a better film: a measurement story with a twist ending.

**Runtime target: ~2 minutes (cap is 3). Tone: engineering confession, not promo.**

## The arc

1. **The problem everyone solved the same way** (10s)
   Messy expense CSVs, net-repair scoring, every entrant reaches for bigger
   models and wider ensembles. We did too — and it worked: five models,
   686 calls, 100%. Twenty-two minutes a fight.

2. **The turn: read the corruptor** (15s)
   The corruption is a *finite deterministic system*. Seven date shapes.
   Four synonyms per category. Vendor noise is case and whitespace only.
   Nothing here needs intelligence — it needs reliability. So we wrote the
   whole repair as one deterministic policy and asked: can one small model
   just *execute* it?

3. **The measurement loop** (45s — the heart of the film)
   First answer: no. 39.8%. But the failures were *classifiable*, and each
   class had a mechanism:
   - batches died to a single malformed object — the model kept inventing
     a `drop` key that doesn't exist. Structural, not logical.
   - canonical vendors rewrote themselves to the *first entry of their
     category group*. The grouped list in the prompt was the attractor.
   - and the deep one: rows *inherit batchmates' cells*. One row's amount
     and note were copied verbatim into a neighbour. Cross-row contamination
     is attention geometry — no prompt can fix it. Batch size can.
   Each mechanism measured, patched, re-measured. 39.8 → 56.6 → 92.7 →
   the oscillation that proved monolithic attention is zero-sum →
   batch-1: **100.0%, zero broken, every column perfect.**

4. **The capability floor** (10s)
   Smaller models, same policy: 3b half-executes — normalizes case but can't
   finish the lookup. 1.5b *invents corruption*. The floor is real, and now
   it's measured.

5. **The card** (15s — money shot)
   Real referee, real seed: net repair **100.0%**, zero clean cells broken.
   52 requests. 61 seconds. 4.68 GB — one small model.
   The ensemble card next to it: same 100%, 686 requests, 1238 seconds, 12.9 GB.
   Same answer. A twentieth of the cost.

6. **The practice** (10s — close)
   The transferable bit: establish the information-theoretic ceiling,
   measure the execution gap per class, close it structurally.
   The model didn't get smarter. The system around it did.

## Voiceover script (plain English, ~110s at conversation pace)

> "The contest: a corrupted spreadsheet, local models only, whoever repairs
> it best. Everyone reaches for an ensemble — we did too, and it worked.
> Then we read the corruptor, and it's a finite deterministic system.
> Seven date shapes. Four synonyms per category. Nothing here needs
> intelligence — it needs reliability.
>
> So we wrote the entire repair as one deterministic policy and measured
> whether one small model could execute it. First answer: forty percent.
> But the failures had mechanisms. Batches died to a phantom drop key —
> structural, not logical. Correct vendors rewrote themselves to the first
> entry of their category group — the prompt's own layout was the trap.
> And the deep one: rows inherit their batchmates' cells. We caught it
> forensically — one row's amount *and* note, copied verbatim into its
> neighbour. That's attention geometry. No prompt fixes geometry. Batch
> size does.
>
> Measure, patch, re-measure. At batch one: one hundred percent, zero
> broken, every column. Smaller models? 3b half-executes. 1.5b invents
> corruption. The floor is real — and now it's measured.
>
> The referee's card: one hundred percent, fifty-two requests, sixty-one
> seconds, four point seven gigabytes. The ensemble we started with scored
> the same hundred — in twelve hundred seconds, on thirteen. Same answer,
> a twentieth of the cost. The model didn't get smarter. The system did."

## Scene mapping (reuse vs rebuild)

| scene | existing | action |
|---|---|---|
| counter (0-32s) | numbers count up | REBUILD: the measurement-loop counters (39.8→100) |
| pipeline | 10-stage ensemble graph | REBUILD: drops → repair(batch-1), 3 stages |
| miss | failure taxonomy | EDIT: the three mechanisms with forensic evidence |
| card | fight card 100% | EDIT: both cards side by side, 61s vs 1238s |
| demo | live/replay UI | KEEP — and the live demo is now 52 calls in ~1min, much easier to record |

## Live demo note for recording

Option A from the old shotlist improves massively: the real pipeline now
decides 10 rows in about a minute instead of four. BUT the demo server
still runs the *incumbent quorum* pipeline — it needs a config switch to
team-fast before recording (demo/server.py reads TEAM or hardcodes — check).
The replay file is the 686-call ensemble run: either re-record a replay
from the fast run's fight-log.jsonl or keep replay labeled as the ensemble.


## RESTRUCTURE (2026-12-01): the film IS the class — fancy-school format

Operator direction: the system is an app and testable; the video is set up like a
fancy school — a good test for us. Teaching is the test of understanding.

Structure the film as a lecture in a polished-explainer aesthetic, not a promo:
- COLD OPEN (5s): title card in lesson type — "Executor Hardening: a field class
  in three minutes" — with the one-line thesis: the model didn't get smarter,
  the system did.
- LESSON ONE, the problem everyone solved the same way (existing counter scene —
  the corruption classes are the syllabus examples)
- LESSON TWO, the measurement loop (the oscillation + probes — the meta-lesson:
  how you learn matters more than what you try)
- LESSON THREE, the mechanisms (existing miss scene — contamination forensics,
  vendor collapse — presented as worked examples, each with its evidence)
- LESSON FOUR, the trust boundary (NEW — the exploit explained in 15 seconds and
  why we declined it: the luxury of moral choice is purchased with comprehension)
- THE EXAM (existing card scene — real referee card, and the numbers ARE the grade)
- the close: the transfer — this is how you harden ANY small-model executor

The exam framing is honest because the system is an app: every claim in the film
resolves to a measurement a judge can rerun. That is the whole point of the
certificate-check discipline — the lecture is testable.

Lesson 4 needs one new visual: the verification boundary diagram — model proposes,
code disposes; the refused-drop counter as the receipt. Simplest form: two boxes
and a gate, no registry block needed. Card scene already carries the receipts.
