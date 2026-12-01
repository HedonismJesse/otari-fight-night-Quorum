"""Measure chained drops passes (serial decorrelation) per seed.

Each pass is a whole-file batch-100 drops map with its own prompt; pass 2 receives
the post-drop file from pass 1, so positional-tracking misses decorrelate. Reports
dup kept / junk kept / real rows lost after the full chain.

Usage: uv run python -u tools/drops_chain_probe.py --chain prompts/drops-scanemit.md,prompts/drops-covered.md --seeds 2026,777,999
"""
import argparse, sys, json
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from policy_harness import generate, run_policy, apply_drops


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chain", required=True, help="comma-separated prompt files, in order")
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--seeds", default="2026,777,999")
    args = ap.parse_args()

    prompts = [Path(x.strip()).read_text(encoding="utf-8") for x in args.chain.split(",")]
    for seed in [int(s) for s in args.seeds.split(",")]:
        golden, messy = generate(seed)
        rows = [dict(r) for r in messy]
        tot_req, tot_s = 0, 0.0
        for p in prompts:
            out, st = run_policy(p, args.model, rows, 100)
            rows = apply_drops(out)
            tot_req += st["requests"]; tot_s += st["seconds"]
        ids = [str(r.get("id", "")).strip() for r in rows]
        counts = Counter(x for x in ids if x)
        dup_kept = sum(c - 1 for c in counts.values() if c > 1)
        junk_kept = sum(1 for x in ids if not x)
        gids = {str(r["id"]) for r in golden}
        present = {str(r.get("id", "")).strip() for r in rows}
        missing_real = len(gids - present)
        print(f"seed {seed}: dup kept {dup_kept}  junk kept {junk_kept}  real rows lost {missing_real}  [{tot_req} req, {tot_s:.0f}s]")


if __name__ == "__main__":
    main()
