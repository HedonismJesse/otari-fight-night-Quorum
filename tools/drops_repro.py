"""Reproduce drops-stage emission failure and measure the sparse-emission fix.

Sends the exact referee-shaped call (system prompt + 'Rows:' user message) to
qwen2.5:7b direct on Ollama, N draws per prompt variant, over real messy files.
Scores each draw against plain-code ground truth: ids appearing more than once,
plus empty-id junk rows.

Usage: uv run python tools/drops_repro.py [run_dir ...]
"""
import csv
import json
import sys
import time
from collections import Counter
from pathlib import Path

import httpx

OLLAMA = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:7b"
DRAWS = 5

CURRENT = Path("prompts/drops-covered.md").read_text().strip()

SPARSE = """You receive the whole spreadsheet in one batch. Each row begins with an id field.

Read only the id column, top to bottom. Your job is removal, and removal only - the data cells are already handled elsewhere.

Reply with a JSON array containing ONLY the rows to remove, nothing else:

- for every id string that appears MORE THAN ONCE in the id column: one single object {"id": "<id>", "drop": true} - one object per repeated id, no matter how many copies of it exist
- for every row whose id is empty or missing (junk): one object {"drop": true} with no id key, one per such row

Never emit an object for a row that should stay. Never copy or rewrite the data cells. If every id appears exactly once and no row has an empty id, reply with [].

Example: if the id column holds T0001, T0002, T0001, (empty), T0003 then the correct reply is exactly:
[{"id": "T0001", "drop": true}, {"drop": true}]"""


def ground_truth(rows):
    ids = Counter(r.get("id", "").strip() for r in rows)
    dup_ids = {k for k, n in ids.items() if k and n > 1}
    junk = sum(1 for r in rows if not r.get("id", "").strip())
    return dup_ids, junk


def objects_of(text):
    """Every complete flat JSON object in the reply, tolerant of a cut-off tail."""
    import re
    out = []
    for m in re.finditer(r"\{[^{}]*\}", text or "", re.S):
        try:
            out.append(json.loads(m.group()))
        except json.JSONDecodeError:
            pass
    return out


def score(objs, dup_ids, junk):
    flagged_ids = {str(o.get("id", "")).strip() for o in objs if o.get("drop") and str(o.get("id", "")).strip()}
    blank_drops = sum(1 for o in objs if o.get("drop") and not str(o.get("id", "")).strip())
    caught = flagged_ids & dup_ids
    false = flagged_ids - dup_ids
    return {
        "dup_recall": f"{len(caught)}/{len(dup_ids)}",
        "junk_caught": f"{min(blank_drops, junk)}/{junk}",
        "false_positives": sorted(false),
        "objects": len(objs),
    }


def draw(system, user, num_predict):
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "stream": False,
        "options": {"temperature": 0.1, "num_predict": num_predict},
    }
    t0 = time.perf_counter()
    r = httpx.post(OLLAMA, json=body, timeout=180)
    r.raise_for_status()
    data = r.json()
    return data["message"]["content"], time.perf_counter() - t0, data.get("eval_count", 0)


def main():
    run_dirs = sys.argv[1:] or ["runs/20261130T210756709976Z"]  # seed42: the killer file
    out = open("runs/drops_repro.txt", "w", encoding="utf-8")
    def log(*a):
        print(*a)
        print(*a, file=out)
        out.flush()
    for rd in run_dirs:
        rows = list(csv.DictReader(open(Path(rd) / "data" / "messy.csv", encoding="utf-8", errors="replace")))
        public = [{k: v for k, v in r.items() if k not in ("drop", "flag", "_pos")} for r in rows]
        dup_ids, junk = ground_truth(rows)
        log(f"== {rd}: {len(rows)} rows, truth = {len(dup_ids)} dup ids + {junk} junk")
        user = ("Rows:\n" + json.dumps(public, ensure_ascii=False)
                + '\n\nReturn the corrected rows as a JSON array of objects with the same keys and every value as a string.'
                + ' A junk row or a duplicate that should be removed gets "drop": true.')
        for name, system in [("current", CURRENT), ("sparse", SPARSE)]:
            log(f"  -- prompt: {name}")
            for i in range(DRAWS):
                try:
                    text, secs, ntok = draw(system, user, 120 * len(rows) + 200)
                except Exception as e:
                    log(f"    draw{i}: ERROR {e}")
                    continue
                objs = objects_of(text)
                s = score(objs, dup_ids, junk)
                tail = "..." if not text.rstrip().endswith("]") else ""
                log(f"    draw{i}: tok={ntok} {secs:.1f}s dup_recall={s['dup_recall']} junk={s['junk_caught']} fp={s['false_positives']} objs={s['objects']} cut={bool(tail)}")
    out.close()
    print("wrote runs/drops_repro.txt")


if __name__ == "__main__":
    main()
