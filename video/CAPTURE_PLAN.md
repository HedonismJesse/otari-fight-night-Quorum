# Final capture plan — real screen recording

The narration is the master clock. Capture these shots as separate clips in
`video/captures/` using any real screen recorder (Xbox Game Bar Win+Alt+R is
fine). 1080p or higher preferred; terminal/editor font large enough to read.

## Required filenames and target lengths

1. `fight.mp4` — the live fight terminal from launch through completion.
   Recommended command: `PYTHONUTF8=1 AI_HUB_GPU_DIRECT=1 uv run fight.py`
   with the source-installed gateway already healthy. Docker is not used on this
   machine. Assisted command: `record_capture.cmd fight -LaunchFight` — it backs
   up the frozen card, starts the hidden desktop recorder, opens a visible fight
   terminal, and restores the card when recording finishes. The narration says
   this is about four minutes in real time and is sped up; capture the full run
   uncut. The assisted command protects the frozen submitted card automatically;
   if capturing manually, use `backup_frozen_card.ps1` beforehand and
   `restore_frozen_card.ps1` afterward.
2. `card.mp4` — 45–55 seconds scrolling/reading the real `fight-card.md`,
   including headline result, deltas, integrity, requests, model weights and
   local serving. Slow enough that key numbers are legible.
3. `team.mp4` — 30–40 seconds on `team.yml`, emphasizing ordering and batch
   size. It is fine to scroll or use a large-font editor.
4. `prompt.mp4` — 15–25 seconds on `prompts/policy-repair.md`, emphasizing that
   the prompt executes a repair policy rather than improvising answers.
5. `closer.mp4` — 15–20 seconds back on the submitted `fight-card.md`, ending
   on the headline/result area. If omitted, the assembler reuses `card.mp4`.

## Optional face cold-open

`face.mp4` — phone recording of the opening through “What you're
watching is what replaced it.” No DirectShow webcam device was detected on
this machine, so record on a phone and transfer the file. If supplied, two
final variants can be built: screen-only and face-cold-open cutting to screen
exactly on that line.

## Capture quality rules

- No generated visuals, no motion-graphic substitutes in the final.
- Capture only the intended window if privacy is a concern; full desktop is not
  required. Windowed captures are fine.
- Do not type or expose secrets. `.env` must never appear on screen.
- Keep mouse movement minimal and deliberate.
- The terminal fight must be real local work. Do not fake or hand-animate it.

Before capture, run `python video\preflight_capture.py`; it must PASS.

## After capture

Drop the files in `video/captures/`, then the assembler consumes
`video/capture_manifest.json` and the selected voice timing JSON. It normalizes
to 1920x1080/30fps, speeds the full fight into the opening fight block, splits
`team.yml` vs `policy-repair.md` inside the “what changed” block, and cuts back
to the card for the close.
