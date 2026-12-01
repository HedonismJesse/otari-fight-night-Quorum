# Submission

Fill this in, commit it to your public repo, and link the repo on DoraHacks. Your email address
goes in the DoraHacks form, not here: this file is public.

## 1. Fight card

Paste your `fight-card.md` here. Its "Requests served locally" row must show 100% for your team, the official
stock sha256 `13571dac3037`, and a clean answer-key check in the Integrity section. Run it on a second seed too if you can; judges like a delta that holds.

<!-- OPERATIONAL (from Mozilla Discord, Marcus 2026-11-30):
1. FINAL SUBMISSION requires: git add -f fight-card.json fight-card.md from the FINAL run,
   kept at REPO ROOT with those exact names (gitignored normally — the -f is required).
   Then paste the .md into this file (done below for the current card).
2. Template repos are fine — no fork history needed, no penalty.
3. Top entries rerun on a 16 GB machine — total model weights must fit with headroom.
-->
<!-- AGENT NOTE: quorum-fast 3-pass chain, seed999/50r, TEAM=team.yml - 100.0% net, 0 broken, dup kept 0, junk kept 0, 53 requests, 84s, 4.68 GB. check-card PASS (referee f8ffb651e804 @ c90c3df on main, stock 13571dac3037 official, no answer-key flags). Card files force-added at repo root. -->
**quorum-fast** beat the stock team by **+66.3 points**: net repair 100.0% vs 33.7% on 50 rows (60 messy, 83 problems), preset `medium`. Generated 2026-12-01T07:48:30+00:00.

Net repair = (dirty cells fixed - clean cells broken) / dirty cells. An untouched file scores 0. Removing duplicates and junk earns nothing (the referee can do that); keeping them costs.

## Machine

- OS: Windows 10 (AMD64)
- CPU: AMD64 Family 23 Model 113 Stepping 0, AuthenticAMD
- RAM: 56 GB
- GPU: NVIDIA GeForce RTX 4070 Ti SUPER (16376 MiB)
- Ollama 0.30.8, Otari unknown at http://localhost:8000

## Stock vs your team

| | stock | yours |
|---|---|---|
| Team file | `teams\stock.yml` | `team.yml` |
| Models | `qwen2.5:3b` | `qwen2.5:7b` |
| Net repair | 33.7% | **100.0%** (+66.3) |
| Problems fixed | 39 / 83 | 83 / 83 |
| Clean cells broken | 11 | 0 |
| Cells exactly right (reference) | 71.6% | 100.0% |
| Duplicates kept | 5 | 0 |
| Real rows dropped | 0 | 0 |
| Junk rows kept | 0 | 0 |
| Rows a model lost or garbled (kept as-is) | 12 | 100 |
| Failed requests (timeouts, gateway errors) | 0 | 0 |
| Real rows a model tried to delete (refused) | 11 | 12 |
| Request seconds (including failures) | 48.6 | 84.1 |
| Requests | 12 | 53 |
| Model weights loaded | 1.93 GB | 4.68 GB |
| Net repair per GB | 17.5 | 21.4 |
| Requests served locally | 100% | 100% |

Repair rate per column, stock: date 66.7%, vendor 26.3%, amount 68.8%, category 38.1%, note 16.7%

Repair rate per column, yours: date 100.0%, vendor 100.0%, amount 100.0%, category 100.0%, note 100.0%

## Otari usage (from the gateway's own log, per team key)

| | stock | yours |
|---|---|---|
| Requests | 12 | 53 |
| Errors | 0 | 0 |
| Prompt tokens | 17966 | 107893 |
| Completion tokens | 6600 | 4288 |
| Avg gateway latency (ms) | 4029 | 1567 |
| Cost | $0.00 | $0.00 |

## Your team, stage by stage

