"""Pure-Python reference implementation of the repair policy.

The oracle is the hardening loop's measuring stick: if oracle output matches golden, the
policy is complete for that seed — every model miss is then definitively an execution error,
not a policy gap. If the oracle itself misses, the policy has a hole worth closing.

The oracle can never ship in a team (the referee runs no entrant code) — it exists to measure.

Usage:
    uv run python tools/policy_oracle.py --seeds 999,31337,777,42
"""

from __future__ import annotations

import argparse
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fightnight.corrupt import COLUMNS, corrupt, make_golden
from fightnight.grade import grade

MONTHS = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
MONTHS_LONG = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])}

VENDOR_CATEGORY = {
    "Whole Harvest Market": "groceries", "Corner Grocer": "groceries", "Fresh Fields": "groceries", "Daily Pantry": "groceries",
    "Blue Fork Bistro": "dining", "Taco Lane": "dining", "Noodle House": "dining", "Sunrise Diner": "dining",
    "Metro Transit": "transport", "City Cab Co": "transport", "Rapid Rail": "transport", "Blue Line Scooters": "transport",
    "Northside Power": "utilities", "Clearwater Utility": "utilities", "Fiber Net": "utilities", "Metro Gas": "utilities",
    "Maple Court Apartments": "rent", "Riverside Lofts": "rent", "Oak Street Property": "rent",
    "Starlight Cinema": "entertainment", "Vinyl Vault": "entertainment", "Game Den": "entertainment", "Riverside Theater": "entertainment",
    "Greenleaf Pharmacy": "health", "Summit Dental": "health", "Wellness Clinic": "health", "Clear Vision Optics": "health",
    "Paper Trail Supply": "office", "Desk Depot": "office", "Print Hub": "office", "Cable Depot": "office",
}

SYNONYMS = {
    "groceries": ["Groceries", "GROCERY", "food shopping", "supermarket"],
    "dining": ["Dining", "restaurants", "Food & Dining", "eating out"],
    "transport": ["Transport", "transportation", "Travel", "commute"],
    "utilities": ["Utilities", "bills", "UTILITY", "power/water"],
    "rent": ["Rent", "housing", "RENT", "apartment"],
    "entertainment": ["Entertainment", "fun", "leisure", "Movies & Music"],
    "health": ["Health", "medical", "Healthcare", "pharmacy"],
    "office": ["Office", "office supplies", "work", "Supplies"],
}
SYN_LOOKUP = {}
for canon, syns in SYNONYMS.items():
    for s in syns:
        SYN_LOOKUP[s.lower()] = canon
    SYN_LOOKUP[canon.lower()] = canon

VENDOR_LOOKUP = {v.lower(): v for v in VENDOR_CATEGORY}
NOTES = {"monthly", "reimbursable", "shared with roommate", "receipt attached", "paid by card", "auto-pay", "gift"}


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def fix_date(cell: str) -> str:
    cell = squash(cell)
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", cell)
    if m:
        return cell  # already canonical
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", cell)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), m.group(3)
        mo, d = (b, a) if a > 12 else (a, b)
        return f"{y}-{mo:02d}-{d:02d}"
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2})", cell)
    if m:
        mo, d = int(m.group(1)), int(m.group(2))
        return f"20{m.group(3)}-{mo:02d}-{d:02d}"
    m = re.fullmatch(r"(\d{4})\.(\d{1,2})\.(\d{1,2})", cell)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = re.fullmatch(r"(\d{1,2}) ([A-Z][a-z]{2}) (\d{4})", cell)
    if m:
        return f"{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}"
    m = re.fullmatch(r"([A-Z][a-z]+) (\d{1,2}), (\d{4})", cell)
    if m:
        return f"{m.group(3)}-{MONTHS_LONG[m.group(1)]:02d}-{int(m.group(2)):02d}"
    m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})", cell)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return cell  # unknown shape: pass through


