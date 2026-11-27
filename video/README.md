# video/ — the submission film

A 92-second [HyperFrames](https://hyperframes.heygen.com) composition — HTML/CSS/GSAP
scenes rendered to MP4. Every number and string on screen is pulled from the real
scored run (`runs/20261126T165538294805Z`), not mocked: cell diffs via
`analyze_run.py`, stage seats from `team-enumerated.yml`, log lines verbatim from
`fight-log.jsonl`, card stats from `fight-card.md`.

## Scenes

| Time | Scene | What it shows |
|------|-------|---------------|
| 0–32s | `counter` | net-repair counter climbing on real before→after cell flips |
| 32–50s | `miss` | the one cell that stayed wrong — T0022 `01/07/2026`, with its real ballot anatomy |
| 50–66s | `pipeline` | the 8-stage rail from `team-enumerated.yml` + verbatim log lines |
| 66–78s | `demo` | the service surface (`demo/server.py`) running the same pipeline |
| 78–92s | `card` | `fight-card.md` typing in → `ed/` end card |

## Build

```bash
cd video
python tools/gen_bed.py        # regenerates assets/bed.wav (deterministic, seeded)
node <skills>/hyperframes/scripts/plugin-cli.mjs check      # 0 errors, 0 warnings
node <skills>/hyperframes/scripts/plugin-cli.mjs preview    # http://localhost:3002
node <skills>/hyperframes/scripts/plugin-cli.mjs render     # MP4 out
```

`STORYLINES.md` has the three options considered; `SPEC.md` pins the picked one;
`REVIEW.md` records the frame-by-frame check before render.