| Stage | Model | Requests | Rows | Seconds | Rows lost or garbled | Failed requests |
|---|---|---|---|---|---|---|
| drops | qwen2.5:7b | 1 | 60 | 5.5 | 50 | 0 |
| drops-recheck | qwen2.5:7b | 1 | 55 | 12.7 | 1 | 0 |
| drops-recheck2 | qwen2.5:7b | 1 | 51 | 8.4 | 49 | 0 |
| repair | qwen2.5:7b | 50 | 50 | 57.5 | 0 | 0 |

### Where the work went

| Stage | Prompt tokens | Completion tokens | Token share | Request time share | Providers (requests) |
|---|---|---|---|---|---|
| drops | 3740 | 405 | 3.7% | 6.5% | ollama: 1 |
| drops-recheck | 3367 | 636 | 3.6% | 15.0% | ollama: 1 |
| drops-recheck2 | 3256 | 267 | 3.1% | 10.0% | ollama: 1 |
| repair | 97530 | 2980 | 89.6% | 68.4% | ollama: 50 |

Most request time: **repair** (68.4%). Most tokens: **repair** (89.6%).

These shares measure cost, not quality: to see whether a stage earns its place, remove or swap it and rerun on the same seed. Request time sums model calls, failed ones included; it is not wall-clock time. Providers come from Otari's response headers; a failed request has none and shows as unknown.

## Integrity (what the organizers check against the rerun)

- Referee code sha256 `f8ffb651e804`, git `c90c3df`
- Model digests from Ollama: `qwen2.5:3b` 357c53fb659c, `qwen2.5:7b` 845dbda0ea48
- Otari reached Ollama at `http://host.docker.internal:11434`
- Prompt bytes: stock 1746, yours 9755
- Answer-key check: no dataset ids or golden rows found in prompts

## Reproduce

`TEAM=team.yml SEED=999 PRESET=medium ROWS=50 make fight`. Messy file sha256 `2ad838adba7d`. Team file sha256 `8d6d30efbb77`, stock `13571dac3037`.

## 2. Team

Your `team.yml` and every prompt it uses are in the repo. The team sha256 on your card must match
them. In a few sentences: why did you split the job this way, and which stage made the difference?

<!-- AGENT DRAFT - edit freely:

quorum-fast is one small model (qwen2.5:7b, 4.68 GB) running four stages that
do two jobs: get the row set right, then fix the cells. The split comes from
the scoring math. A duplicate that survives zeroes every repair on its rows
while its dirty cells still count as problems - and removing duplicates earns
nothing, because the referee can do it in plain code on a model's say-so. That
asymmetry means drops is the highest-leverage stage in the fight, and it is
also the safest to spam: a false-positive drop flag is refused by the referee,
so it costs nothing.

So the first three stages all do the same job - drop detection - with two
different prompt families alternated. The first is scan-then-emit: the model
copies the id column as plain text (a cheap positional scaffold), names the
repeated ids, then emits only removal objects. Sparse emission cannot collapse
into full-row copying (the failure mode of dense emit-what-you-keep prompts,
which rewrite cells and loop), and merge-by-id means one object per repeated id
is mechanically sufficient no matter how many copies exist. The second pass
uses a different prompt family because detection noise is stochastic but
prompt-correlated - alternating decorrelates the misses. Across six probe seeds the chain
kept at most one duplicate where single passes kept up to five, and the
submitted fight kept none. The third
pass is the first family again: redundancy is the only cure for noise you
cannot eliminate, and at ~8 seconds per pass the insurance is nearly free.

Only then does repair run, one row per request, because cross-row
contamination is attention geometry: at batch-10 the model copies batchmate
cells across rows (we reproduced it byte-for-byte), and at batch-1 there is
nothing to copy. The prompt enumerates the corruptor's entire vocabulary - the
7 date shapes, the amount digit rules, the 31 canonical vendors, the 4
synonyms per category - which turns generation into recognition, and the model
emits only the cells it changes, so a clean row passes through untouched.

