# Voice render: editorial decisions written as text anchors, resolved to
# exact word timestamps, then ffmpeg-cut and concatenated. Decisions per take
# are in edit_decisions_<name>.json: a list of
#   {"block": n, "start": "first words", "end": "last words"}
# where anchors are the first/last few words of the kept passage, resolved in
# order through the transcript. Silence is inserted at block boundaries.
import json
import re
import subprocess
import sys

def norm(tok):
    return re.sub(r"[^a-z0-9]", "", tok.lower())


def resolve(decisions, words):
    """Walk decisions in order; for each, find start-anchor then end-anchor
    at monotone positions. Anchors are normalized word sequences matched
    exactly at consecutive transcript positions (skipping non-alpha noise)."""
    toks = [norm(w["w"]) for w in words]
    spans = []
    cur = 0
    for d in decisions:
        sa = [norm(x) for x in d["start"].split() if norm(x)]
        ea = [norm(x) for x in d["end"].split() if norm(x)]
        # find start anchor
        si = find_seq(toks, sa, cur, d.get("start_occurrence", 1))
        if si is None:
            print(f"  START anchor not found: {d['start']!r} (block {d['block']})")
            return None
        ei = find_seq(toks, ea, si, d.get("end_occurrence", 1))
        if ei is None:
            print(f"  END anchor not found: {d['end']!r} after {si} (block {d['block']})")
            return None
        start_t = words[si]["s"]
        end_t = words[ei + len(ea) - 1]["e"]
        spans.append({"start": start_t, "end": end_t, "block": d["block"],
                      "text": " ".join(w["w"] for w in words[si:ei + len(ea)])})
        cur = ei + len(ea)
    return spans


def find_seq(toks, seq, frm, occurrence=1):
    n = len(seq)
    hits = 0
    for i in range(frm, len(toks) - n + 1):
        if toks[i:i + n] == seq:
            hits += 1
            if hits == occurrence:
                return i
    return None


def render(name, src_path):
    decisions = json.load(open(f"video/edit_decisions_{name}.json"))
    words = json.load(open(f"video/transcript_{name}.json"))
    spans = resolve(decisions, words)
    if spans is None:
        sys.exit(1)
    print(f"{name}: {len(spans)} passages resolved")
    for sp in spans:
        print(f"  [{sp['start']:6.1f}-{sp['end']:6.1f}] b{sp['block']} {sp['text'][:72]}")

    # build ffmpeg filter: trim each span, insert silence at block changes
    parts = []
    labels = []
    for i, sp in enumerate(spans):
        pad_s = max(0.0, sp["start"] - 0.06)
        pad_e = sp["end"] + 0.12
        parts.append(f"[0:a]atrim=start={pad_s:.3f}:end={pad_e:.3f},asetpts=PTS-STARTPTS[s{i}]")
        labels.append(f"[s{i}]")
        if i + 1 < len(spans) and spans[i + 1]["block"] != sp["block"]:
            parts.append(f"anullsrc=r=44100:cl=mono[sil{i}]")
            parts.append(f"[sil{i}]atrim=duration=0.55[slt{i}]")
            labels.append(f"[slt{i}]")
    concat = "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[outa]"
    filt = ";".join(parts) + ";" + concat
    out = f"video/voice_{name}.wav"
    cmd = ["ffmpeg", "-y", "-i", src_path, "-filter_complex", filt,
           "-map", "[outa]", "-ar", "44100", "-ac", "1", out, "-loglevel", "error"]
    subprocess.run(cmd, check=True)
    print(f"rendered {out}")


if __name__ == "__main__":
    srcs = {
        "radio": r"C:/Users/jesse/Documents/Image-Line/Edison/Data/Samples/radiovoicefightrecording.wav",
        "public": r"C:/Users/jesse/Documents/Image-Line/Edison/Data/Samples/HIgherVoicefightrecording.wav",
    }
    render(sys.argv[1], srcs[sys.argv[1]])
