# Voice render v2: text-anchored edit decisions + silence-centered cut points.
# The transcript resolves WHAT to keep; ffmpeg silencedetect resolves WHERE the
# blade may land. Every join is crossfaded and receives measured breathing room.
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def norm(tok):
    return re.sub(r"[^a-z0-9]", "", tok.lower())


def find_seq(toks, seq, frm, occurrence=1):
    n = len(seq)
    hits = 0
    for i in range(frm, len(toks) - n + 1):
        if toks[i:i + n] == seq:
            hits += 1
            if hits == occurrence:
                return i
    return None


def resolve(decisions, words):
    toks = [norm(w["w"]) for w in words]
    spans = []
    cur = 0
    for d in decisions:
        sa = [norm(x) for x in d["start"].split() if norm(x)]
        ea = [norm(x) for x in d["end"].split() if norm(x)]
        si = find_seq(toks, sa, cur, d.get("start_occurrence", 1))
        if si is None:
            raise ValueError(f"START anchor not found: {d['start']!r} (block {d['block']})")
        ei = find_seq(toks, ea, si, d.get("end_occurrence", 1))
        if ei is None:
            raise ValueError(f"END anchor not found: {d['end']!r} after {si} (block {d['block']})")
        start_t = words[si]["s"]
        end_t = words[ei + len(ea) - 1]["e"]
        spans.append({
            "start": start_t,
            "end": end_t,
            "block": d["block"],
            "text": " ".join(w["w"] for w in words[si:ei + len(ea)]).strip(),
        })
        cur = ei + len(ea)
    return spans


def ffprobe_duration(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    )
    return float(p.stdout.strip())


def detect_silence(src, noise="-35dB", min_dur=0.15):
    af = f"pan=mono|c0=0.5*c0+0.5*c1,silencedetect=noise={noise}:d={min_dur}"
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(src), "-af", af, "-f", "null", "-"],
        capture_output=True, text=True,
    )
    starts = []
    ends = []
    for line in p.stderr.splitlines():
        m = re.search(r"silence_start: ([0-9.]+)", line)
        if m:
            starts.append(float(m.group(1)))
        m = re.search(r"silence_end: ([0-9.]+)", line)
        if m:
            ends.append(float(m.group(1)))
    gaps = []
    for i, st in enumerate(starts):
        if i < len(ends) and ends[i] > st:
            gaps.append({"start": st, "end": ends[i], "mid": (st + ends[i]) / 2.0})
    return gaps


def pick_gap(gaps, target, window=1.15):
    candidates = []
    for g in gaps:
        if g["start"] - window <= target <= g["end"] + window:
            dist = abs(g["mid"] - target)
            overlap = 0.0 if g["start"] <= target <= g["end"] else min(
                abs(target - g["start"]), abs(target - g["end"])
            )
            candidates.append((dist + overlap * 0.25, dist, g))
    if not candidates:
        return None
    candidates.sort(key=lambda x: (x[0], x[1]))
    return candidates[0][2]


def snap_spans(spans, gaps):
    out = []
    for sp in spans:
        # The word timestamp is a clue, not the blade. Aim a little before the
        # first word / after the last word, then snap into measured silence.
        start_target = max(0.0, sp["start"] - 0.06)
        end_target = sp["end"] + 0.16
        sg = pick_gap(gaps, start_target)
        eg = pick_gap(gaps, end_target)
        # Midpoints are the safe default. In long retake gaps, though, the
        # midpoint carries seconds of dead tape into the master, so cap the
        # preserved edge air while keeping the blade inside measured silence.
        max_start_air = 0.25
        max_end_air = 0.18
        if sg:
            lead_at_mid = sg["end"] - sg["mid"]
            if lead_at_mid <= max_start_air:
                start_cut = sg["mid"]
            else:
                start_cut = max(sg["start"] + 0.02, sg["end"] - max_start_air)
        else:
            start_cut = start_target
        if eg:
            trail_at_mid = eg["mid"] - eg["start"]
            if trail_at_mid <= max_end_air:
                end_cut = eg["mid"]
            else:
                end_cut = min(eg["end"] - 0.02, eg["start"] + max_end_air)
        else:
            end_cut = end_target
        if end_cut <= start_cut + 0.20:
            end_cut = end_target
        lead_air = max(0.0, sg["end"] - start_cut) if sg and sg["start"] <= start_cut <= sg["end"] else 0.0
        trail_air = max(0.0, end_cut - eg["start"]) if eg and eg["start"] <= end_cut <= eg["end"] else 0.0
        row = dict(sp)
        row.update({
            "start_cut": start_cut,
            "end_cut": end_cut,
            "start_gap": sg,
            "end_gap": eg,
            "lead_air": lead_air,
            "trail_air": trail_air,
        })
        out.append(row)
    return out


def build_units(spans, same_block_air=0.30, block_turn_air=0.55, xf=0.02):
    units = []
    join_rows = []
    for i, sp in enumerate(spans):
        units.append({"kind": "seg", "span": sp})
        if i + 1 >= len(spans):
            break
        nxt = spans[i + 1]
        target = block_turn_air if (nxt["block"] != sp["block"] or nxt.get("take") != sp.get("take")) else same_block_air
        natural = sp["trail_air"] + nxt["lead_air"]
        insert = max(0.0, target + xf - natural)
        # Below 35 ms the extra slab is more trouble than it is worth; the
        # natural silence already carries the join.
        if insert >= 0.035:
            units.append({"kind": "silence", "duration": insert})
        join_rows.append({
            "after_index": i,
            "from_block": sp["block"],
            "to_block": nxt["block"],
            "target_air": target,
            "natural_air": natural,
            "inserted_air": insert if insert >= 0.035 else 0.0,
            "join": f"{sp['text'][-34:]}  |  {nxt['text'][:34]}",
        })
    return units, join_rows


