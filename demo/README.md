# enumerated-decision — service demo

A small web front for the real cleaning pipeline. Nothing is simulated: uploads
run through `team-enumerated.yml`, its prompts, the Otari gateway and local
Ollama — the same path as `make clean`.

## Run it

From the repo root (requires the fight environment: `.env` keys, Otari up,
Ollama models present):

```bash
uv run python demo/server.py
# http://localhost:8090
```

Drop a CSV on the page. The console streams every model call as it happens —
stage, model, rows, seconds. When the run lands, the result view diffs messy vs
cleaned cell-by-cell, marks removed duplicate/junk rows, and attributes each
repair to the stage that decided it. `download clean.csv` gives the file back.

`demo/data/messy-sample.csv` is a 19-row slice of the seed-777 fight file with
every corruption class present — duplicate pairs, a junk header row, swapped
amount/category cells, ambiguous slash dates, mojibake, missing fields.

## API

| | |
|---|---|
| `GET /api/health` | gateway + ollama + team status |
| `POST /api/clean?name=x.csv` | raw CSV body → `{run_id}` |
| `GET /api/runs/<id>` | live status + per-call feed |
| `GET /api/runs/<id>/result` | per-cell diff, drops, timing |
| `GET /api/runs/<id>/clean.csv` | the cleaned file |

## Honest limits

- Runs are synchronous model work: a ~19-row file takes a few minutes of model
  time (three ballots per cell, by design).
- The one known miss class is fully-ambiguous slash dates (`01/07/2026`,
  both numbers ≤ 12) — the ballot's MM/DD prior loses roughly one draw in three
  there; see `SUBMISSION.md` for the measured boundary.
- The service trusts the same id-assignment rule as `clean_file`: exact
  duplicate rows share an id so a model's `drop` removes one copy, never all.
