"""Compare fight cards across the v10 validation sweep (or any run dirs).

Reads each run's fight-card.json and prints the decision table:
net repair, dups/junk kept, garbled rows, per-column rates, answer-key flags.

Usage: uv run python tools/sweep_report.py [run_dir ...]
"""
import json
import re
import sys
from pathlib import Path


def scan_card(card_md: str) -> dict:
    out = {}
    m = re.search(r"net repair (\d+\.?\d*)% vs (\d+\.?\d*)%", card_md)
    if m:
        out["net"], out["stock"] = float(m.group(1)), float(m.group(2))
    m2 = re.search(r"\*\*\+(\d+\.?\d*) points\*\*", card_md)
    out["delta"] = float(m2.group(1)) if m2 else 0.0
    m = re.search(r"Repair rate per column, yours: (.+)", card_md)
    if m:
        out["cols"] = m.group(1).strip()
    for label, key in (("Duplicates kept", "dups"), ("Junk rows kept", "junk"),
                       ("Rows a model lost or garbled", "garbled"), ("Clean cells broken", "broken"),
                       ("Problems fixed", "fixed")):
        m = re.search(re.escape(label) + r"[^\n]*\|[^|]*\|\s*(\d+)(?:\s*/\s*(\d+))?", card_md)
        if m:
            out[key] = m.group(1) + ("/" + m.group(2) if m.group(2) else "")
    m = re.search(r"Answer-key check: (.+)", card_md)
    out["answerkey"] = m.group(1).strip()[:90] if m else "?"
    m = re.search(r"SEED=(\d+)", card_md)
    out["seed"] = m.group(1) if m else "?"
    return out


def main():
    dirs = sys.argv[1:]
    if not dirs:
        # default: today's v10 fights (timestamps after 20261130T2320)
        dirs = sorted(str(p) for p in Path("runs").glob("20261130T232*") if (p / "fight-card.md").exists())
    print(f"{'seed':>6} {'net':>6} {'stock':>6} {'delta':>6} {'fixed':>8} {'broken':>6} {'dups':>5} {'junk':>5} {'garbled':>7}")
    rows = []
    for d in dirs:
        p = Path(d) / "fight-card.md"
        if not p.exists():
            continue
        r = scan_card(p.read_text(encoding="utf-8", errors="replace"))
        rows.append((d, r))
        print(f"{r.get('seed','?'):>6} {r.get('net','?'):>6} {r.get('stock','?'):>6} {r.get('delta','?'):>6} "
              f"{r.get('fixed','?'):>8} {r.get('broken','?'):>6} {r.get('dups','?'):>5} {r.get('junk','?'):>5} {r.get('garbled','?'):>7}")
    for d, r in rows:
        print(f"\n{r.get('seed','?')} cols: {r.get('cols','?')}")
        print(f"  answer-key: {r.get('answerkey','?')}")


if __name__ == "__main__":
    main()
