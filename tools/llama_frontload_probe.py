"""llama3.1:8b + frontload prompt, both adversarial files. The pass-3 decider."""
import csv, json, re, time
import httpx
from collections import Counter

FRONTLOAD = """You receive the whole spreadsheet in one batch. Each row begins with an id field.

First read only the id column top to bottom and note every id string that appears more than once. Then reply in one JSON array with two parts, in this order:

PART 1 - the removals, emitted FIRST, before anything else:
- one object {"id": "<id>", "drop": true} for each id string you noted as repeated (one per repeated id, no matter how many copies exist)
- one object {"drop": true} with no id key for each row whose id is empty or missing (junk), one per such row

PART 2 - then one object per row that has an id, in the same order as the input, of the form {"id": "<id>"} - every such row, including the repeated ones. Emit no other keys - never rewrite or copy the data cells; they are already handled elsewhere.

An id seen exactly once is never flagged, no matter how similar its other cells look to another row's. Reply with only the JSON array.

Example: if the id column holds A1, A2, A1, (empty), A3 then the array is:
[{"id": "A1", "drop": true}, {"drop": true}, {"id": "A1"}, {"id": "A2"}, {"id": "A1"}, {"id": "A3"}]"""

out = open('runs/llama_frontload.txt', 'w', encoding='utf-8')
def log(*a):
    print(*a, file=out); out.flush()
for rd, label in [("runs/20261130T210756709976Z", "seed42"), ("runs/20261130T213605523433Z", "seed2026")]:
    rows = list(csv.DictReader(open(rd + '/data/messy.csv', encoding='utf-8', errors='replace')))
    public = [{k: v for k, v in r.items() if k not in ("drop", "flag", "_pos")} for r in rows]
    ids = Counter(r.get("id", "").strip() for r in rows)
    dup_ids = {k for k, n in ids.items() if k and n > 1}
    junk = sum(1 for r in rows if not r.get("id", "").strip())
    user = ("Rows:\n" + json.dumps(public, ensure_ascii=False)
            + '\n\nReturn the corrected rows as a JSON array of objects with the same keys and every value as a string.'
            + ' A junk row or a duplicate that should be removed gets "drop": true.')
    log(f"== {label}: truth {len(dup_ids)} dups + {junk} junk")
    for i in range(3):
        body = {"model": "llama3.1:8b", "stream": False,
                "options": {"temperature": 0.1, "num_predict": 120 * len(rows) + 200},
                "messages": [{"role": "system", "content": FRONTLOAD}, {"role": "user", "content": user}]}
        t0 = time.perf_counter()
        try:
            r = httpx.post("http://localhost:11434/api/chat", json=body, timeout=180)
            data = r.json()
        except Exception as e:
            log(f"  draw{i}: ERROR {e}"); continue
        text = data["message"]["content"]
        objs = []
        for mm in re.finditer(r"\{[^{}]*\}", text or "", re.S):
            try: objs.append(json.loads(mm.group()))
            except json.JSONDecodeError: pass
        flagged = {str(o.get("id","")).strip() for o in objs if o.get("drop") and str(o.get("id","")).strip()}
        blanks = sum(1 for o in objs if o.get("drop") and not str(o.get("id","")).strip())
        which = sorted(flagged & dup_ids)
        log(f"  draw{i}: tok={data.get('eval_count',0)} {time.perf_counter()-t0:.1f}s dup={len(which)}/{len(dup_ids)} {which} junk={min(blanks,junk)}/{junk} fp={len(flagged-dup_ids)} cut={not text.rstrip().endswith(']')}")
out.close()
print("done")
