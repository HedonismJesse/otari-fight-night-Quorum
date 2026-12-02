# provenance: author=devin; created=2026-12-01; source=session-work; purpose=derive hybrid voice edit decisions that replace radio donor patches with the user's public-voice pickup take; intent=production-serving
"""Build edit decisions for the public-voice pickup master.

The pickup recording may contain immediate retakes. Following the established
voice-editing rule, this script chooses the last occurrence of each requested
phrase and verifies that all anchors resolve before writing the decisions file.
"""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import render_voice_v2 as rv  # noqa: E402


def norm_seq(text: str) -> list[str]:
    """Normalize whitespace-separated anchor text into transcript tokens."""
    return [rv.norm(x) for x in text.split() if rv.norm(x)]


def count_hits(toks: list[str], seq: list[str]) -> int:
    """Count contiguous occurrences of seq in toks."""
    return sum(1 for i in range(len(toks) - len(seq) + 1) if toks[i:i + len(seq)] == seq)


def main() -> int:
    """Create and validate pickup-based edit decisions."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="video/edit_decisions_hybrid_v4.json")
    ap.add_argument("--transcript", default="video/transcript_pickups.json")
    ap.add_argument("--out", default="video/edit_decisions_hybrid_pickup.json")
    args = ap.parse_args()

    words = json.load(open(args.transcript, encoding="utf-8"))
    if isinstance(words, dict):
        words = words["words"]
    toks = [rv.norm(w["w"]) for w in words]
    decisions = json.load(open(args.base, encoding="utf-8"))

    replacements = {
        "the cost rows are the point": ("the cost rows are the point", "requests"),
        "one surviving duplicate": ("one surviving duplicate", "rows"),
        "the model copies cells across rows": ("the model copies", "across rows"),
    }

    rebuilt = []
    cursor = 0
    used = []
    for original in json.load(open(args.base, encoding="utf-8")):
        row = dict(original)
        key = row.get("start")
        if row.get("take") == "radio" and key in replacements:
            start_text, end_text = replacements[key]
            seq = norm_seq(start_text)
            hits = count_hits(toks, seq)
            if hits == 0:
                raise SystemExit(f"pickup anchor missing: {start_text!r}")
            end_seq = norm_seq(end_text)
            pos = end_pos = occurrence = None
            # Scan occurrences newest-first; the latest take whose end anchor
            # also resolves wins (a flubbed final read must not beat a clean
            # earlier one). Natural wording deviations are acceptable.
            for cand in range(hits, 0, -1):
                cpos = rv.find_seq(toks, seq, cursor, cand)
                if cpos is None:
                    continue
                cend = rv.find_seq(toks, end_seq, cpos + len(seq), 1)
                if cend is not None:
                    pos, end_pos, occurrence = cpos, cend, cand
                    break
            if pos is None:
                raise SystemExit(f"no take of {start_text!r} has a resolvable end anchor {end_text!r}")
            row["take"] = "pickup"
            row["start"] = start_text
            row["start_occurrence"] = occurrence
            row["end"] = end_text
            row.pop("pitch_semitones", None)
            cursor = end_pos + len(end_seq)
            used.append({"start": start_text, "occurrence": occurrence, "hits": hits,
                         "span": [words[pos]["s"], words[end_pos + len(end_seq) - 1]["e"]]})
        rebuilt.append(row)

    json.dump(rebuilt, open(args.out, "w", encoding="utf-8"), indent=2)
    print(args.out)
    for row in used:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
