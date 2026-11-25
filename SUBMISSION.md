# Submission

Fill this in, commit it to your public repo, and link the repo on DoraHacks. Your email address
goes in the DoraHacks form, not here: this file is public.

## 1. Fight card

Paste your `fight-card.md` here. Its "Requests served locally" row must show 100% for your team, the official
stock sha256 `13571dac3037`, and a clean answer-key check in the Integrity section. Run it on a second seed too if you can; judges like a delta that holds.

## 2. Team

Your `team.yml` and every prompt it uses are in the repo. The team sha256 on your card must match
them. In a few sentences: why did you split the job this way, and which stage made the difference?

## 3. Feedback (the friction log)

Specific beats polite.

**Where did setup or the fight slow you down or break?** Steps to reproduce if you can.

<!-- DRAFT EXAMPLE (entrant rewrites in own voice):
- On Windows, `uv run` stalled on its lockfile; worked around by calling
  `.venv/Scripts/python.exe fight.py` directly.
- The referee reads prompt files in the OS codepage (cp1252 here): one
  non-ASCII character in a prompt and the fight dies mid-run. Repro: put a
  smart quote in a prompt, run `make fight`.
- The prompt scanner treats literal T#### strings as a data leak - a worked
  example containing T0012 flagged the card. Fair rule, undocumented tripwire.
- Biggest slowdown: there is no way to see what a voter answered. The log has
  per-request timing and row counts but no reply text; every "why did the
  vote go wrong" meant re-asking the model by hand outside the harness. And
  the 20-row loop diverged enough from 50-row results that we had to iterate
  at ~900 requests per run.
-->

**What did you look for in Otari (dashboard, logs, config) and not find?**

<!-- DRAFT EXAMPLE:
- Per-request payloads (prompt + reply) in fight-log.jsonl - a
  --dump-replies flag would have cut debug time a lot.
- A per-cell diff view: which cells each stage touched. We wrote
  analyze_run.py to diff messy -> output -> golden per cell; that is the
  view the dashboard lacks.
- Which specific rows a stage lost or garbled - the card gives counts per
  stage; row ids would localize failures instantly.
-->

**Would you put Otari in front of your own local models after this? Why or why not?**

<!-- DRAFT EXAMPLE:
Yes - with one condition. What Otari proved here is that it can sit
transparently between an orchestrator and Ollama, meter every request,
attest 100% local serving, and enforce integrity on the artifact. That is
the observability layer a home box does not have. The use we would actually
run: self-hosted Ollama on an always-on box with Otari in front, reachable
from a phone - local AI you can actually reach and audit. The condition:
the auth story needs to hold beyond localhost first - `make keys` exists,
but an unauthenticated inference endpoint is a free GPU for whoever scans
it.
-->

## 4. Video

Link to your screen recording, up to 3 minutes, with your voice: `make fight` running, your fight
card, and what you changed in `team.yml` and why.
