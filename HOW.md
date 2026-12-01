# How enumerated-decision cleans a messy file

The short version: this team does not ask a model to rewrite rows. It asks
models to *vote* on what each cell should be, from a list of the only
answers that can be legal. Five small local models, ten stages, every
cell decided by a real ballot. The fight card for seed 777 / 50 rows:
**100.0% net repair, 85 of 85 problems fixed, 0 clean cells broken.**

Everything below is in the repo and rerunnable. `team-enumerated.yml` is
the wiring diagram and carries the reasoning in comments; `prompts/` has
the exact text every model sees; `tools/` has the reproduction harnesses
each fix was tested against before it earned a seat.

## The ten stages, in order

| stage | type | who | what it can touch |
|---|---|---|---|
| drops | map | qwen2.5:7b | id-only emission + a `drop` flag — physically cannot rewrite a data cell |
| swaps | map | qwen2.5:7b | `{id, amount, category}` only — puts swapped cells back before any ballot sees the row |
| vendors | vote | llama3.1:8b · 7b · 3b | the `vendor` column |
| amounts | vote | 7b · 7b · 3b | the `amount` column |
| categories | vote | 3b · 1.5b · 0.5b | the `category` column |
| notes | vote | 3b · 1.5b · 0.5b | the `note` column |
| dates | vote | llama3.1:8b · 7b · 3b | the `date` column |
| clean | map | qwen2.5:7b | repair net — whole rows, no drop power |
| drops-recheck | map | qwen2.5:7b | second independent pass at duplicates |
| drops-recheck2 | map | llama3.1:8b | third pass — different model family, different failure modes |

## The five mechanisms, and the evidence for each

**1. Selection, not generation.** Every ballot prompt enumerates the legal
answers — the 8 categories, the canonical vendor table, the date grammar —
so the model picks instead of composing. That is what lets 1.5b and even
0.5b seats carry closed-list columns: the hard part (knowing the legal
set) is in the prompt, not the weights.

