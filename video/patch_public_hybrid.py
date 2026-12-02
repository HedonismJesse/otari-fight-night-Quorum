# Experimental public+radio hybrid: replace the two verified public garbles
# with the user's own correct reads from the radio master. All blades are
# snapped into measured silence; replacements are fitted to the exact hole.
import json
import re
import subprocess


def probe_duration(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], check=True, capture_output=True, text=True)
    return float(p.stdout.strip())


def detect_gaps(path, noise="-30dB", min_dur="0.07"):
    af = f"silencedetect=noise={noise}:d={min_dur}"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", af, "-f", "null", "-"], capture_output=True, text=True)
    ss, ee = [], []
    for line in p.stderr.splitlines():
        m = re.search(r"silence_start: ([0-9.]+)", line)
        if m:
            ss.append(float(m.group(1)))
        m = re.search(r"silence_end: ([0-9.]+)", line)
        if m:
            ee.append(float(m.group(1)))
    return [(s, e, (s + e) / 2) for s, e in zip(ss, ee) if e > s]


def snap(gaps, target, window=0.9):
    candidates = [(abs(mid - target), mid, s, e) for s, e, mid in gaps if abs(mid - target) <= window]
    if not candidates:
        raise ValueError(f"no silence gap near {target}")
    candidates.sort()
    return candidates[0]


def word_hits(words, token):
    return [w for w in words if token in w["w"].strip().lower()]


def main():
    pub = "video/voice-public-v3.wav"
    rad = "video/voice-radio-v3.wav"
    out = "video/voice-public-hybrid-v1.wav"
    pw = json.load(open("video/verify_medium_public_v3.json", encoding="utf-8"))["words"]
    rw = json.load(open("video/verify_medium_radio_v3.json", encoding="utf-8"))["words"]
    pg = detect_gaps(pub)
    rg = detect_gaps(rad)

    # Anchor target/replacement spans from rendered-output verification words,
    # then move the blades into real measured silence near those anchors.
    def ws(words, token, after=0):
        hits = [w for w in words if token in w["w"].strip().lower() and w["s"] >= after]
        if not hits:
            raise ValueError(f"missing {token}")
        return hits[0]

    # Patch 1: full sentence “And the cost rows are the point.”
    p1a = ws(pw, "and", 86)["s"] - 0.08
    p1b = ws(pw, "appoint", 88)["e"] + 0.12
    r1a = ws(rw, "and", 86)["s"] - 0.08
    r1b = ws(rw, "point", 88)["e"] + 0.12
    # Patch 2: full passage “At batch ten ... byte for byte.”
    p2a = ws(pw, "at", 130)["s"] - 0.08
    p2b = ws(pw, "byte.", 136)["e"] + 0.12
    r2a = ws(rw, "at", 132)["s"] - 0.08
    r2b = ws(rw, "byte.", 138)["e"] + 0.12

    patches = []
    for idx, (pa, pb, ra, rb) in enumerate([(p1a, p1b, r1a, r1b), (p2a, p2b, r2a, r2b)], 1):
        pas = snap(pg, pa); pbs = snap(pg, pb)
        ras = snap(rg, ra); rbs = snap(rg, rb)
        patches.append({
            "target": (pas[1], pbs[1]),
            "replacement": (ras[1], rbs[1]),
            "snap": {"pa": pas, "pb": pbs, "ra": ras, "rb": rbs},
        })
        print(f"patch{idx}: target {pas[1]:.3f}-{pbs[1]:.3f}; replacement {ras[1]:.3f}-{rbs[1]:.3f}")

    dur = probe_duration(pub)
    pieces = []
    cur = 0.0
    # input 0 public, input 1 radio. Pieces are (kind,start,end)
    for p in patches:
        a, b = p["target"]
        if a > cur:
            pieces.append(("pub", cur, a))
        ra, rb = p["replacement"]
        pieces.append(("rad", ra, rb, b - a))
        cur = b
    if cur < dur:
        pieces.append(("pub", cur, dur))

    n_pub = sum(1 for piece in pieces if piece[0] == "pub")
    n_rad = sum(1 for piece in pieces if piece[0] == "rad")
    filters = [
        "[0:a]aformat=sample_rates=44100:channel_layouts=mono,asplit=" + str(n_pub) + "".join(f"[pa{i}]" for i in range(n_pub)),
        "[1:a]aformat=sample_rates=44100:channel_layouts=mono,asplit=" + str(n_rad) + "".join(f"[ra{i}]" for i in range(n_rad)),
    ]
    labels = []
    pi = ri = 0
    for i, piece in enumerate(pieces):
        lab = f"s{i}"
        if piece[0] == "pub":
            _, a, b = piece
            src = f"pa{pi}"; pi += 1
            filters.append(f"[{src}]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[{lab}]")
        else:
            _, a, b, target = piece
            src = f"ra{ri}"; ri += 1
            # Keep the replacement at natural speed. This changes total duration
            # slightly, but avoids the audible 20% rush that exact fitting needs.
            filters.append(f"[{src}]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[{lab}]")
        labels.append(f"[{lab}]")

    cur_lab = labels[0]
    xf = 0.02
    for n, lab in enumerate(labels[1:], 1):
        outlab = f"x{n}"
        filters.append(f"{cur_lab}{lab}acrossfade=d={xf}:c1=tri:c2=tri[{outlab}]")
        cur_lab = f"[{outlab}]"
    filters.append(cur_lab + "aformat=sample_fmts=s16:sample_rates=44100:channel_layouts=mono[outa]")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", pub, "-i", rad,
                    "-filter_complex", ";".join(filters), "-map", "[outa]", "-ar", "44100", "-ac", "1", out], check=True)
    meta = {"output": out, "duration": probe_duration(out), "patches": patches,
            "note": "experimental hybrid; public pacing with two radio-voice clause patches"}
    json.dump(meta, open("video/voice-public-hybrid-v1.report.json", "w", encoding="utf-8"), indent=2)
    print("rendered", out, meta["duration"])


if __name__ == "__main__":
    main()