def render_units(src, units, out_path, xf=0.02, tempo=1.0):
    seg_units = [u for u in units if u["kind"] == "seg"]
    filters = []
    split_outputs = "".join(f"[ain{i}]" for i in range(len(seg_units)))
    filters.append(
        f"[0:a]pan=mono|c0=0.5*c0+0.5*c1,aformat=sample_rates=44100:channel_layouts=mono,asplit={len(seg_units)}{split_outputs}"
    )
    labels = []
    seg_i = 0
    for i, unit in enumerate(units):
        lab = f"u{i}"
        if unit["kind"] == "seg":
            sp = unit["span"]
            filters.append(
                f"[ain{seg_i}]atrim=start={sp['start_cut']:.3f}:end={sp['end_cut']:.3f},asetpts=PTS-STARTPTS[{lab}]"
            )
            seg_i += 1
        else:
            filters.append(f"anullsrc=r=44100:cl=mono,atrim=duration={unit['duration']:.3f}[{lab}]")
        labels.append(f"[{lab}]")

    if len(labels) == 1:
        filters.append(f"{labels[0]}anull[xcat]")
    else:
        cur = labels[0]
        for n, lab in enumerate(labels[1:], 1):
            nxt = f"x{n}"
            filters.append(f"{cur}{lab}acrossfade=d={xf:.3f}:c1=tri:c2=tri[{nxt}]")
            cur = f"[{nxt}]"
        filters.append(f"{cur}anull[xcat]")

    post = []
    if abs(tempo - 1.0) > 1e-6:
        if not (0.5 <= tempo <= 2.0):
            raise ValueError("atempo outside 0.5..2.0")
        post.append(f"atempo={tempo:.5f}")
    post.append("loudnorm=I=-16:TP=-1.5:LRA=11")
    post.append("aformat=sample_fmts=s16:sample_rates=44100:channel_layouts=mono")
    filters.append("[xcat]" + ",".join(post) + "[outa]")

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src), "-filter_complex", ";".join(filters),
        "-map", "[outa]", "-ar", "44100", "-ac", "1", str(out_path),
    ]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", choices=["radio", "public"])
    ap.add_argument("--decisions")
    ap.add_argument("--out")
    ap.add_argument("--tempo", type=float, default=1.0)
    ap.add_argument("--same-block-air", type=float, default=0.30)
    ap.add_argument("--block-turn-air", type=float, default=0.55)
    args = ap.parse_args()

    srcs = {
        "radio": r"C:/Users/jesse/Documents/Image-Line/Edison/Data/Samples/radiovoicefightrecording.wav",
        "public": r"C:/Users/jesse/Documents/Image-Line/Edison/Data/Samples/HIgherVoicefightrecording.wav",
    }
    src = srcs[args.name]
    decisions_path = Path(args.decisions or f"video/edit_decisions_{args.name}_v2.json")
    out_path = Path(args.out or f"video/voice-{args.name}-v2.wav")
    decisions = json.load(open(decisions_path, encoding="utf-8"))
    words = json.load(open(f"video/transcript_{args.name}.json", encoding="utf-8"))
    spans = resolve(decisions, words)
    gaps = detect_silence(src)
    snapped = snap_spans(spans, gaps)
    units, joins = build_units(snapped, args.same_block_air, args.block_turn_air)
    render_units(src, units, out_path, tempo=args.tempo)
    dur = ffprobe_duration(out_path)

    report = {
        "name": args.name,
        "source": src,
        "decisions": str(decisions_path),
        "output": str(out_path),
        "duration": dur,
        "tempo": args.tempo,
        "silence_gap_count": len(gaps),
        "same_block_air_target": args.same_block_air,
        "block_turn_air_target": args.block_turn_air,
        "spans": [{
            "block": sp["block"],
            "word_start": sp["start"],
            "word_end": sp["end"],
            "start_cut": sp["start_cut"],
            "end_cut": sp["end_cut"],
            "lead_air": sp["lead_air"],
            "trail_air": sp["trail_air"],
            "text": sp["text"],
        } for sp in snapped],
        "joins": joins,
    }
    report_path = out_path.with_suffix(".report.json")
    json.dump(report, open(report_path, "w", encoding="utf-8"), indent=2)

    print(f"{args.name}: {len(snapped)} spans, {len(gaps)} silence gaps")
    print(f"rendered {out_path} ({dur:.2f}s, tempo {args.tempo:.3f})")
    print(f"report {report_path}")
    for j in joins:
        marker = "BLOCK" if j["from_block"] != j["to_block"] else "join "
        print(
            f"  {marker} b{j['from_block']}->b{j['to_block']}: "
            f"natural {j['natural_air']:.2f}s + insert {j['inserted_air']:.2f}s | {j['join']}"
        )


if __name__ == "__main__":
    main()
