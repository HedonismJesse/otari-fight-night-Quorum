# Session handoff — Otari Fight Night, quorum-fast hardening + submission

Paste into a fresh session:

---

You are continuing the **Otari Fight Night** contest entry in `C:\Users\jesse\Documents\PythonDev\otari-fight-night`. Deadline **2026-12-02 11:59 PM ET**. Read `tools/HARDENING_NOTES.md` first — it is the complete loop state — then `EXECUTOR_HARDENING.md` (the class document, our comprehensive writeup) and `video/FILM_V2_SCRIPT.md` (the film plan). AGENTS.md rules are absolute: never touch `fightnight/`, `teams/stock.yml`, `data/` contents in prompts.

## Where things stand

- **Incumbent quorum is a valid, submittable 100% submission** (team-quorum.yml, card proven on seed777). It is the floor; nothing touches it until quorum-fast beats it across seeds.
- **quorum-fast** (team-fast.yml: drops batch-100 + drops-recheck + repair batch-1, single qwen2.5:7b, 4.68 GB) scored **100.0% in a real fight on seed777 — 52 requests, 61 seconds** vs the incumbent's 686 req/1238s/12.92 GB. Multi-seed real fights: 777=100, 999=96.4 (2 self-sealing date day-slips), 2026=82.4 (**dup kept 5 — drops stage failure, the current frontier**).
- The failure taxonomy is fully mapped and probe-verified: structural-contract, attention-geometry (batch contamination), attention-zero-sum, attractor priors, capability floor, self-sealing executor noise. The drops mechanism is named: output-completeness failure in dense emission (the scan is fine, rows go missing), and sparse inversion fails because dense output IS the scan scaffold.

## The queue, in order

1. **Scan-then-emit drops measurement** (~15 min). Hypothesis: prompt asks the model to write repeated ids as plain analysis first, then the JSON array — explicit computation plus dense scaffold. Build it in prompts/, measure with the drops probe: `uv run python -u tools/policy_harness.py --prompt prompts/<new> --models qwen2.5:7b --seeds 2026,777,999,7,42,31337 --batch 100 --drops` (~10s/seed). Baseline to beat: dup kept 1-4/seed. If it converges to 0, update team-fast.yml drops stages, run real fights on 2026/999/777 (`SEED=<n> TEAM=team-fast.yml` in .env, `uv run fight.py`), target oracle ceiling everywhere (777/999 ceiling 100, 2026 ceiling 97.1 — blanked notes).
2. **Film execution** per video/FILM_V2_SCRIPT.md — fancy-school lecture structure. Scenes card/miss/counter already edited (never visually verified); pipeline.html deliberately unchanged (act 1); demo.html/index.html need stale-ensemble-copy review. Mandatory: invoke the hyperframes skill first, `npm run check` after edits, snapshot review, then render. Demo recording: server needs the team-fast pipeline switch first.
3. **Submission packaging**: `git add -f fight-card.json fight-card.md` from the FINAL run (Marcus's instruction, repo root), paste card into SUBMISSION.md, per-stage evidence table for architecture story. **The user's §3 friction log in their own voice — cheapest 10 points, only they can write it.** Remind them.
4. If time allows: batch-2/3 middle-point measurement, narrow-pass capability-floor test (can 3b execute single-column passes?), llama diverse-eyes drops cost-benefit.

## Operational knowledge (hard-won, keep)

- Commits need `AI_HUB_SKIP_COMMIT_QUEUE_GATE=1 git commit` — an ai-hub hook intercepts plain commits in this repo. Never fight hooks otherwise.
- Otari gateway runs at localhost:8000 already; Ollama localhost:11434; `docker` CLI is NOT on PATH but isn't needed if the gateway is up.
- Harness modes: `--preclean` (production post-drops input), `--chain a,b,c` (multi-pass), `--drops` (drops-stage reliability), `--rawdir` (raw output capture — always use when diagnosing). Python block-buffers: results land at process end; poll log files, not shell buffers.
- temp 0.1 = measurements reproducible; same-input failures are systematic not random.
- Real fights write `fight-card.md/json` to repo ROOT (gitignored — do not force-add until the final run).
- The flag-everything exploit is documented in EXECUTOR_HARDENING.md lesson 6 — we decline it deliberately; do not use it.

## Sphere research program (secondary, after contest-critical work)

In ai-hub: route-check adjacency before minting anything. Read `Artifacts/instrument_space/skeleton_key.jsonl` first — its craft vocabulary (see-lock/key-vision → cut-key/certificate-forge → turn/certificate) may already cover trust-boundary content. The execution-hardening childsphere of oracle-ceiling is designed (vocab and instruments in HARDENING_NOTES.md) — mint only after the adjacency read, with EXECUTOR_HARDENING.md as the founding document. The submission-artifacts ledger already carries measurement rows for this arc.

## Tone

The user's philosophy: measure don't guess, systems carry the work, one small model is enough if the systems are right, iterate to ceiling not to good-enough, understanding first — the moral choices are a luxury purchased with comprehension. They follow the meta-level as much as the contest. Keep the loop discipline: oracle-first, structure-gate, probe-before-sweep, single-variable patches.
