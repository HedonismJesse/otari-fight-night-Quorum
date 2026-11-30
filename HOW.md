# How enumerated-decision cleans a messy file

The short version: this team does not ask a model to rewrite rows. It asks
models to *vote* on what each cell should be, from a list of the only
answers that can be legal. Five small local models, nine stages, every
cell decided by a real ballot. The fight card for seed 777 / 50 rows:
**100.0% net repair, 85 of 85 problems fixed, 0 clean cells broken.**

Everything below is in the repo and rerunnable. `team-enumerated.yml` is
the wiring diagram and carries the reasoning in comments; `prompts/` has
the exact text every model sees; `tools/` has the reproduction harnesses
each fix was tested against before it earned a seat.

## The nine stages, in order

| stage | type | who | what it can touch |
|---|---|---|---|
| drops | map | qwen2.5:7b | id-only emission + a `drop` flag — physically cannot rewrite a data cell |
| swaps | map | qwen2.5:7b | `{id, amount, category}` only — puts swapped cells back before any ballot sees the row |
| vendors | vote | 1.5b · 7b · 3b | the `vendor` column |
| amounts | vote | 7b · 7b · 3b | the `amount` column |
| categories | vote | 3b · 1.5b · 0.5b | the `category` column |
| notes | vote | 3b · 1.5b · 0.5b | the `note` column |
| dates | vote | llama3.1:8b · 7b · 3b | the `date` column |
| clean | map | qwen2.5:7b | repair net — whole rows, no drop power |
| drops-recheck | map | qwen2.5:7b | second independent pass at duplicates |

## The five mechanisms, and the evidence for each

**1. Selection, not generation.** Every ballot prompt enumerates the legal
answers — the 8 categories, the canonical vendor table, the date grammar —
so the model picks instead of composing. That is what lets 1.5b and even
0.5b seats carry closed-list columns: the hard part (knowing the legal
set) is in the prompt, not the weights.

**2. Drops are a different sport.** A kept duplicate scores zero repairs
while its dirty cells still count as problems — the single biggest point
lever in the whole fight. Two independent whole-file passes emit only
`{id, drop}` objects; the referee's own code verifies each drop, so the
stage can never damage a cell. Detection varies draw to draw, hence the
second pass at the end.

**3. Mixed seats break correlated priors.** A doubled same-model ballot
turned out to be a correlated voter — two copies of qwen3b slip the same
way on the same cell. Seats are mixed by size, and on the dates ballot by
*family*: llama3.1:8b anchors because it is the only local seat measured
7/7 across the whole date-shape surface (ambiguous `01/07`-style slashes,
day-first `23/9`, digits, dots, month names). Measured, not assumed —
`tools/ballot_repro.py` replays a single ballot cell directly against
Ollama in seconds.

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

## The five draws

| run | net repair | what it showed |
|---|---|---|
| v7 ×3 | 98.8% | same score three times — stable, but the same `01/07` date cell missed every time |
| v8 | 98.8% | llama anchor added → date column 100% for the first time; the residual moved to a swap row |
| v9 | **100.0%** | swaps expert added → every column 100%, 0 broken, 0 kept duplicates |

The pattern mattered: fixing one failure class did not raise the score —
it moved the residual. Two measured tails (the shared date prior, the
swap evidence-erasure) each got a dedicated expert, and the tail ran out
of places to hide.

## Honest caveats

- Some cells are unfixable for everyone, by construction. The corruptor
  sometimes blanks a note, and ~30% of golden notes are legitimately
  empty — a blanked note is byte-identical to a clean empty one, so no
  pipeline can ever tell them apart. Those cells cap the absolute score
  on every seed (for the stock team too); the delta against stock on the
  same file is the honest measure. Guessing the closed note vocabulary
  would fix ~1 cell per file while breaking ~12 clean ones — we measured
  it and rejected it.
- The card is one draw on seed 777. The corruptor is probabilistic; a
  different seed could surface a cell class we have not seen. That is
  what the seed sweep is for — see `runs/` for additional-seed cards.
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
