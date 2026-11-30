"""Does the month-name example fix llama's 8-Aug-day-01 invention without breaking the shape surface?"""
import json, re, sys, urllib.request

ROWS = [
    {"id": "T0041", "date": "8 Aug 2026", "vendor": "Noodle House", "amount": "22.10", "category": "dining", "note": ""},
    {"id": "T0012", "date": "11/9/26", "vendor": "Metro Transit", "amount": "4.25", "category": "transport", "note": ""},
    {"id": "T1001", "date": "2026-01-04", "vendor": "Whole Harvest Market", "amount": "82.10", "category": "groceries", "note": "x"},
    {"id": "T1002", "date": "January 5, 2026", "vendor": "Cable Depot", "amount": "37.36", "category": "office", "note": ""},
    {"id": "T1003", "date": "23/9/2026", "vendor": "Metro Gas", "amount": "61.20", "category": "utilities", "note": ""},
    {"id": "T1004", "date": "20260314", "vendor": "Taco Lane", "amount": "9.99", "category": "dining", "note": ""},
    {"id": "T1005", "date": "2026.07.21", "vendor": "Fiber Net", "amount": "88.00", "category": "utilities", "note": ""},
]
WANT = {"T0041": "2026-08-08", "T0012": "2026-11-09", "T1001": "2026-01-04", "T1002": "2026-01-05",
        "T1003": "2026-09-23", "T1004": "2026-03-14", "T1005": "2026-07-21"}

def ask(model, system):
    user = ("Rows:\n" + json.dumps(ROWS, ensure_ascii=False)
            + "\n\nReturn the corrected rows as a JSON array of objects with the same keys and every value as a string, changing only \"date\".")
    body = {"model": model, "stream": False,
            "options": {"temperature": 0.1, "num_predict": 120 * len(ROWS) + 200},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["message"]["content"]

out = open('runs/date_patch2.txt', 'w', encoding='utf-8')
def log(*a):
    print(*a, file=out); out.flush()

for label, path in [("patched", "prompts/vote-date-lite.md"), ("variant2", "runs/vote-date-variant2.md")]:
    system = open(path, encoding='utf-8').read().strip()
    for model in ("llama3.1:8b", "qwen2.5:7b"):
        try:
            text = ask(model, system)
        except Exception as e:
            log(f"{label} {model}: ERROR {e}"); continue
        objs = []
        for m in re.finditer(r"\{[^{}]*\}", text or "", re.S):
            try: objs.append(json.loads(m.group()))
            except json.JSONDecodeError: pass
        by_id = {}
        for o in objs:
            rid = str(o.get("id", "")).strip()
            if rid and rid not in by_id: by_id[rid] = o
        score = sum(1 for rid, want in WANT.items() if by_id.get(rid, {}).get("date") == want)
        log(f"{label} {model}: {score}/{len(WANT)}")
        for rid, want in WANT.items():
            got = by_id.get(rid, {}).get("date", "<none>")
            if got != want:
                log(f"   MISS {rid}: {got!r} want {want!r}")
out.close()
print("done")
