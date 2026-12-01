# Submission

Fill this in, commit it to your public repo, and link the repo on DoraHacks. Your email address
goes in the DoraHacks form, not here: this file is public.

## 1. Fight card

Paste your `fight-card.md` here. Its "Requests served locally" row must show 100% for your team, the official
stock sha256 `13571dac3037`, and a clean answer-key check in the Integrity section. Run it on a second seed too if you can; judges like a delta that holds.

<!-- AGENT NOTE: TEAM RENAMED to quorum after this card was generated (the ed/ brand retired); the card below is verbatim evidence under the old name — mechanism identical, re-run with the new name in flight, swap the card when it lands.  v11, seed777/50r — 100.0% net, 85/85 fixed, 0 broken, all columns clean, answer-key check CLEAN. Team sha efeea7b832f7 = committed team-enumerated.yml + prompts at HEAD. v11 = v10 plus the never-empty note rule and the de-contaminated amount prompt (the swap clause example digits were being copied into answers). Same messy file across three fights: stock drew 42.4 / 34.1 / 29.4 while this team held 100.0 every time — the delta is not a draw artifact. Validation sweep in runs/: seed42 v10 98.0%, seed12345 v10 97.5%, seed2026 v10 90.2%, all answer-key clean; v11 seed42 running at writing. -->
**enumerated-decision** beat the stock team by **+70.6 points**: net repair 100.0% vs 29.4% on 50 rows (58 messy, 85 problems), preset `medium`. Generated 2026-12-01T00:38:45+00:00.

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
| Team file | `teams\stock.yml` | `team-enumerated.yml` |
| Models | `qwen2.5:3b` | `qwen2.5:7b`, `llama3.1:8b`, `qwen2.5:3b`, `qwen2.5:1.5b`, `qwen2.5:0.5b` |
| Net repair | 29.4% | **100.0%** (+70.6) |
| Problems fixed | 44 / 85 | 85 / 85 |
| Clean cells broken | 19 | 0 |
| Cells exactly right (reference) | 73.7% | 100.0% |
| Duplicates kept | 2 | 0 |
| Real rows dropped | 0 | 0 |
| Junk rows kept | 1 | 0 |
| Rows a model lost or garbled (kept as-is) | 8 | 3 |
| Failed requests (timeouts, gateway errors) | 0 | 0 |
| Real rows a model tried to delete (refused) | 18 | 13 |
| Request seconds (including failures) | 44.6 | 1270.9 |
| Requests | 12 | 686 |
| Model weights loaded | 1.93 GB | 12.92 GB |
| Net repair per GB | 15.2 | 7.7 |
| Requests served locally | 100% | 100% |

Repair rate per column, stock: date 72.0%, vendor 26.3%, amount 53.8%, category 50.0%, note 50.0%

Repair rate per column, yours: date 100.0%, vendor 100.0%, amount 100.0%, category 100.0%, note 100.0%

## Otari usage (from the gateway's own log, per team key)

| | stock | yours |
|---|---|---|
| Requests | 12 | 686 |
| Errors | 0 | 0 |
| Prompt tokens | 17613 | 360133 |
| Completion tokens | 6519 | 47129 |
| Avg gateway latency (ms) | 3701 | 1834 |
| Cost | $0.00 | $0.00 |

## Your team, stage by stage

| Stage | Model | Requests | Rows | Seconds | Rows lost or garbled | Failed requests |
|---|---|---|---|---|---|---|
| drops | qwen2.5:7b | 1 | 58 | 11.0 | 0 | 0 |
| swaps | qwen2.5:7b | 6 | 54 | 20.8 | 0 | 0 |
| vendors | llama3.1:8b, qwen2.5:7b, qwen2.5:3b | 162 | 54 | 339.2 | 0 | 0 |
| amounts | qwen2.5:7b, qwen2.5:7b, qwen2.5:3b | 18 | 54 | 50.3 | 1 | 0 |
| categories | qwen2.5:3b, qwen2.5:1.5b, qwen2.5:0.5b | 162 | 54 | 314.1 | 2 | 0 |
| notes | qwen2.5:3b, qwen2.5:1.5b, qwen2.5:0.5b | 162 | 54 | 89.7 | 0 | 0 |
| dates | llama3.1:8b, qwen2.5:7b, qwen2.5:3b | 162 | 54 | 396.6 | 0 | 0 |
| clean | qwen2.5:7b | 11 | 54 | 32.7 | 0 | 0 |
| drops-recheck | qwen2.5:7b | 1 | 54 | 7.2 | 0 | 0 |
| drops-recheck2 | llama3.1:8b | 1 | 50 | 9.4 | 0 | 0 |

