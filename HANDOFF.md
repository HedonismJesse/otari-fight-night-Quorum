# HANDOFF — FINAL STATE (2026-11-30 late PST, ~46h before deadline)

## DONE — submission is technically packaged
- **Final team**: `team.yml` = quorum-fast 3-pass chain (scanemit/covered/scanemit drops at
  batch-100, then batch-1 repair; one qwen2.5:7b, 4.68 GB). team-fast.yml is an identical copy.
- **Final card** (repo root, force-added, committed in a6a66ca): seed 777, ROWS=50, medium,
  TEAM=team.yml — **100.0% net repair, +65.9 vs stock, 85/85 fixed, 0 broken, dup kept 0,
  53 requests, 64s, 4.68 GB, net/GB 21.4**. Stock sha `13571dac3037` (official), referee
  `f8ffb651e804` @ c90c3df. **`check-card`: PASS.**
- **Validation across seeds** (chain team): 2026=96.1 (ceiling 97.1), 999=91.6/97.6 (two draws,
  repair variance only, dup 0 both), 777=100.0. Harness: dup kept 0 on 5/6 seeds, 1 on 999.
- **SUBMISSION.md**: final card pasted in §1, §2 rewritten for the chain architecture,
  §3 friction-log drafts present (incl. the Windows cp1252 referee crash),
  §4 video placeholder empty.
- **Film**: `video/renders/video_2026-11-30_23-18-12.mp4` (80s, 5.8MB) — rendered, frame-verified
  against the final card. Narrative: act-one ensemble (686 req/21min) → measurement loop →
  failure mechanisms → receipt at final numbers. Demo scene cut. npm check passes.
- CRLF root cause fixed: local `core.autocrlf=false`, working tree LF — cards are now eligible.

## GOTCHAS burned into this repo's operation
- `.env` edits: write+flush+close in a `with` block and RE-READ to verify; backgrounded shells
  can die before python flushes (cost us: two "777" fights that silently ran seed 999).
- Fights need `PYTHONUTF8=1` on Windows or write_csv dies on C1 chars (UnicodeEncodeError cp1252)
  AFTER the full stock phase. Also `AI_HUB_GPU_DIRECT=1` in the command string for the hook.
- Always launch with explicit `workdir`/cd — one-shot shells reset to ai-hub.
- Commits need `AI_HUB_SKIP_COMMIT_QUEUE_GATE=1`.

## USER-ONLY REMAINING (deadline Dec 2 23:59 ET)
1. **§3 friction log**: rewrite the three answers in your own voice (drafts are in the comments).
2. **The video** (up to 3 min, YOUR VOICE, screen recording): the rules say make-fight running,
   the fight card, and what you changed in team.yml and why — and "no AI-generated video".
   The rendered film is authored motion graphics of your own measurements, but the safe read is:
   record your screen + voice yourself. You can play the mp4 in a window as part of the recording
   or use it as visual reference; the terminal fight + card + team.yml walkthrough is the core.
   Re-running a fight for the recording: `SEED=777 TEAM=team.yml` in .env, remember PYTHONUTF8=1.
3. **Public repo**: origin is still the mozilla-ai template — create YOUR repo, add remote, push.
   Then link it + the video on DoraHacks. Email goes in the DoraHacks form, not SUBMISSION.md.
4. Optional: rerun `uv run fight.py check-card fight-card.json` once more after any edit spree.