def fix_amount(cell: str) -> str:
    digits = re.sub(r"[^0-9.]", "", cell)
    if "." in digits:
        whole, _, frac = digits.partition(".")
        frac = frac[:2].ljust(2, "0")
    else:
        whole, frac = digits, "00"
    return f"{whole or '0'}.{frac}"


def fix_vendor(cell: str) -> str:
    return VENDOR_LOOKUP.get(squash(cell).lower(), squash(cell))


def fix_category(cell: str, vendor: str) -> str:
    squashed = squash(cell)
    if not squashed:
        return VENDOR_CATEGORY.get(vendor, "")
    return SYN_LOOKUP.get(squashed.lower(), squashed)


def fix_note(cell: str) -> str:
    note = squash(cell)
    if note.startswith("“") and note.endswith("”"):
        note = squash(note[1:-1])
    return note


def repair_row(row: dict) -> dict:
    r = dict(row)
    # de-swap first: digits in category is the mechanical tell
    if re.search(r"\d", r.get("category", "")):
        r["amount"], r["category"] = r["category"], r["amount"]
    r["vendor"] = fix_vendor(r.get("vendor", ""))
    r["date"] = fix_date(r.get("date", ""))
    if re.search(r"[0-9]", r.get("amount", "")):
        r["amount"] = fix_amount(r["amount"])
    r["category"] = fix_category(r.get("category", ""), r["vendor"])
    r["note"] = fix_note(r.get("note", ""))
    return r


def repair_file(messy: list[dict]) -> list[dict]:
    """Full policy: drop empty ids, dedupe keeping the cleanest copy, repair every cell."""
    rows = [dict(r) for r in messy if str(r.get("id", "")).strip()]
    # dedupe: keep the copy whose vendor needs the least correction
    by_id: dict[str, list[dict]] = {}
    for r in rows:
        by_id.setdefault(str(r["id"]).strip(), []).append(r)
    kept = []
    for rid, copies in by_id.items():
        def score(row: dict) -> int:
            return 0 if squash(row.get("vendor", "")).lower() in VENDOR_LOOKUP else 1
        copies.sort(key=score)
        kept.append(copies[0])
    order = {str(r["id"]).strip(): i for i, r in enumerate(rows)}
    kept.sort(key=lambda r: order[str(r["id"]).strip()])
    return [repair_row(r) for r in kept]


def generate(seed: int, rows: int = 50, preset: str = "medium"):
    golden = make_golden(rows, random.Random(seed))
    messy = corrupt(golden, random.Random(seed + 1), preset)
    return golden, messy


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="999")
    ap.add_argument("--rows", type=int, default=50)
    ap.add_argument("--preset", default="medium")
    args = ap.parse_args()
    for seed in [int(s) for s in args.seeds.split(",")]:
        golden, messy = generate(seed, args.rows, args.preset)
        cleaned = repair_file(messy)
        g = grade(golden, messy, cleaned)
        misses = []
        messy_first = {}
        for r in messy:
            rid = str(r.get("id", "")).strip()
            if rid and rid not in messy_first:
                messy_first[rid] = r
        clean_by_id = {str(r["id"]).strip(): r for r in cleaned}
        for gr in golden:
            c = clean_by_id.get(gr["id"])
            if not c:
                misses.append((gr["id"], "<row missing>", "", ""))
                continue
            for col in [x for x in COLUMNS if x != "id"]:
                if str(c.get(col, "")) != gr[col]:
                    mv = messy_first.get(gr["id"], {}).get(col, "")
                    misses.append((gr["id"], col, mv, gr[col], str(c.get(col, ""))))
        print(f"seed {seed}: oracle net {g.repair_pct}%  fixed {g.fixed}/{g.problems}  broken {g.broken}  dups {g.dup_kept} junk {g.junk_kept}")
        for miss in misses[:8]:
            print(f"   {miss}")


if __name__ == "__main__":
    main()
