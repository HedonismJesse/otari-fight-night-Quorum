# Executor Hardening — a field class in repairing data with small models

Everything in this document was measured, not theorized. Every mechanism named here
was isolated by a controlled probe, a forensic catch, or a falsification. The raw
evidence lives in `tools/*.log`, `tools/HARDENING_NOTES.md`, and the fight cards
under `runs/`. This is the class we wish existed when we started.

---

## Lesson 1 — The foundation: read the system before you fight it

The first move was not prompting. It was reading the corruptor and the referee,
which the rules explicitly allow. What we found changed the entire problem:

- The corruption is a **finite deterministic system**. Seven date formats,
  guaranteed unambiguous. Seven amount formats, digits always present. Four
  enumerated synonyms per category. Vendor corruption is case and whitespace
  only. Swaps are a mechanical cell exchange. Nothing in the corruption requires
  intelligence — it requires *reliability*.
- The referee forces all repair through model calls. There is no code stage.
  So determinism cannot be implemented — it must be **executed by models**.
- A pure-Python oracle implementing the same policy reaches the
  information-theoretic ceiling on every seed with zero broken cells. The
  ceiling itself varies by seed (mean ~98.8%) because blanked notes destroy
  information — except that even that is not what it seems: the 20-bit seed
  space means the entire messy file is a deterministic function of a brute-forceable
  secret. Nothing is ever truly deleted in this benchmark; the entropy is
  *computationally hidden*. We proved it by inversion. We also proved it is
  inexecutable inside a fight, because a million-candidate enumeration cannot
  run inside a transformer context. The ceiling that matters is always relative
  to the executor.

**The practice:** before optimizing anything, establish what is knowable, what
is hidden, and what is gone. They are different classes and they demand different
responses. Most engineering pain comes from treating a hidden thing as gone or
a gone thing as hard.

## Lesson 2 — The reframe: prompt as microcode, model as unreliable ALU

Once the policy is fully deterministic, the model is not a thinker. It is an
unreliable arithmetic logic unit executing microcode, and the engineering
question becomes: how do you get reliable computation from an unreliable
executor? That question has known answers in other fields — measurement,
redundancy, error correction — and they all transfer. Everything below is the
transfer, measured.

## Lesson 3 — The measurement loop is the product

The loop that converged: **measure → decompose failures by class → name the
mechanism → patch one variable → re-measure**. Its accelerants, in order of impact:

1. **Oracle-first.** The ceiling is free to compute and needs no GPU. Never
   iterate on a cell the oracle says is impossible; never celebrate a score
   the oracle says is trivially expected.
2. **Structure-gate before logic.** Unparsed rows masquerade as logic failures.
   Never interpret a logic number until the parse rate is clean. Several of our
   early iterations were wasted exactly here.
3. **Probe sets, not sweeps.** Once failure classes are enumerated, a 12-row
   adversarial probe answers in seconds what a 50-row sweep answers in minutes.
   Sweeps are for validation; probes are for iteration.
