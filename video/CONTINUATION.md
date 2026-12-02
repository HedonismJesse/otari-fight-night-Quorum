# CONTINUATION — state as of 2026-12-02 00:20 local

## VOICE — effectively final pending user ears
- **voice-hybrid-v7.wav (2:43.1) is the candidate master.** Public base + three
  patches from the user's CLOSE-MIC pickup re-reads (pickupcloser.wav, copied to
  video/source-pickups.wav; the far take is preserved as source-pickups-far.wav).
- Close take measured within 1.5 dB of the public voice (far take was 9 dB off —
  that was the audible "distance" the user caught in v6).
- Whisper verification of the rendered master: clean (single "model", correct
  cost/duplicate/copy passages, "byte for byte" correct).
- Take selection: last clean read per line (cost 5/5, surviving 2-after-cursor,
  batch 3-after-cursor); decisions in edit_decisions_hybrid_pickup.json via
  make_pickup_decisions.py (scans newest-first, requires end anchor resolvable).
- Audition clips: audition-v7-cost-join.mp3 / -duplicate-join.mp3 / -batch-join.mp3.
- Fallbacks if v7 rejected: v6gm (gain-matched far pickups), v5 (pitch-lifted
  radio donors) — both verified but tonally inferior.
- render_voice_hybrid.py honors PICKUP_SRC env var for source override.
- Timing: voice-hybrid-v7.timing.json; blocks at 0/29/64/95/148.5, end 163.07.

## CAPTURE — the only remaining production step
- preflight_capture.py PASS (otari source-install healthy at
  http://localhost:8000/api/v1/health — Docker NOT used; ollama digests verified
  qwen2.5:3b 357c53fb659c + qwen2.5:7b 845dbda0ea48; frozen card git-clean).
- Fight capture: cd video && .ecord_capture.cmd fight -LaunchFight
  (auto backup/restore frozen card, hidden ffmpeg gdigrab 2560x1440@30,
  visible fight terminal, 12s countdown, 330s fixed duration).
- Then card/team/prompt/closer captures (~2.5min total). Targets vs v7 timing:
  fight ~37s, card ~31s, team ~34s, prompt ~20s, closer ~15s after conform.
- face.mp4 (27s) already in captures/ + manifest; validates ok.
- validate_captures.py video/capture_manifest.json video/voice-hybrid-v7.timing.json

## ASSEMBLY/VERIFY — smoke-tested
- assemble_final.py: face smoke test passed through queue (test_out_face.mp4).
  QUEUE GOTCHA SOLVED: bare 'python' in queued jobs resolves to the WindowsApps
  store stub in the runner context -> "Access is denied." Always enqueue with
  full interpreter path C:\Python314\python.exe (backslashes, cmd /c treats
  forward slashes in the command token as switch separators).
- verify_final_video.py checks duration/res/fps/audio/black-gaps+contact sheet.

## SUBMISSION CHAIN (after video)
- YouTube unlisted upload is MANUAL (user) — no OAuth path exists.
- SUBMISSION.md §3 friction answers still in HTML comments, need user voice.
- §4 video link empty until upload. Repo publish: HedonismJesse Git Credential
  Manager auth OK; create user-owned public repo, NEVER push to origin
  (origin = mozilla-ai template). Name undecided ("Decide later").
- DoraHacks: repo + video links, email only in the form.

## Earlier state (v1–v6, capture inventory, scratch conforms)

