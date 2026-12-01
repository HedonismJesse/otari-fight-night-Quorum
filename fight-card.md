# Fight card: Otari Fight Night

**quorum-fast** beat the stock team by **+65.9 points**: net repair 100.0% vs 34.1% on 50 rows (58 messy, 85 problems), preset `medium`. Generated 2026-12-01T07:13:28+00:00.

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
| Net repair | 34.1% | **100.0%** (+65.9) |
| Problems fixed | 41 / 85 | 85 / 85 |
| Clean cells broken | 12 | 0 |
| Cells exactly right (reference) | 75.3% | 100.0% |
| Duplicates kept | 2 | 0 |
| Real rows dropped | 0 | 0 |
| Junk rows kept | 1 | 0 |
| Rows a model lost or garbled (kept as-is) | 14 | 102 |
| Failed requests (timeouts, gateway errors) | 0 | 0 |
| Real rows a model tried to delete (refused) | 11 | 13 |
| Request seconds (including failures) | 43.8 | 63.6 |
| Requests | 12 | 53 |
| Model weights loaded | 1.93 GB | 4.68 GB |
| Net repair per GB | 17.7 | 21.4 |
| Requests served locally | 100% | 100% |

Repair rate per column, stock: date 64.0%, vendor 36.8%, amount 61.5%, category 37.5%, note 25.0%

Repair rate per column, yours: date 100.0%, vendor 100.0%, amount 100.0%, category 100.0%, note 100.0%

## Otari usage (from the gateway's own log, per team key)

| | stock | yours |
|---|---|---|
| Requests | 12 | 53 |
| Errors | 0 | 0 |
| Prompt tokens | 17592 | 102354 |
| Completion tokens | 6141 | 4184 |
| Avg gateway latency (ms) | 3632 | 1180 |
| Cost | $0.00 | $0.00 |

## Your team, stage by stage

| Stage | Model | Requests | Rows | Seconds | Rows lost or garbled | Failed requests |
|---|---|---|---|---|---|---|
| drops | qwen2.5:7b | 1 | 58 | 4.4 | 52 | 0 |
| drops-recheck | qwen2.5:7b | 1 | 55 | 7.8 | 1 | 0 |
| drops-recheck2 | qwen2.5:7b | 1 | 52 | 3.8 | 49 | 0 |
| repair | qwen2.5:7b | 50 | 50 | 47.5 | 0 | 0 |

### Where the work went

| Stage | Prompt tokens | Completion tokens | Token share | Request time share | Providers (requests) |
|---|---|---|---|---|---|
| drops | 3592 | 318 | 3.7% | 7.0% | ollama: 1 |
| drops-recheck | 3325 | 627 | 3.7% | 12.3% | ollama: 1 |
| drops-recheck2 | 3249 | 272 | 3.3% | 6.0% | ollama: 1 |
| repair | 92188 | 2967 | 89.3% | 74.7% | ollama: 50 |

Most request time: **repair** (74.7%). Most tokens: **repair** (89.3%).

These shares measure cost, not quality: to see whether a stage earns its place, remove or swap it and rerun on the same seed. Request time sums model calls, failed ones included; it is not wall-clock time. Providers come from Otari's response headers; a failed request has none and shows as unknown.

## Integrity (what the organizers check against the rerun)

- Referee code sha256 `f8ffb651e804`, git `c90c3df`
- Model digests from Ollama: `qwen2.5:3b` 357c53fb659c, `qwen2.5:7b` 845dbda0ea48
- Otari reached Ollama at `http://host.docker.internal:11434`
- Prompt bytes: stock 1746, yours 9611
- Answer-key check: no dataset ids or golden rows found in prompts

## Reproduce

`TEAM=team.yml SEED=777 PRESET=medium ROWS=50 make fight`. Messy file sha256 `435f77353445`. Team file sha256 `33c64ae5b0b0`, stock `13571dac3037`.
