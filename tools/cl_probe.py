"""Controlled-language probe: minimal-skeleton vs verbose vendor prompt.

Same 31-vendor decorated surface, same batch-1 faithful call shape, per seat.
Question: does compact uniform instruction hold exact-rate accuracy?
If yes: the prompt-metalanguage can compress toward the CL floor.
If no: the prose is load-bearing - also evidence.
"""
import json
import random
import urllib.request
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent))
from vendor_surface import VENDORS, CATS, corrupt_case, corrupt_space, vendor_of

SKELETON = """Task: fix the vendor cell. Objects {"id", "vendor"} only, no other keys.

Valid vendors (exact spelling):
Whole Harvest Market, Corner Grocer, Fresh Fields, Daily Pantry, Blue Fork Bistro, Taco Lane, Noodle House, Sunrise Diner, Metro Transit, City Cab Co, Rapid Rail, Blue Line Scooters, Northside Power, Clearwater Utility, Fiber Net, Metro Gas, Maple Court Apartments, Riverside Lofts, Oak Street Property, Starlight Cinema, Vinyl Vault, Game Den, Riverside Theater, Greenleaf Pharmacy, Summit Dental, Wellness Clinic, Clear Vision Optics, Paper Trail Supply, Desk Depot, Print Hub, Cable Depot

Rule: the cell is one list name with noise (wrong case, extra spaces). Answer = the list name, exact spelling. Not a vendor or unsure = copy the cell unchanged.
Output: JSON array only."""

VERBOSE = Path("prompts/vote-vendor.md").read_text().strip()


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
    return data["message"]["content"], data.get("prompt_eval_count", 0)


def main():
    rng = random.Random(7)  # same seed as the surface run: identical cells
    rows = []
    for i, (v, c) in enumerate(zip(VENDORS, CATS)):
        dec = corrupt_case(v, rng) if i % 3 else corrupt_space(v, rng)
        rows.append({"id": f"T{i+1:04d}", "date": "2026-01-15", "vendor": dec,
                     "amount": "12.00", "category": c, "note": "", "_want": v})
    out = open("runs/cl_probe.txt", "w", encoding="utf-8")

    def log(*a):
        print(*a, file=out)
        out.flush()

    log(f"prompt chars: verbose={len(VERBOSE)} skeleton={len(SKELETON)}")
    for model in ("llama3.1:8b", "qwen2.5:7b", "qwen2.5:3b", "qwen2.5:1.5b", "qwen2.5:0.5b"):
        for label, system in (("verbose", VERBOSE), ("skeleton", SKELETON)):
            exact = wrong = none = 0
            misses = []
            for row in rows:
                want = row["_want"]
                r = {k: v for k, v in row.items() if k != "_want"}
                try:
                    text, _ = ask(model, system, r)
                    got = vendor_of(text)
                except Exception:
                    got = "<error>"
                if got == want:
                    exact += 1
                elif got.startswith("<"):
                    none += 1
                else:
                    wrong += 1
                    misses.append(f"{row['id']}:{row['vendor'][:18]!r}->{got[:20]!r}")
            log(f"{model:16} {label:8} exact={exact}/31 wrong={wrong} none={none}  {' '.join(misses[:4])}")
    out.close()


if __name__ == "__main__":
    main()
