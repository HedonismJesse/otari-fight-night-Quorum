# enumerated-decision — service demo

A small web front for the real cleaning pipeline. Nothing is simulated: uploads
run through `team-enumerated.yml`, its prompts, the Otari gateway and local
Ollama — the same path as `make clean`.

## Poke it without the stack (replay mode)

No Ollama, no Otari, no `.env` — just Python and this repo:

```bash
python demo/server.py --replay
# http://localhost:8090
```

It streams the **recorded seed-777 fight** — the real 686-call feed from
`demo/replay/calls.jsonl`, landing on the real cleaned file
(`demo/replay/team.clean.csv`, the 100% net-repair output). The health pills
say `replay` so there is no confusion about what is live. Uploads are ignored
in replay mode; the point is watching the actual run.

## Run it live

Requires the fight environment: `.env` keys, Otari up, Ollama models present.

```bash
uv run python demo/server.py
# http://localhost:8090
```

Drop a CSV on the page. The console streams every model call as it happens —
stage, model, rows, seconds. When the run lands, the result view diffs messy vs
cleaned cell-by-cell, marks removed duplicate/junk rows, and attributes each
repair to the stage that decided it. `download clean.csv` gives the file back.

`demo/presentation.csv` is a 10-row cast drawn from the real scored file —
every corruption class in one small file: the verbatim duplicate pair, the
fake-header junk row, the `office supplies`/`37.36` swapped row, a digits
date, a month-name date, the ambiguous `01/07` slash date, case-mangled
vendors and synonym categories. A full live pass over it runs ~130 model
calls in three to five minutes — sized for a screen recording.

## API

| | |
|---|---|
| `GET /api/health` | gateway + ollama + team status (or `replay`) |
| `POST /api/clean?name=x.csv` | raw CSV body → `{run_id}` |
| `GET /api/runs/<id>` | live status + per-call feed |
| `GET /api/runs/<id>/result` | per-cell diff, drops, timing |
| `GET /api/runs/<id>/clean.csv` | the cleaned file |

## Honest limits

- Live runs are synchronous model work: a ~19-row file takes a few minutes of
  model time (three ballots per cell, by design). Replay takes about a minute.
- The seed-777 card is 100.0% net repair — the two measured tail classes
  (ambiguous slash dates, swapped amount/category cells) each have a dedicated
  seat now. A different seed could still surface an unseen class; that is what
  the seed sweep in `runs/` measures.
- The service trusts the same id-assignment rule as `clean_file`: exact
  duplicate rows share an id so a model's `drop` removes one copy, never all.
