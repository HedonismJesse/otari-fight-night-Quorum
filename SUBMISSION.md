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

I had some setup issues at start, but what actually slowed the iteration loop was not being able to see what a voter answered — there's no reply text in the logs, so every wrong cell meant re-asking the model by hand. And the verify stage silently appends the reference sample to the prompt; my rewrite model started copying sample vendors into real rows until I read the pipeline and changed the stage type.

## 3. Feedback (the friction log)

Specific beats polite.

**Where did setup or the fight slow you down or break?** Steps to reproduce if you can.

Per-request payloads — prompt plus reply. I ended up re-issuing suspect calls by hand outside the harness and writing my own per-cell differ (messy → output → golden) to see which stage touched which cell. A `--dump-replies` flag would have cut my debug time in half; row-level failure ids instead of per-stage counts would localize the rest.

**What did you look for in Otari (dashboard, logs, config) and not find?**

Yes — the observability is exactly what a home box doesn't have: metering every request, attesting 100% local serving, integrity on the artifact. I'd run self-hosted Ollama with Otari in front, reachable from a phone. The one condition: auth has to hold beyond localhost — an unauthenticated inference endpoint is a free GPU for whoever scans it.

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