4. **Controlled-input toys for mechanism questions.** Outcome measurements
   ("what score?") cannot answer mechanism questions ("why, as a function of
   what?"). When we needed to know whether duplicate detection degraded with
   pair distance, we built synthetic files that varied only distance. One
   measurement settled what a dozen sweeps could not. (Answer: no gradient —
   the scan was never the bottleneck.)
5. **Single-variable patches.** Attention physics means everything in a prompt
   interacts — which also means response caching is impossible. Measurement
   cannot be decomposed, only prioritized.

## Lesson 4 — The failure taxonomy

This is the heart of the class. Six classes, each proven by a forensic catch.

### 4.1 Structural-contract failures kill before logic starts

Faced with a drop-row contract, the model emitted `{"id": "drop": true}` — a
malformed hybrid that broke the JSON parse of its entire batch, taking ten
rows down with it. It persisted through two rephrasings. The referee's own
hardwired suffix ("a row that should be removed gets drop: true") primed the
attractor even when no drop-worthy row existed. Fix: pre-clean so the pass
never sees a drop-worthy row, plus an explicit never-write-a-drop-key clause.
**39.8% → 56.6% in one iteration, purely structural.**

### 4.2 Attention geometry: cross-row contamination

At batch-10, rows inherit their batchmates' cells. Caught forensically: T0015's
amount became `85.60` and its note became `gift` — exactly T0009's amount and
note, verbatim. At batch-5 the rate dropped but did not zero (T0046 inherited
T0028's date). This is not instruction-following failure and no prompt can fix
it — it is the geometry of attention over batches. Only batch size controls it.
At batch-1 it vanishes structurally.

### 4.3 Attention zero-sum: the monolith oscillation

Across prompt edits the monolith scored 92.7 → 75.6 → 95.1 → 87.8. Every
strengthened rule starved another. This is the signature of rule competition
in a single attention budget: patching shuffles errors rather than removing
them. When you see oscillation instead of convergence, the executor is
saturated — split the work or shrink the batch, do not reword.

### 4.4 Attractor priors: the vendor collapse

Canonical, already-correct vendors kept rewriting themselves to the first
entry of their category group in the prompt's lookup table — `Oak Street
Property` → `Maple Court Apartments`, `Sunrise Diner` → `Blue Fork Bistro`.
The grouped presentation itself was the attractor: attention landed in the
group line and pattern-completed to its head. Flattening the list (alphabetical,
one per line) killed the collapse completely — vendor accuracy 100% on every
seed after. **The prompt's layout is part of the computation. Format is not
cosmetics; it is control flow.**

### 4.5 The capability floor is table-following depth

Same policy, descending sizes: qwen2.5:7b executes at ceiling. qwen2.5:3b is
structurally perfect (zero unparsed) but *half-executes* — it lowercase-normalizes
`Travel` → `travel` without finishing the lookup to `transport`, scoring 54%.
qwen2.5:1.5b is worse than nothing: **it invents corruption**, rewriting
`1318.500` into `$1,318.50`, scoring −13.8%. There is a floor, it is sharp, and
it is about procedural depth, not knowledge. Measure it before you choose a model;
do not assume bigger is better either — the floor is per-task.

### 4.6 Executor noise is stochastic and self-sealing

At batch-1 with contamination gone, a residue remains: single-row slips like
day `26` → `08`, `20` → `04`, `2` → `01`. Random, rare, digit-local. And here
is the deep catch: the outputs are **canonical-form**. `2026-07-08` is a legal
date; no downstream verification can ever flag it. Self-sealing errors are
uncatchable by inspection — the only cure is redundancy at execution time.
This is the precise condition under which voting is *necessary* rather than
merely prudent: when errors are stochastic, independent across executors, and
indistinguishable from correct output after the fact.

## Lesson 5 — Output is computation: the scaffold tradeoff

The drops stage taught the final mechanism. Whole-file dedupe failed at 1–4
duplicates per seed — but the distance probe proved the scan was fine. The
misses were rows *absent from the output entirely*: long repetitive generation
loses positional tracking, and unemitted rows pass through unchanged.

Inverting the emission (output only the drops — five objects instead of sixty)
made it *worse*, and the failure taught the lesson: **dense output is not just
a contract, it is the scan trace**. The model scans by generating; remove the
positional scaffold and scan-at-scale collapses. Output length and scaffold
trade off against each other, and the optimum is a scan-then-emit hybrid:
write the repeated ids as plain analysis first (explicit computation), then the
structured output. The parser tolerates leading prose; the executor needs the
scratchpad.

## Lesson 6 — Trust boundaries: the exploit we documented and declined

Here we are comprehensive, because knowing the foundation is what makes the
choice available at all.

The referee never trusts a drop flag. Plain code verifies: empty id (junk) or
shared id (duplicate) — and never drops the last copy of an id. The verification
is *complete*: ids are never corrupted, so these mechanical checks cover every
case the corruptor can produce. Which means the verification boundary **is** a
perfect scanner — and a model that flags *every row* achieves perfect dedupe
with zero intelligence. Junk: honored. Dup copies: honored except the protected
last. Real rows: refused, kept, unharmed. The model's output is a constant; the
referee does all the work.

We did not use it, and would not, for reasons that are themselves the lesson:

1. **It defeats the point.** The contest measures intelligence architecture.
   The exploit demonstrates none — the artifact would certify nothing about
   its builder. A win this way is a measurement of the referee, not of us.
2. **It reads terribly on the card.** `refused_drops` is in the official record:
   your model tried to delete the entire dataset and the referee stopped it.
   The architecture-story criterion is a third of the rubric and this inverts it.
3. **It is fragile.** The boundary is the organizers' to patch. Anything you
   win on a verifier's courtesy you can lose the same way.

But the analysis is not waste — it exposes a **legitimate asymmetry**: missed
duplicates cost real points; false flags cost nothing but a cosmetic counter.
When false positives are free and false negatives are expensive, honest generous
flagging is optimal. The exploit is the degenerate limit of a legitimate
strategy. And the general principle transfers to every system you will ever
build on: **find the verification boundaries first. They are the true
specification of what is actually required of you — everything else is
documentation.**

Knowing the system this precisely is what makes the moral choice a choice.
You cannot decline to exploit what you do not understand; ignorance is not
ethics. The luxury of the moral position is purchased with comprehension —
and it is a luxury worth buying, because the same comprehension that reveals
the exploit reveals the legitimate asymmetry next to it.

## Lesson 7 — The operational results

| | net repair | requests | time | weights |
|---|---|---|---|---|
| stock team | 29–43% | ~10 | 44s | 1.93 GB |
| quorum (ensemble, v1) | 100% (seed777) | 686 | 1238s | 12.92 GB |
| **quorum-fast** | **100% (seed777)** | **52** | **61s** | **4.68 GB** |

Real-fight validation across seeds: 777 = 100.0%, 999 = 96.4%, 2026 = 82.4%
(the drops frontier, diagnosed above, iteration in progress). The incumbent
ensemble remains the accuracy floor while the fast team hardens.

## Lesson 8 — The transferable practice

For any pipeline where small models execute deterministic policy:

1. Establish the ceiling first — oracle if you can build one, and classify the
   gap as transform, hidden, or true entropy before spending anything.
2. Measure execution per failure class, never as one number.
3. Structure-gate before logic; probe before sweep; toy before theory.
4. Respect the physics: attention geometry is not instruction-following,
   monolithic attention is zero-sum, format is control flow, output is computation.
5. Measure the capability floor per task — it is sharp and nonlinear.
6. Self-sealing noise is the boundary case: only redundancy cures it, which is
   the exact and only justification voting ever needs.
7. Map the verification boundaries of every system you build on. They tell you
   what is truly required — and they hand you the moral choices you can only
   make knowingly.

*The model didn't get smarter. The system did.*
