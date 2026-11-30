# provenance: author=devin-agent; created=2026-11-30; source=ad-hoc repro used during fight iteration;
# purpose=reproduce one vote-stage ballot per model on adversarial cells, direct to Ollama;
# intent=tooling
"""Reproduce a vote ballot on chosen cells for chosen models.

Usage: python tools/ballot_repro.py [--models m1,m2] [--prompt prompts/vote-date-lite.md]
Same call shape as pipeline.ask: system prompt + "Rows:\n" + JSON + suffix, temp 0.1.
"""
import argparse
import json
import sys
import urllib.request

CELLS = {
    "T0022-ambig": {"id": "T0022", "date": "01/07/2026", "vendor": "Anchor Cafe",
                    "amount": "22.62", "category": "restaurants", "note": "-"},
    "T0020-slip": {"id": "T0020", "date": "23/9/2026", "vendor": "Starlight Cinema",
                   "amount": "41.00", "category": "entertainment", "note": "-"},
}
WANT = {"T0022-ambig": "2026-01-07", "T0020-slip": "2026-09-23"}

# regression surface: other shapes a swapped seat must not break
EXTRA_CELLS = {
    "digits8": {"id": "T9001", "date": "20260315", "vendor": "x", "amount": "1.00",
                "category": "other", "note": "-"},
    "iso-copy": {"id": "T9002", "date": "2026-03-11", "vendor": "x", "amount": "1.00",
                 "category": "other", "note": "-"},
    "monthname": {"id": "T9003", "date": "March 5 2026", "vendor": "x", "amount": "1.00",
                  "category": "other", "note": "-"},
    "notadate": {"id": "T9004", "date": "n/a", "vendor": "x", "amount": "1.00",
                 "category": "other", "note": "-"},
    "dots": {"id": "T9005", "date": "15.03.2026", "vendor": "x", "amount": "1.00",
             "category": "other", "note": "-"},
}
EXTRA_WANT = {"digits8": "2026-03-15", "iso-copy": "2026-03-11",
              "monthname": "2026-03-05", "notadate": "n/a", "dots": "2026-03-15"}

def ask(model: str, system: str, row: dict, column: str) -> str:
    user = ("Rows:\n" + json.dumps([row], ensure_ascii=False) +
            "\n\nReturn the corrected rows as a JSON array of objects with the same keys "
            f"and every value as a string, changing only \"{column}\".")
    body = {"model": model, "stream": False,
            "options": {"temperature": 0.1, "num_predict": 400},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}]}
    req = urllib.request.Request("http://localhost:11434/api/chat",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            content = json.loads(r.read())["message"]["content"]
    except Exception as e:
        return f"<error {type(e).__name__}: {e}>"
    try:
        start = content.index("[")
        arr = json.loads(content[start:content.rindex("]") + 1])
        return str(arr[0].get(column, ""))
    except Exception:
        return f"<unparsed: {content[:80]!r}>"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="llama3.2:1b,llama3.1:8b,smollm2:135m,qwen2.5:0.5b")
    ap.add_argument("--prompt", default="prompts/vote-date-lite.md")
    ap.add_argument("--column", default="date")
    ap.add_argument("--extra", action="store_true", help="include the shape-regression cells")
    args = ap.parse_args()
    system = open(args.prompt, encoding="utf-8").read().strip()
    cells, want = dict(CELLS), dict(WANT)
    if args.extra:
        cells.update(EXTRA_CELLS)
        want.update(EXTRA_WANT)
    for model in args.models.split(","):
        for cell in cells:
            got = ask(model, system, cells[cell], args.column)
            mark = "OK" if got == want[cell] else "XX"
            print(f"{mark} {model:>18} {cell:<12} want {want[cell]}  got {got}", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
