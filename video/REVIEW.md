# Review — enumerated-decision (92s, Storyline C: "The One That Got Away")

Check: 0 errors, 0 warnings, 69/69 contrast AA. Snapshots at 2/6/10/20/34/40/52/58/68/72/76/84/90s.

## Beats verified against frames

- **0–28s counter montage** — real diffs only (pulled from run `20261126T165538294805Z`
  via `analyze_run.py`; the `Calbe Depot` flip was dropped — that typo lived on the
  dropped copy, not the kept row). Counter reaches 98.8%; drop-tag fires on the T0016 pair.
- **28–48s the miss** — T0022 `01/07/2026` flips to amber `2026-07-01`, golden annotation,
  real ballot anatomy (7b wrong, 3b right, 1.5b split), tally "2 of 3 read it day-first —
  on this draw". Ends on "reported by name, not rounded into a hundred."
- **48–65s pipeline** — vertical rail built from `team-enumerated.yml` (8 stages, real
  seats), terminal streams verbatim `fight-log.jsonl` lines (req numbers + model-seconds).
- **66–78s the service** — `demo/server.py`'s real UI rebuilt as a comp: localhost:8090,
  stage chips light in run order, feed streams real call format, diff table lands
  attributed cells ("was X").
- **78–92s card + end card** — `fight-card.md` stats type in (98.8%, +69.4, 679 requests,
  100% local), then `ed/ enumerated-decision` mark.

## Known cosmetic notes

- At 52s the terminal has just started streaming (by design — lines stagger in).
- Montage counter races early (flips are front-loaded; later strips arrive in groups).

Verdict: render-ready pending user's eyeball pass in preview.
