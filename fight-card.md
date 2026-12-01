# Fight card: Otari Fight Night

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
