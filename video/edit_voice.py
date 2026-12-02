# Voice-take editor v4 — final architecture.
# Sentence-granular window matching (retakes are sentence-scale) with the
# last-occurrence rule, plus ONE within-span cleanup mechanism: exact repeated
# subsequences collapse to their last occurrence and banned tokens (coughs,
# hesitations) are excised along with the partial phrase they interrupt.
# Output: cutlist json + kept-text QC per voice take.
import json
import re
import sys
from difflib import SequenceMatcher

BANNED = {"cough", "coughs", "uh", "um", "hmm", "ah"}


def norm(tok):
    return re.sub(r"[^a-z0-9]", "", tok.lower())


def load_script(path):
    blocks = json.load(open(path))
    out = []
    for b in sorted(blocks, key=int):
        for si, sent in enumerate(blocks[b]):
            toks = []
            for raw in re.split(r"\s+", sent):
                for piece in re.split(r"[^A-Za-z0-9]+", raw):
                    nt = norm(piece)
                    if nt:
                        toks.append(nt)
            out.append({"block": int(b), "sent": si, "toks": toks, "raw": sent})
    return out


def load_transcript(path):
    words = json.load(open(path))
    return [{"norm": norm(w["w"]), "s": w["s"], "e": w["e"], "raw": w["w"]} for w in words]


def coverage(a, b):
    sm = SequenceMatcher(None, a, b)
    return sum(x.size for x in sm.get_matching_blocks()) / max(1, len(a))


def find_windows(toks, trans, thresh=0.5):
    n = len(toks)
    if not n:
        return []
    tt = [w["norm"] for w in trans]
    cands = []
    for size in range(max(2, int(n * 0.7)), int(n * 1.4) + 2):
        for i in range(0, len(tt) - size + 1):
            win = tt[i:i + size]
            if any(t in BANNED for t in win):
                continue
            cov = coverage(toks, win)
            if cov < 0.7:
                continue
            r = SequenceMatcher(None, toks, win).ratio()
            if r * cov >= thresh * 0.75:
                cands.append((r * cov, i, i + size))
    cands.sort(reverse=True)
    chosen = []
    for sc, a, z in cands:
        if all(z <= ca or a >= cz for _, ca, cz in chosen):
            chosen.append((sc, a, z))
    return sorted(chosen, key=lambda x: x[1])


def pick(sents, trans):
    picks = []
    cursor = 0
    for s in sents:
        wins = find_windows(s["toks"], trans)
        cands = [w for w in wins if w[1] >= cursor] or wins
        if not cands:
            picks.append((s, None))
            continue
        sel = cands[-1]
        picks.append((s, sel))
        cursor = sel[2]
    return picks


def dedupe_span(idxs, trans):
    """Within one sentence's token-index span: drop banned tokens and collapse
    exact repeated subsequences to their LAST occurrence. Returns kept index
    list (ordered subset)."""
    toks = [trans[i]["norm"] for i in idxs]
    n = len(toks)
    drop = set()
    # repeated-subsequence collapse: for each length k (longest first), find
    # immediate-ish repetitions and drop all but the last occurrence
    for k in range(min(8, n // 2), 1, -1):
        i = 0
        while i + 2 * k <= n:
            if any(x in drop for x in range(i, i + k)):
                i += 1
                continue
            seq = toks[i:i + k]
            if not any(seq):
                i += 1
                continue
            # find a repeat of seq within the next k+4 tokens
            for j in range(i + k, min(n - k + 1, i + 2 * k + 4)):
                if toks[j:j + k] == seq and not any(x in drop for x in range(j, j + k)):
                    for x in range(i, i + k):
                        drop.add(x)
                    break
            i += 1
    # banned excision
    for x in range(n):
        if toks[x] in BANNED:
            drop.add(x)
    return [idxs[x] for x in range(n) if x not in drop]


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "radio"
    sents = load_script("video/script_blocks.json")
    trans = load_transcript(f"video/transcript_{name}.json")
    picks = pick(sents, trans)

    # per-sentence cleaned token sequences, then contiguous-span construction
    spans = []
    kept_text = []
    cur = None
    prev_block = None
    unmatched = []
    for s, sel in picks:
        if sel is None:
            unmatched.append(s)
            continue
        sc, a, z = sel
        idxs = list(range(a, z))
        idxs = dedupe_span(idxs, trans)
        if not idxs:
            continue
        kept_text.append(" ".join(trans[i]["raw"] for i in idxs))
        # contiguous sub-runs within this sentence's kept idxs
        runs = []
        run = [idxs[0]]
        for x in idxs[1:]:
            if x - run[-1] <= 2 and trans[x]["s"] - trans[run[-1]]["e"] < 0.9:
                run.append(x)
            else:
                runs.append(run)
                run = [x]
        runs.append(run)
        for run in runs:
            ts, te = trans[run[0]]["s"], trans[run[-1]]["e"]
            if cur is None:
                cur = [ts, te, s["block"]]
            elif s["block"] != prev_block or ts - cur[1] > 0.8:
                spans.append(cur)
                cur = [ts, te, s["block"]]
            else:
                cur[1] = te
            prev_block = s["block"]
    if cur:
        spans.append(cur)

    for s in unmatched:
        print(f"  UNMATCHED b{s['block']}s{s['sent']}: {' '.join(s['toks'])[:60]}")

    out = [{"start": round(max(0.0, x0 - 0.05), 3), "end": round(x1 + 0.10, 3), "block": b}
           for x0, x1, b in spans]
    json.dump(out, open(f"video/cutlist_{name}.json", "w"))
    total = sum(x["end"] - x["start"] for x in out)
    print(f"{name}: {len(out)} spans, ~{total:.0f}s kept, blocks {sorted({x['block'] for x in out})}")
    print("--- KEPT ---")
    print(" | ".join(kept_text))


if __name__ == "__main__":
    main()