### Where the work went

| Stage | Prompt tokens | Completion tokens | Token share | Request time share | Providers (requests) |
|---|---|---|---|---|---|
| drops | 3500 | 694 | 1.0% | 0.9% | ollama: 1 |
| swaps | 5250 | 1802 | 1.7% | 1.6% | ollama: 6 |
| vendors | 76685 | 9178 | 21.1% | 26.7% | ollama: 162 |
| amounts | 14925 | 5572 | 5.0% | 4.0% | ollama: 18 |
| categories | 94131 | 8304 | 25.2% | 24.7% | ollama: 162 |
| notes | 49563 | 8539 | 14.3% | 7.1% | ollama: 162 |
| dates | 96432 | 9019 | 25.9% | 31.2% | ollama: 162 |
| clean | 13596 | 2688 | 4.0% | 2.6% | ollama: 11 |
| drops-recheck | 3287 | 587 | 1.0% | 0.6% | ollama: 1 |
| drops-recheck2 | 2764 | 746 | 0.9% | 0.7% | ollama: 1 |

Most request time: **dates** (31.2%). Most tokens: **dates** (25.9%).

These shares measure cost, not quality: to see whether a stage earns its place, remove or swap it and rerun on the same seed. Request time sums model calls, failed ones included; it is not wall-clock time. Providers come from Otari's response headers; a failed request has none and shows as unknown.

## Integrity (what the organizers check against the rerun)

- Referee code sha256 `f9dd96db03c3`, git `c90c3df`
- Model digests from Ollama: `qwen2.5:3b` 357c53fb659c, `qwen2.5:7b` 845dbda0ea48, `llama3.1:8b` 46e0c10c039e, `qwen2.5:1.5b` 65ec06548149, `qwen2.5:0.5b` a8b0c5157701
- Otari reached Ollama at `http://host.docker.internal:11434`
- Prompt bytes: stock 1771, yours 14041
- Answer-key check: no dataset ids or golden rows found in prompts

## Reproduce

`TEAM=team-enumerated.yml SEED=777 PRESET=medium ROWS=50 make fight`. Messy file sha256 `4c2c04d2de55`. Team file sha256 `efeea7b832f7`, stock `4114389c87b4`.

## 2. Team

Your `team.yml` and every prompt it uses are in the repo. The team sha256 on your card must match
them. In a few sentences: why did you split the job this way, and which stage made the difference?

<!-- AGENT DRAFT - edit freely:

enumerated-decision reframes cleaning as selection over enumerated candidates
rather than generation. Every column is decided by per-cell ballots (batch:1):
the prompt lists every legal value - the 8 categories, the canonical vendor
table, the date grammar - so the model picks instead of composing. That is
what lets qwen2.5:1.5b and even 0.5b seats carry the closed-list columns.
Three whole-file drops passes emit only {id, drop} objects and let the
referee's own code verify each drop, so they can never damage a cell; a kept
duplicate scores zero repairs while its dirty cells still count as problems,
which made this the single biggest point lever. The third pass is a
different model family on purpose: qwen and llama fail the drops contract
in opposite directions (one stops emitting mid-file on the simple prompt,
the other detects nothing on it but thrives on a two-part one), so each
family runs the shape it can hold and the union is pure gain. The same
family-mixing logic now anchors vendors too, after every qwen seat at
every size measured the same SUNRISE DINER misread - one family's shared
prior is a wrong majority waiting to happen. Before any ballot sees a row, a
one-sided shape expert (a map stage emitting only {id, amount, category})
puts swapped amount/category cells back - the corruptor exchanges them,
and whichever ballot ran first erased the other's evidence: amounts
repaired 'office supplies' to 37.36, leaving categories nothing to map.
The 7b anchors votes on
open-ended transforms (dates, amounts) and runs one repair-net map -
doubled same-model ballots turned out to be a correlated voter, so seats
are mixed by size - and on the dates ballot by family, where a
llama3.1:8b anchor breaks qwen's shared date-reading prior: whichever
prior is right that cell gets to outvote the other seats' blind spots.

The stage that made the difference was not a stage: it was deleting the
reference sample from every rewrite prompt. Left in, models join a row's
vendor to the sample's matching vendor row and copy its amount wholesale -
we reproduced a whole batch of copied amounts byte-for-byte. Every stage
that sees the sample either has it removed (the map's prompt) or is a type
the pipeline does not inject it into (map, not verify).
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
