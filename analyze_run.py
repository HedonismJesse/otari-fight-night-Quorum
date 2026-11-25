"""Per-cell analysis of a fight run: which defect classes survived.

Reads data/golden.csv, data/messy.csv and a cleaned output from a run dir.
Read-only; never touches fightnight/ or writes into the repo data.

usage: uv run analyze_run.py runs/<dir>            # uses that run's data/
       uv run analyze_run.py runs/<dir> --by-col   # group misses by column
"""
import csv, sys
from pathlib import Path
from collections import Counter

def read(p):
    for enc in ("utf-8", "cp1252"):
        try:
            with open(p, newline="", encoding=enc) as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("csv", b"", 0, 1, str(p))

def main():
    run = Path(sys.argv[1])
    data = run / "data" if (run / "data").exists() else Path("data")
    golden = {r["id"]: r for r in read(data / "golden.csv")}
    messy = read(data / "messy.csv")
    team = read(data / "team.clean.csv")
    stock = read(data / "stock.clean.csv")

    def score(rows):
        """replicate grade: fixed = dirty cell now matches golden; broken = clean cell now differs."""
        fixed = broken = kept_dirty = 0
        misses = []
        for m in messy:
            rid = m["id"]
            t = next((r for r in rows if r["id"] == rid), None)
            g = golden.get(rid)
            if not rid:
                continue
            if g is None:
                continue
            for col in ["date", "vendor", "amount", "category", "note"]:
                mv, gv = m.get(col, ""), g.get(col, "")
                tv = (t or {}).get(col)
                if tv is None:
                    if mv != gv:
                        kept_dirty += 1
                        misses.append((rid, col, mv, gv, "<dropped/lost>"))
                    continue
                if mv != gv:
                    if tv == gv:
                        fixed += 1
                    else:
                        kept_dirty += 1
                        misses.append((rid, col, mv, gv, tv))
                else:
                    if tv != gv:
                        broken += 1
                        misses.append((rid, col, mv, gv, tv + "  <BROKE CLEAN>"))
        return fixed, broken, kept_dirty, misses

    for name, rows in (("team", team), ("stock", stock)):
        fixed, broken, kept, misses = score(rows)
        print(f"{name}: fixed {fixed}  broke-clean {broken}  still-dirty {kept}")
        if name == "team":
            bycol = Counter(m[1] for m in misses)
            print("  misses by column:", dict(bycol))
            for m in misses:
                print(f"    {m[0]} {m[1]:8s} messy={m[2]!r} golden={m[3]!r} got={m[4]!r}")
    # junk/dup accounting
    team_ids = [r["id"] for r in team]
    messy_ids = [r["id"] for r in messy]
    dropped = [i for i in messy_ids if i and i not in team_ids]
    junk_kept = sum(1 for r in team if not r["id"])
    from collections import Counter as C
    dup_kept = sum(n - 1 for n in C(i for i in team_ids if i).values() if n > 1)
    print(f"team: dropped {len(dropped)} real-id rows {dropped[:8]}, junk kept {junk_kept}, dup kept {dup_kept}")

if __name__ == "__main__":
    main()
