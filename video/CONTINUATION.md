# CONTINUATION — state as of 2026-12-02 01:55 local (overnight capture DONE)

## CAPTURES DONE (user asleep; ran unattended ~01:19-01:26)
- video/captures/fight.mp4 — 360s, 2560x1440. Live seed-999 fight COMPLETE on
  camera: team 100.0% (83/83, 0 broken, 53 req, 76s, 4.68GB) vs stock 18.1%
  (+81.9 delta this run). Fight finished by ~175s; rest is idle terminal.
- video/captures/files.mp4 — 100s continuous Edge-kiosk auto-scroll capture.
  Section map (montage-verified): card 0-18s, team 20-38s, prompt 40-80s.
  Clean: no chrome, no popups, no taskbar. KEY FIXES THAT MATTERED: kill
  fightcap cmd window before files capture; edge kiosk needs pre-warmed
  user-data-dir (edgeprof2) — fresh profile shows a sync toast LEAKING USER
  EMAIL for ~15s on first launch; --guest BREAKS kiosk fullscreen.
- face.mp4 27s as before. Frozen card restored, git-clean verified after.
- voice-hybrid-v7.wav (2:43.1) is THE master — user approved ("ok, very
  slightly off if even").

## ASSEMBLY IN QUEUE (~01:54)
- otari-final-face -> video/renders/final_face_v7.mp4 (face cold-open variant)
- otari-final-screen -> video/renders/final_screen_v7.mp4 (screen-only)
- capture_manifest.json = face variant; capture_manifest_noface.json without.
- fit factors: card/team/closer slowed 1.5-1.8x (acceptable: legibility);
  fight 4.7x speedup (narration says sped up); prompt ~2x speedup.

## REMAINING (deadline today 8:59 PM PT)
1. verify_final_video.py both outputs; inspect contact sheets; user watches once.
2. YouTube unlisted upload — MANUAL user step (no OAuth path).
3. SUBMISSION.md: fill S4 video link; S3 friction answers need USER VOICE
   (drafts in HTML comments) — delete comments before publishing.
4. Public repo: create user-owned repo (HedonismJesse, creds in GCM), add
   remote (name undecided, user said decide later), push main. NEVER origin.
5. DoraHacks submit: repo+video links, email only in form.
6. Selective commit housekeeping — pipeline scripts already committed 01:xx
   in commit "video: final-submission capture and conform pipeline".

## Older state below (v1-v6 voice iterations, capture rehearsal details)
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
- Fight capture: cd video && .
ecord_capture.cmd fight -LaunchFight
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


## 2026-12-02 ~10:15 — RETAKE PIVOT (user verdict on v7 finals: 3/10)

User rejected both variants: (1) 27s static face open is boring; (2) cmd-window fight capture
"looks like garbage, definitely not the usable app we discussed". User direction:
- retake the final for more impact — full redesign sanctioned
- separate window overlays/picture-in-picture compositing is ALLOWED and suggested
- voice stays v7 (no complaints about audio)
- user wants regression meta-discussion: what went wrong + tightening

NEW PLAN (visual-design-first):
1. Mock composite fight-block layout from existing assets + live dashboard screenshot; get user approval BEFORE capturing
2. Dashboard = primary fight surface (the usable app); terminal with large font as secondary/overlay for score output
3. Face open: cut to ~5s or drop entirely (pending user pick)
4. One capture pass with arranged/composited layout; assemble; user judges final only

Regression root causes identified (for the meta-discussion):
- trusted broken handoff map too long (phantom footage inventory)
- sequenced voice polish before locking visual plan
- never validated capture visual design with user before overnight run
- over-delegated operation to user instead of driving
Tightening: mockup-approved design before capture; single-pass capture; fixed voice frozen.

Still true/frozen: voice-hybrid-v7.wav + timing json final; frozen card seed 999 git-clean;
files captures (card/team/prompt) are GOOD and reusable; deadline 2026-12-02 20:59 PT (~10h left).

## 2026-12-02 ~11:00 — DASHBOARD BREAKTHROUGH (retake asset unlocked)
- Full React dashboard now LIVE at localhost:8000 (was: only quickstart fallback page).
- Recipe: otari is an EDITABLE install (.venv pth -> src/), so `pnpm --dir web install && pnpm --dir web run build`
  outputs to src/gateway/static/dashboard/ and the production otari.exe serve picks it up after restart. NO copying needed.
- Sign-in: master key = OTARI_MASTER_KEY from fight-night .env (sk-otari- format, 47 chars; API-validated 200).
  First paste attempt failed (corrupted clipboard extraction) — re-copy exact bytes via python regex, ctrl+a then ctrl+v.
- Gateway runs via bash C:/Users/jesse/Documents/PythonDev/otari/start-otari.sh (sources fight-night .env,
  overrides OLLAMA_URL_FROM_DOCKER). Boot ~25s. Dashboard pages: overview.requests/sessions/traces/playground/routing/keys/budgets.
- Devin browser preview tab (localhost:8000) is signed in now — but the CAPTURE browser (Edge kiosk) will need its own sign-in.
- NOTE: dashboard sign-in session is cookie-based; capture profile must sign in BEFORE recording (key never on screen).
- Next: explore dashboard pages for live-fight visual value, build mockup composite, user approval, then capture.
