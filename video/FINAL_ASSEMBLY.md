# Final assembly runbook

Current voice master: `voice-hybrid-v3.wav` (164.843s), timing map
`voice-hybrid-v3.timing.json`, rendered-medium verification
`verify_medium_hybrid_v3.json`.

Inputs ready:

- Assembler: `assemble_final.py` — uses the voice as master clock, keeps video
  continuous across intentional narration air gaps, and detects the team/prompt
  visual handoff at the word “Third,” when the rendered verification transcript
  exists.
- Capture preflight: `validate_captures.py` — reports missing clips, source
  durations/resolutions, and the speed factor each shot will receive.
- Capture plan: `CAPTURE_PLAN.md`
- User-operated recorder: `record_capture.cmd` / `record_capture.ps1` (`fight -LaunchFight` opens the visible fight terminal and protects the frozen card)
- Capture service preflight: `preflight_capture.py` — currently PASS
- Frozen-card protection helpers: `backup_frozen_card.ps1` /
  `restore_frozen_card.ps1`
- Manifest: `capture_manifest.json`

## Capture order

1. Run `backup_frozen_card.ps1` before the live fight capture.
2. `fight` — most important; capture the real terminal fight uncut.
3. Run `restore_frozen_card.ps1` immediately after the fight if the live run
   overwrote the frozen submitted card.
4. `card`, `team`, `prompt`, `closer` — short, controlled file shots.
5. Optional `face` — only for the cold-open variant. No DirectShow webcam was
   detected on this machine; use a phone recording transferred into
   `video/captures/face.mp4` if this variant is still wanted.

Example manual capture commands:

```powershell
cd C:\Users\jesse\Documents\PythonDev\otari-fight-night
python video\preflight_capture.py
cd video
.\record_capture.cmd fight -LaunchFight
.\record_capture.cmd card
.\record_capture.cmd team
.\record_capture.cmd prompt
.\record_capture.cmd closer
```

## Preflight once captures exist

```powershell
cd C:\Users\jesse\Documents\PythonDev\otari-fight-night
python video\validate_captures.py video\capture_manifest.json video\voice-hybrid-v3.timing.json
```

Do not assemble if required clips are missing or low-resolution. Heavy speed
warnings are acceptable for `fight` because the narration explicitly says that
portion is sped up; they are not acceptable for card/team/prompt/closer.

## Render once captures exist

Direct invocation is intentionally hook-blocked as measured work. Enqueue:

```powershell
cd C:\Users\jesse\Documents\PythonDev\ai-hub
python scripts\gpu_queue.py add "cd /d C:\Users\jesse\Documents\PythonDev\otari-fight-night && python video\assemble_final.py --manifest video\capture_manifest.json --voice video\voice-hybrid-v3.wav --timing video\voice-hybrid-v3.timing.json --out video\renders\final_hybrid_screen.mp4 --preset medium --crf 20" --name otari-final-hybrid-screen --resource cpu --cls light --est 8 --no-row
```

For the face variant, add `video/captures/face.mp4` as the `face` entry in the
manifest and output `final_hybrid_face.mp4`. The assembler finds the start of
“what you're watching...” from `verify_medium_hybrid_v3.json`; use
`--face-cut SECONDS` only to override manually.

## Verification before upload

- `ffprobe` duration must be <=180s.
- Watch the whole final once at normal speed.
- Confirm the fight footage is real and legible, card/team/prompt shots are the
  real files, `.env` never appears, and no generated scratch/motion-graphics
  footage slipped into the final.
- Check that visual transitions land cleanly: fight→card around 64.1s,
  card→team around 95.5s, team→prompt at “Third,” (~129.7s), prompt→card around
  149.5s.
- The existing medium verification covers the voice unless the voice track is
  edited again.
