"""Per-seat cell repro: run one ballot's exact call shape per model on crafted
adversarial rows, report each seat's answer per row.

Usage: uv run python tools/cell_repro.py <prompt-file> <column> <models-csv> [draws]
"""
import json
import sys
import urllib.request
from pathlib import Path

# adversarial cells named from the seed42/12345/2026 sweep cards
ROWS = [
    # T0021 seed42: uppercased diner misread as SUMMIT DENTAL (wrong vendor, wrong case)
    {"id": "T0021", "date": "2026-03-05", "vendor": "SUNRISE DINER",
     "amount": "41.75", "category": "Food & Dining", "note": ""},
    # T0011 seed42: lowercased lofts -> Maple Court Apartments
    {"id": "T0011", "date": "2026-02-02", "vendor": "riverside lofts",
     "amount": "1450.00", "category": "Rent", "note": "monthly"},
    # seed12345: swapcase-mangled lofts misread entirely
    {"id": "T0008", "date": "2026-04-11", "vendor": "rIVERSIDE lOFTS",
     "amount": "$1,275.00", "category": "RENT", "note": ""},
    # controls - clean rows must come back unchanged
    {"id": "T1001", "date": "2026-01-04", "vendor": "Whole Harvest Market",
     "amount": "82.10", "category": "groceries", "note": "weekly shop"},
    {"id": "T1002", "date": "2026-05-21", "vendor": "Cable Depot",
     "amount": "37.36", "category": "office", "note": ""},
]

DATE_ROWS = [
    # T0012 seed42: 2-digit-year slash misread day-first (should be 2026-11-09)
    {"id": "T0012", "date": "11/9/26", "vendor": "Metro Transit",
     "amount": "4.25", "category": "transport", "note": ""},
    # T0041 seed42: day-name format read as day=01 (should be 2026-08-08)
    {"id": "T0041", "date": "8 Aug 2026", "vendor": "Noodle House",
     "amount": "22.10", "category": "dining", "note": ""},
    # controls
    {"id": "T1001", "date": "2026-01-04", "vendor": "Whole Harvest Market",
     "amount": "82.10", "category": "groceries", "note": "weekly shop"},
    {"id": "T1002", "date": "January 5, 2026", "vendor": "Cable Depot",
     "amount": "37.36", "category": "office", "note": ""},
    {"id": "T1003", "date": "23/9/2026", "vendor": "Metro Gas",
     "amount": "61.20", "category": "utilities", "note": ""},
]

NOTE_ROWS = [
    # T0026 seed42: clean note emptied by the pipeline
    {"id": "T0026", "date": "2026-07-14", "vendor": "City Cab Co",
     "amount": "18.90", "category": "transport", "note": "shared with roommate"},
    # quoted note (corruptor wraps in smart quotes - must strip back to bare)
    {"id": "T1001", "date": "2026-01-04", "vendor": "Whole Harvest Market",
     "amount": "82.10", "category": "groceries", "note": "“receipt attached”"},
    # double-space-mangled note
    {"id": "T1002", "date": "2026-05-21", "vendor": "Cable Depot",
     "amount": "37.36", "category": "office", "note": "paid  by  card"},
    # empty note - must stay empty (legit blank, golden has 30% empty)
    {"id": "T1003", "date": "2026-03-03", "vendor": "Metro Gas",
     "amount": "61.20", "category": "utilities", "note": ""},
]


def ask(model, system, rows, column):
    user = ("Rows:\n" + json.dumps(rows, ensure_ascii=False)
            + "\n\nReturn the corrected rows as a JSON array of objects with the same keys and every value as a string"
            + f', changing only "{column}".')
    body = {"model": model, "stream": False,
            "options": {"temperature": 0.1, "num_predict": 120 * len(rows) + 200},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}]}
    req = urllib.request.Request("http://localhost:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    return data["message"]["content"]


def objects_of(text):
    import re
    out = []
    for m in re.finditer(r"\{[^{}]*\}", text or "", re.S):
        try:
            out.append(json.loads(m.group()))
        except json.JSONDecodeError:
            pass
    return out


def main():
    prompt_file, column, models_csv = sys.argv[1], sys.argv[2], sys.argv[3]
    draws = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    system = Path(prompt_file).read_text().strip()
    rows = {"vendor": ROWS, "date": DATE_ROWS, "note": NOTE_ROWS}.get(column, ROWS)
    for model in models_csv.split(","):
        print(f"-- {model}")
        for d in range(draws):
            try:
                text = ask(model, system, rows, column)
            except Exception as e:
                print(f"  draw{d}: ERROR {e}")
                continue
            objs = objects_of(text)
            by_id = {}
            for o in objs:
                rid = str(o.get("id", "")).strip()
                if rid and rid not in by_id:
                    by_id[rid] = o
            for r in rows:
                rid = r["id"]
                got = by_id.get(rid, {}).get(column, "<none>")
                marker = "  " if got == r[column] else "**"
                print(f"  draw{d} {marker} {rid}: {r[column]!r} -> {got!r}")


if __name__ == "__main__":
    main()