**2. Drops are a different sport.** A kept duplicate scores zero repairs
while its dirty cells still count as problems — the single biggest point
lever in the whole fight. Duplicates are verbatim copies sharing one id,
scattered anywhere in the file, so every pass is one whole-file batch
(batch 100 — splitting the file blinds the scan to straddling pairs, which
is exactly how the first sweep's seed-42 draw lost four pairs). Passes emit
`{id, drop}` objects; the referee's own code verifies each drop before
honouring it, so over-flagging costs nothing and the stage can never damage
a cell.

The third pass is a different *family* on purpose, and the reason is a
measurement. On the simple prompt, qwen2.5:7b detects well but sometimes
stops emitting mid-file; llama3.1:8b on the same prompt caught nothing at
all. On a two-part front-load prompt the result inverted: qwen collapsed
the contract into garbage, llama caught 7 of 8 duplicated ids — including
all four pairs that had survived the live run. Same weights, opposite
failure modes. So each family runs the prompt shape it can actually hold,
and the union of three passes is pure gain: anything anyone flags, the
referee verifies.

**3. Mixed seats break correlated priors.** A doubled same-model ballot
turned out to be a correlated voter — two copies of qwen3b slip the same
way on the same cell. Seats are mixed by size, and on the dates ballot by
*family*: llama3.1:8b anchors because it is the only local seat measured
7/7 across the whole date-shape surface (ambiguous `01/07`-style slashes,
day-first `23/9`, digits, dots, month names). Measured, not assumed —
`tools/ballot_repro.py` replays a single ballot cell directly against
Ollama in seconds.

The vendor ballot learned the same lesson the hard way. Across a 31-vendor
decorated surface, llama3.1:8b scored 31/31 exact — and every qwen seat,
at every size, sometimes maps `SUNRISE DINER` to `SUMMIT DENTAL`. Same
family, same slip, so a qwen-only ballot doesn't just risk a wrong vote,
it risks a wrong *majority*: two seats agreeing with each other's shared
prior and outvoting the truth. llama now anchors vendors as well as dates,
and the seat that confused most (qwen2.5:1.5b) is out of that ballot.

**4. The swaps stage exists because of evidence-erasure.** The corruptor
exchanges `amount` and `category` cells on ~3% of rows. Whichever ballot
ran first erased the other's evidence: `amounts` repaired
`office supplies → 37.36`, leaving `categories` nothing to map — that is
exactly how the v8 draw missed a cell. A real category never contains a
digit, so the detection rule is one-sided and nearly free of false
positives. The stage emits only three keys per row, so it cannot touch
anything else. Validated 6/6 on the swap surface with
`tools/swap_repro.py` before it ever ran a fight — including the
regression rows that must *not* swap.

**5. The reference sample was a leak.** Early runs had the pipeline's
clean-row sample reaching rewrite prompts; models joined a row's vendor
to the sample's matching vendor row and copied its amount wholesale —
reproduced byte-for-byte. Every stage that sees rows now has the sample
removed or is a stage type the pipeline never injects it into.

## The draws

| run | net repair | what it showed |
|---|---|---|
| v7 ×3, seed 777 | 98.8% | same score three times — stable, but the same `01/07` date cell missed every time |
| v8, seed 777 | 98.8% | llama anchor added → date column 100% for the first time; the residual moved to a swap row |
| v9, seed 777 | 100.0%* | swaps expert added → every column 100% — but the card was *answer-key flagged*: the swap prompt's worked example collided with a real golden row. Real score, invalid submission. |
| v9 sweep, seeds 42/12345/2026 | 92.2 / 97.5 / 86.3% | the tails the single seed was hiding — see below |
| v10 sweep, seeds 42/12345/2026 | 98.0 / 97.5 / 90.2% | dup survivals dead on every seed (v9 had 2–4 kept per seed); all columns 100% on two of three; residual was two broke-clean cells on seed 42 |
| v11, seed 777 | **100.0%** | never-empty note rule + de-contaminated amount prompt; clean answer-key, 0 broken, third consecutive 100% on this seed — while stock drew 42.4 / 34.1 / 29.4 on the *same file* across those three fights |

The pattern mattered: fixing one failure class did not raise the score —
it moved the residual. Each measured tail got a dedicated expert, and the
tail ran out of places to hide.

## What the seed sweep actually showed

Running v9 across four seeds is where the design stopped being a demo and
became a measurement. Three tails, one mechanism each:

1. **Dropped-duplicate survivals dominate everything.** Seed 2026's card
   looks weak across four columns (vendor 81.8%, note 50%) — but every one
   of those misses was a *forfeit*, not a misread: a kept duplicated id
   forfeits all repairs for that id, whatever the ballots did. Excluding
   forfeit rows, there were no independent vendor/category/date misses at
   all. The lever is never letting a dup survive — hence three passes, one
   whole-file batch, two model families.
2. **Whole-file emission is a fragile contract.** The drops passes
   occasionally stop emitting mid-file (one seed-42 call produced 96
   tokens over 53 rows and quit). Detection is fine when emission
   completes — the failure is emission, not recognition, and it varies by
   model family in opposite directions. Hence the cross-family third pass.
3. **Correlated priors form wrong majorities.** Two qwen seats can agree
   on the same wrong answer (`SUNRISE DINER` → `SUMMIT DENTAL` at every
   qwen size). An ensemble of one family is not three opinions — it is one
   opinion three times. Cross-family anchoring is the fix.

One tail remains openly unresolved: a single seed-12345 amount cell was
rewritten `10.51 → 15.87` with no donor value anywhere in the file — a
pure hallucination. It is rare (~1 cell in four seeds) and no prompt or
seat change measured so far eliminates the class without cost elsewhere.
It is documented here rather than hidden: the sweep table in `runs/` is
the honest evidence.

## Honest caveats

- Some cells are unfixable for everyone, by construction. The corruptor
  sometimes blanks a note, and ~30% of golden notes are legitimately
  empty — a blanked note is byte-identical to a clean empty one, so no
  pipeline can ever tell them apart. Those cells cap the absolute score
  on every seed (for the stock team too); the delta against stock on the
  same file is the honest measure. Guessing the closed note vocabulary
  would fix ~1 cell per file while breaking ~12 clean ones — we measured
  it and rejected it.
- The corruptor is probabilistic; every card is one draw on one seed.
  That is what the four-seed sweep is for — the spread across seeds is
  the honest expectation, and `runs/` keeps the cards for all of them.
  The organizers' unseen seed can still surface a cell class we have not
  seen; what the sweep buys is that the known classes are structurally
  dead, not just dodged.
- Efficiency is not the win condition here: 12.92 GB of weights, ~700
  requests, ~18 model-minutes. The design trades compute for
  determinism; a single 3b can be ~6x cheaper per GB and would miss
  whole classes (the stock team's own card shows where that ceiling is).

## Poke it yourself

- `demo/` — upload a messy CSV, watch the real pipeline clean it live
  (`python demo/server.py`, see `demo/README.md`; `--replay` runs a
  recorded fight with no models needed).
- `tools/ballot_repro.py`, `tools/swap_repro.py`, `analyze_run.py` — the
  reproduction harnesses behind every seat decision.
