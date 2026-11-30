"""Faithful per-seat vendor-ballot measurement: batch-1 calls, the exact live shape.

Surface: every canonical vendor under the corruptor's 4 case decorations,
plus space-mangled variants. One row per call, temp 0.1 - the live ballot shape.
Scores exact-match against the canonical list spelling (what the vote compares).

Usage: uv run python tools/vendor_surface.py [seed]
"""
import json
import random
import sys
import urllib.request
from pathlib import Path

VENDORS = [
    "Whole Harvest Market", "Corner Grocer", "Fresh Fields", "Daily Pantry",
    "Blue Fork Bistro", "Taco Lane", "Noodle House", "Sunrise Diner",
    "Metro Transit", "City Cab Co", "Rapid Rail", "Blue Line Scooters",
    "Northside Power", "Clearwater Utility", "Fiber Net", "Metro Gas",
    "Maple Court Apartments", "Riverside Lofts", "Oak Street Property",
    "Starlight Cinema", "Vinyl Vault", "Game Den", "Riverside Theater",
    "Greenleaf Pharmacy", "Summit Dental", "Wellness Clinic", "Clear Vision Optics",
    "Paper Trail Supply", "Desk Depot", "Print Hub", "Cable Depot",
]
CATS = (["groceries"]*4 + ["dining"]*4 + ["transport"]*4 + ["utilities"]*4
        + ["rent"]*3 + ["entertainment"]*4 + ["health"]*4 + ["office"]*4)


def corrupt_case(text, rng):
    return rng.choice([text.upper(), text.lower(), text.title(), text.swapcase()])


def corrupt_space(text, rng):
    return rng.choice([f"  {text}", f"{text}   ", text.replace(" ", "  "), f"\t{text}"])


def ask(model, system, row):
    user = ("Rows:\n" + json.dumps([row], ensure_ascii=False)
            + "\n\nReturn the corrected rows as a JSON array of objects with the same keys and every value as a string"
            + ', changing only "vendor".')
    body = {"model": model, "stream": False,
            "options": {"temperature": 0.1, "num_predict": 320},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}]}
    req = urllib.request.Request("http://localhost:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    return data["message"]["content"]


def vendor_of(text):
    import re
    for m in re.finditer(r"\{[^{}]*\}", text or "", re.S):
        try:
            o = json.loads(m.group())
        except json.JSONDecodeError:
            continue
        if "vendor" in o:
            return str(o["vendor"])
    return "<none>"


def main():
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
    system = Path("prompts/vote-vendor.md").read_text().strip()
    rows = []
    for i, (v, c) in enumerate(zip(VENDORS, CATS)):
        dec = corrupt_case(v, rng) if i % 3 else corrupt_space(v, rng)
        rows.append({"id": f"T{i+1:04d}", "date": "2026-01-15", "vendor": dec,
                     "amount": "12.00", "category": c, "note": "", "_want": v})
    models = ["qwen2.5:1.5b", "qwen2.5:7b", "qwen2.5:3b", "llama3.1:8b"]
    results = {m: {"exact": 0, "right_vendor_wrong_case": 0, "wrong": 0, "n": 0} for m in models}
    detail = []
    wants = {r["id"]: r.pop("_want") for r in rows}
    # models in the outer loop: ollama keeps each resident, no per-row model swapping
    for m in models:
        for row in rows:
            want = wants[row["id"]]
            try:
                got = vendor_of(ask(m, system, row))
            except Exception as e:
                got = f"<error {e}>"
            r = results[m]
            r["n"] += 1
            if got == want:
                r["exact"] += 1
            elif got.lower().replace(" ", "") == want.lower().replace(" ", ""):
                r["right_vendor_wrong_case"] += 1
                detail.append(f"  case  {m} {row['id']}: {row['vendor']!r} -> {got!r} (want {want!r})")
            else:
                r["wrong"] += 1
                detail.append(f"  WRONG {m} {row['id']}: {row['vendor']!r} -> {got!r} (want {want!r})")
        print(f"{m} done: {r['exact']}/{r['n']}", flush=True)
    print(f"surface: {len(rows)} rows x 4 seats, batch-1 faithful")
    for m, r in results.items():
        print(f"{m:16} exact={r['exact']}/{r['n']}  case-only-off={r['right_vendor_wrong_case']}  wrong={r['wrong']}")
    print("misses:")
    print("\n".join(detail) if detail else "  none")


if __name__ == "__main__":
    main()
