# provenance: author=devin-agent; created=2026-11-30; source=ad-hoc repro used during fight iteration;
# purpose=reproduce the swap-stage call per model on crafted rows, direct to Ollama;
# intent=tooling
"""Test the swap-stage prompt: one batch of rows, only digit-in-category rows
must come back swapped; every other row must be copied verbatim.

Usage: python tools/swap_repro.py [--models m1,m2]
Same call shape as pipeline.ask for a map stage, temp 0.1.
"""
import argparse
import json
import sys
import urllib.request

ROWS = [
    # the v8 residual, verbatim: swapped amount<->category
    {"id": "T0017", "date": "2026-06-17", "vendor": "Cable Depot",
     "amount": "office supplies", "category": "37.36 USD",
     "note": "shared with roommate"},
    # legit rows - must NOT be swapped
    {"id": "T1001", "date": "2026-01-04", "vendor": "Whole Harvest Market",
     "amount": "82.10", "category": "groceries", "note": "weekly shop"},
    {"id": "T1002", "date": "2026-02-14", "vendor": "Starlight Cinema",
     "amount": "18.50", "category": "entertainment", "note": "-"},
    # swap with currency symbol + case-mangled word
    {"id": "T1003", "date": "2026-03-03", "vendor": "Clearwater Utility",
     "amount": "uTILITY", "category": "$61.20", "note": "march bill"},
    # blank category - no digits, must NOT swap
    {"id": "T1004", "date": "2026-04-09", "vendor": "Metro Transit",
     "amount": "4.25", "category": "", "note": "-"},
    # swap where amount cell held a synonym
    {"id": "T1005", "date": "2026-05-21", "vendor": "Blue Fork Bistro",
     "amount": "restaurants", "category": "12.40 USD", "note": "lunch"},
]

# (amount, category) expected after the stage: swapped rows flip, others copy
WANT = {
    "T0017": ("37.36 USD", "office supplies"),
    "T1001": ("82.10", "groceries"),
    "T1002": ("18.50", "entertainment"),
    "T1003": ("$61.20", "uTILITY"),
    "T1004": ("4.25", ""),
    "T1005": ("12.40 USD", "restaurants"),
}


def ask(model: str, system: str, rows: list[dict]) -> str:
    user = ("Rows:\n" + json.dumps(rows, ensure_ascii=False) +
            "\n\nReturn the corrected rows as a JSON array of objects with the "
            'same keys and every value as a string. A junk row or a duplicate '
            'that should be removed gets "drop": true.')
    body = {"model": model, "stream": False,
            "options": {"temperature": 0.1, "num_predict": 400 * len(rows)},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}]}
    req = urllib.request.Request("http://localhost:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())["message"]["content"]
    except Exception as e:
        return f"<error {type(e).__name__}: {e}>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="qwen2.5:7b,llama3.1:8b,qwen2.5:3b")
    ap.add_argument("--prompt", default="prompts/swap-covered.md")
    args = ap.parse_args()
    system = open(args.prompt, encoding="utf-8").read().strip()
    for model in args.models.split(","):
        content = ask(model, system, ROWS)
        try:
            start = content.index("[")
            arr = json.loads(content[start:content.rindex("]") + 1])
            by_id = {str(a.get("id", "")): a for a in arr}
        except Exception:
            print(f"XX {model:>18} unparsed: {content[:120]!r}", flush=True)
            continue
        for rid, (want_amt, want_cat) in WANT.items():
            a = by_id.get(rid)
            if a is None:
                print(f"XX {model:>18} {rid}: row missing", flush=True)
                continue
            got = (str(a.get("amount", "")), str(a.get("category", "")))
            extra = [k for k in a if k not in ("id", "amount", "category")]
            mark = "OK" if got == (want_amt, want_cat) else "XX"
            tail = f"  +keys:{extra}" if extra else ""
            print(f"{mark} {model:>18} {rid}: got amount={got[0]!r} category={got[1]!r}{tail}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