One ceiling is real and worth naming: the corruptor erases some note and
category cells to empty, unconditionally. A blanked category is fixable (the
vendor determines it). A blanked note is information-theoretically gone - the
note vocabulary is closed, but nothing in the row records which of the seven
strings was erased, and 30% of rows are legitimately empty anyway, so even
guessing is negative expected value (a wrong guess on a genuinely empty note
breaks a clean cell; the odds never pay for it). On seed 2026 that caps the
ceiling at 97.1%: we fixed everything fixable and the gap to 100 is exactly
the erased cells. A cleaner that claims more is either lucky or lying.

The stage that made the difference was deleting the ensemble. We built the
thing everyone builds first - five models, a ballot per cell, 686 requests,
twenty-one minutes, 12.9 GB - and it scored 100%. Then measurement showed the
same quality lives in 53 requests, 84 seconds, and 4.68 GB, because the
work was never hard; it was just easy to do wrong in ways that look like
model limits.
-->

## 3. Feedback (the friction log)

Specific beats polite.

**Where did setup or the fight slow you down or break?** Steps to reproduce if you can.

<!-- AGENT DRAFT - real frictions from this build, rewrite in your voice:
- No make on Windows; ran the three fight commands by hand (uv run fight.py
  init-env / wait-otari / fight.py). Minor, documented in the Makefile.
- There is no way to see what a voter answered. fight-log.jsonl has
  per-request timing and row counts but no reply text; every "why did the
  vote go wrong" meant re-asking the model by hand outside the harness.
- No per-stage CSV snapshots. Attributing a cell flip to a specific stage
  meant positional diffs against golden plus manual reproduction of the
  suspected call.
- The verify stage silently appends the reference sample to the prompt
  (pipeline code, not the prompt file). That sample is a contamination
  channel: our rewrite model joined row vendors to sample vendors and
  copied sample amounts. You cannot opt out in the prompt - we had to read
  the pipeline to find it, and the fix was changing the stage type.
- data/team.clean.csv is overwritten by the next fight; after two parallel
  fights it held a different team's output and nearly got graded as ours.
  Grade runs/<id>/data/team.clean.csv, not the repo-root copy.
- The 20-row loop hides batch-dependent bugs. Our drops stage obeyed its
  contract at 22 rows and rewrote every cell at 58 - the failure only
  exists at scale, so we had to iterate at ~700 requests per run.
- Windows cp1252 crashes the referee: a corrupted cell containing a C1
  control character () makes write_csv die with UnicodeEncodeError at
  the end of a full stock run, because open() defaults to the locale
  encoding. Cost us two lost fights before we found it; PYTHONUTF8=1 is
  the workaround, but open() in the referee should probably specify
  encoding='utf-8' - linux judges never see this, Windows entrants always
  might.
-->

**What did you look for in Otari (dashboard, logs, config) and not find?**

<!-- AGENT DRAFT:
- Per-request payloads (prompt + reply) in fight-log.jsonl - a
  --dump-replies flag would have cut debug time a lot.
- A per-cell diff view: which cells each stage touched. We wrote
  analyze_run.py to diff messy -> output -> golden per cell; that is the
  view the dashboard lacks.
- Which specific rows a stage lost or garbled - the card gives counts per
  stage; row ids would localize failures instantly.
- A documented contract for how much answer shape a model can emit: our
  id-only objects merge cleanly, but nothing in the docs says emitted keys
  are the only ones applied.
-->

**Would you put Otari in front of your own local models after this? Why or why not?**

<!-- AGENT DRAFT:
Yes - with one condition. What Otari proved here is that it can sit
transparently between an orchestrator and Ollama, meter every request,
attest 100% local serving, and enforce integrity on the artifact. That is
the observability layer a home box does not have. The use we would actually
run: self-hosted Ollama on an always-on box with Otari in front, reachable
from a phone - local AI you can actually reach and audit. The condition:
the auth story needs to hold beyond localhost first - `make keys` exists,
but an unauthenticated inference endpoint is a free GPU for whoever scans
it.
-->

## 4. Video

Link to your screen recording, up to 3 minutes, with your voice: `make fight` running, your fight
card, and what you changed in `team.yml` and why.
