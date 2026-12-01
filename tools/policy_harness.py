"""Measure policy-prompt execution reliability per model, offline, on any seed.

Replicates the fight exactly where it matters: the dataset generation recipe
(make_golden/corrupt with seed and seed+1), the referee's user-message format,
temperature 0.1, max_tokens 120/row+200, production parse_rows/_merge merge
semantics, production drop mechanics, and production grade().

Usage:
    uv run python tools/policy_harness.py --prompt prompts/policy-repair.md \
        --models qwen2.5:7b,llama3.1:8b --seeds 999,31337 --batch 10
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx

from fightnight.corrupt import COLUMNS, corrupt, make_golden
from fightnight.grade import grade
from fightnight.pipeline import _merge, _truthy, parse_rows

OLLAMA = "http://localhost:11434"
USER_TEMPLATE = (
    "Rows:\n{rows}\n\nReturn the corrected rows as a JSON array of objects with the same keys "
    "and every value as a string{extra}."
)
MAP_EXTRA = '. A junk row or a duplicate that should be removed gets "drop": true'


def generate(seed: int, rows: int = 50, preset: str = "medium"):
    """Exact fight recipe: golden from Random(seed), messy from Random(seed+1)."""
    golden = make_golden(rows, random.Random(seed))
    messy = corrupt(golden, random.Random(seed + 1), preset)
    return golden, messy


def chat_ollama(model: str, system: str, user: str, max_tokens: int, timeout: float = 300.0) -> str:
    r = httpx.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "options": {"temperature": 0.1, "num_predict": max_tokens},
        },
        timeout=timeout,
    )
    r.raise_for_status()
    return r.json()["message"]["content"]


def apply_drops(rows: list[dict]) -> list[dict]:
    """Production drop mechanics, simplified: honor drop:true for empty ids and for duplicate
    copies beyond the first; never drop the last copy of an id."""
    ids = [str(r.get("id", "")).strip() for r in rows]
    from collections import Counter

    counts = Counter(x for x in ids if x)
    remaining = Counter(counts)
    kept: list[dict] = []
    for r, rid in zip(rows, ids):
        if _truthy(r.get("drop")):
            if rid == "":
                continue
            if remaining[rid] > 1:
                remaining[rid] -= 1
                continue
        kept.append({k: v for k, v in r.items() if k != "drop"})
    return kept


def run_policy(prompt: str, model: str, rows: list[dict], batch: int, rawdir: str | None = None) -> tuple[list[dict], dict]:
    """One map-style pass: batches, production user message, production merge."""
    out: list[dict] = []
    stats = {"requests": 0, "seconds": 0.0, "unparsed_rows": 0, "rawdir": rawdir}
    for i in range(0, len(rows), batch):
        part = [dict(r) for r in rows[i : i + batch]]
        user = USER_TEMPLATE.format(rows=json.dumps(part, ensure_ascii=False), extra=MAP_EXTRA)
        t0 = time.perf_counter()
        try:
            text = chat_ollama(model, prompt, user, 120 * len(part) + 200)
        except httpx.HTTPError as e:
            print(f"  ! request failed: {type(e).__name__}", file=sys.stderr)
            out.extend(part)
            stats["requests"] += 1
            stats["unparsed_rows"] += len(part)
            continue
        stats["seconds"] += time.perf_counter() - t0
        stats["requests"] += 1
        parsed = parse_rows(text)
        merged, applied = _merge(part, parsed)
        stats["unparsed_rows"] += applied.count(False)
        if stats.get("rawdir"):
            from pathlib import Path as _P
            rd = _P(stats["rawdir"]); rd.mkdir(exist_ok=True)
            (rd / f"{model.replace(':','_')}_b{i//batch}.txt").write_text(text or "", encoding="utf-8")
            (rd / f"{model.replace(':','_')}_b{i//batch}.in.json").write_text(
                json.dumps(part, ensure_ascii=False, indent=1), encoding="utf-8")
        out.extend(merged)
    return apply_drops(out), stats


def decompose(golden: list[dict], messy: list[dict], cleaned: list[dict]) -> dict:
    """Per-column: problems, fixed, missed, broken. Plus the failing cells by column."""
    messy_by_id = {}
    for r in messy:
        rid = str(r.get("id", "")).strip()
        if rid and rid not in messy_by_id:
            messy_by_id[rid] = r
    clean_by_id = {}
    for r in cleaned:
        rid = str(r.get("id", "")).strip()
        if rid and rid not in clean_by_id:
            clean_by_id[rid] = r

    cols = [c for c in COLUMNS if c != "id"]
    rep = {c: {"problems": 0, "fixed": 0, "missed": [], "broken": []} for c in cols}
    for g in golden:
        m = messy_by_id.get(g["id"], g)
        c = clean_by_id.get(g["id"])
        for col in cols:
            gv, mv = str(g.get(col, "")), str(m.get(col, ""))
            cv = str(c.get(col, "")) if c else "<row gone>"
            if mv != gv:
                rep[col]["problems"] += 1
                if cv == gv:
                    rep[col]["fixed"] += 1
                else:
                    rep[col]["missed"].append((g["id"], mv, cv, gv))
            elif cv != gv:
                rep[col]["broken"].append((g["id"], mv, cv, gv))
    return rep


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--seeds", default="999")
    ap.add_argument("--batch", type=int, default=10)
    ap.add_argument("--rows", type=int, default=50)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--fails", type=int, default=6, help="max failing cells to print per column")
    ap.add_argument("--rawdir", default=None, help="capture raw model outputs per batch here")
    ap.add_argument("--preclean", action="store_true", help="strip junk+dedupe first (production post-drops flow)")
    ap.add_argument("--chain", default=None, help="comma-separated prompts to run in sequence")
    ap.add_argument("--drops", action="store_true", help="measure drops-stage reliability instead of repair")
    args = ap.parse_args()

    prompt = Path(args.prompt).read_text(encoding="utf-8")
    for seed in [int(s) for s in args.seeds.split(",")]:
        golden, messy = generate(seed, args.rows, args.preset)
        print(f"seed {seed}: {len(golden)} golden, {len(messy)} messy rows")
        if args.preclean:
            from policy_oracle import squash, VENDOR_LOOKUP
            rows = [dict(r) for r in messy if str(r.get("id", "")).strip()]
            by_id = {}
            order = []
            for r in rows:
                rid = str(r["id"]).strip()
                if rid not in by_id:
                    order.append(rid)
                by_id.setdefault(rid, []).append(r)
            cleaned_rows = []
            for rid in order:
                copies = by_id[rid]
                copies.sort(key=lambda row: 0 if squash(row.get("vendor", "")).lower() in VENDOR_LOOKUP else 1)
                cleaned_rows.append(copies[0])
            print(f"  precleaned: {len(messy)} -> {len(cleaned_rows)} rows")
            messy = cleaned_rows
        if args.chain:
            prompts = [Path(x.strip()).read_text(encoding="utf-8") for x in args.chain.split(",")]
        if args.drops:
            prompt_text = Path(args.prompt).read_text(encoding="utf-8")
            for model in args.models.split(","):
                out, st = run_policy(prompt_text, model, messy, 100, args.rawdir)
                cleaned = apply_drops(out)
                from collections import Counter
                ids = [str(r.get("id", "")).strip() for r in cleaned]
                counts = Counter(x for x in ids if x)
                dup_kept = sum(c - 1 for c in counts.values() if c > 1)
                junk_kept = sum(1 for x in ids if not x)
                gids = {str(r["id"]) for r in golden}
                lost = sum(1 for r in cleaned if str(r.get("id","")).strip() in gids) 
                present = {str(r.get("id","")).strip() for r in cleaned}
                missing_real = len(gids - present)
                print(f"  drops {model}: dup kept {dup_kept}  junk kept {junk_kept}  real rows lost {missing_real}  [{st['requests']} req, {st['seconds']:.0f}s, {st['unparsed_rows']} unparsed]")
            continue
        for model in args.models.split(","):
            model = model.strip()
            if args.chain:
                rows = [dict(r) for r in messy]
                stats = {"requests": 0, "seconds": 0.0, "unparsed_rows": 0}
                for cp in prompts:
                    rows, st = run_policy(cp, model, rows, args.batch)
                    stats["requests"] += st["requests"]; stats["seconds"] += st["seconds"]; stats["unparsed_rows"] += st["unparsed_rows"]
                cleaned = rows
            else:
                cleaned, stats = run_policy(prompt, model, messy, args.batch, args.rawdir)
            g = grade(golden, messy, cleaned)
            print(
                f"  {model}: net {g.repair_pct}%  fixed {g.fixed}/{g.problems}  broken {g.broken}  "
                f"dups {g.dup_kept}  junk {g.junk_kept}  dropped {g.dropped}  "
                f"[{stats['requests']} req, {stats['seconds']:.0f}s, {stats['unparsed_rows']} unparsed]"
            )
            rep = decompose(golden, messy, cleaned)
            for col, r in rep.items():
                if r["problems"]:
                    rate = r["fixed"] / r["problems"] * 100
                    print(f"    {col}: {rate:.0f}% ({r['fixed']}/{r['problems']})", end="")
                    if r["missed"] or r["broken"]:
                        print()
                        for rid, mv, cv, gv in (r["missed"] + r["broken"])[: args.fails]:
                            kind = "missed" if mv != gv else "broke "
                            print(f"      {kind} {rid}: {mv!r} -> {cv!r} (golden {gv!r})")
                    else:
                        print()


if __name__ == "__main__":
    main()
