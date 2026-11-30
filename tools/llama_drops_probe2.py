import csv, json, re, time
import httpx
from collections import Counter

PROMPT = open('prompts/drops-covered.md', encoding='utf-8').read().strip()
out = open('runs/llama_drops2.txt', 'w', encoding='utf-8')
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
                "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": user}]}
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
        log(f"  draw{i}: tok={data.get('eval_count',0)} {time.perf_counter()-t0:.1f}s dup={len(flagged & dup_ids)}/{len(dup_ids)} junk={min(blanks,junk)}/{junk} fp={len(flagged-dup_ids)} objs={len(objs)} cut={not text.rstrip().endswith(']')}")
out.close()
print("done")
