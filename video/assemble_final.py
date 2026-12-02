# provenance: author=devin; created=2026-12-01; source=session-work; purpose=assemble real fight-night screen captures under the edited voice master; intent=production-serving
# Final screen-recording conform. Voice is the master timeline; real captured
# footage is fitted underneath by narration block. No generated visuals.
import argparse
import json
import subprocess
import re
from pathlib import Path

W, H, FPS = 1920, 1080, 30


def probe_duration(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    )
    return float(p.stdout.strip())


def load_manifest(path):
    m = json.load(open(path, encoding="utf-8"))
    # A card capture can be reused for the closer when no separate closer exists.
    if "card" in m and "closer" not in m:
        m["closer"] = m["card"]
    return m


def entry_list(x):
    if isinstance(x, str):
        return [{"path": x}]
    if isinstance(x, dict):
        return [x]
    return x or []


def fit_filter(inp, idx, target_dur):
    """Trim/fit one source entry to target_dur. Manifest entries may specify
    start/end. The whole selected source range is fitted into target_dur."""
    path = inp["path"]
    start = float(inp.get("start", 0.0))
    end = inp.get("end")
    src_dur = probe_duration(path)
    if end is None:
        end = src_dur
    end = min(float(end), src_dur)
    if end <= start + 0.1:
        raise ValueError(f"{path}: empty source range {start}..{end}")
    selected = end - start
    factor = target_dur / selected
    # scale+pad preserves terminal/editor pixels without cropping content away.
    zoom = float(inp.get("zoom", 1.0))
    chain = (
        f"scale={W}:{H}:force_original_aspect_ratio=decrease,"
        f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"
    )
    if zoom > 1.0:
        # punch in: scale past the frame and crop the center back out
        chain = (f"scale={int(W*zoom)}:{int(H*zoom)}:force_original_aspect_ratio=decrease,"
                 f"crop={W}:{H},setsar=1")
    return (
        f"[{idx}:v]trim=start={start:.3f}:end={end:.3f},"
        f"setpts=(PTS-STARTPTS)*{factor:.8f},fps={FPS},"
        f"{chain},format=yuv420p"
    )


def concat_entries(entries, logical_name, target_dur, input_indices, filters, vlabels):
    entries = entry_list(entries)
    if not entries:
        raise ValueError(f"missing footage for {logical_name}")
    shares = [float(ent.get("share", 1.0)) for ent in entries]
    total_share = sum(shares)
    made = []
    for n, ent in enumerate(entries):
        slice_dur = target_dur * shares[n] / total_share
        path = ent["path"]
        idx = input_indices[path]
        vf = fit_filter(ent, idx, slice_dur)
        lab = f"{logical_name}{n}"
        filters.append(vf + f"[{lab}]")
        made.append(f"[{lab}]")
    if len(made) == 1:
        filters.append(f"{made[0]}copy[{logical_name}]")
    else:
        filters.append("".join(made) + f"concat=n={len(made)}:v=1:a=0[{logical_name}]")
    vlabels.append(f"[{logical_name}]")


def verification_path(voice):
    """Rendered-verification transcript matching voice-<take>-vN.wav."""
    stem = Path(voice).stem
    m = re.match(r"voice-(.+)-v(\d+)$", stem)
    if m:
        path = Path(f"video/verify_medium_{m.group(1)}_v{m.group(2)}.json")
        if path.exists():
            return path
    for take in ("hybrid", "public", "radio"):
        path = Path(f"video/verify_medium_{take}_v3.json")
        if path.exists():
            return path
    return None


def verification_words(voice):
    path = verification_path(voice)
    if path is None or not path.exists():
        return []
    return json.load(open(path, encoding="utf-8"))["words"]


def find_face_cut(voice):
    """Start of the phrase 'what you're watching...' in the rendered voice."""
    words = verification_words(voice)
    toks = [norm(w["w"]) for w in words]
    seq = [norm(x) for x in "what youre watching".split()]
    for i in range(len(toks) - len(seq) + 1):
        if toks[i:i + len(seq)] == seq:
            return float(words[i]["s"])
    return 29.0


def find_third_decision(voice):
    """Start of 'Third,' in the rendered voice; fallback is handled by caller."""
    words = verification_words(voice)
    toks = [norm(w["w"]) for w in words]
    for i, tok in enumerate(toks):
        if tok == "third" and i > 0:
            return float(words[i]["s"])
    return None


def norm(tok):
    return re.sub(r"[^a-z0-9]", "", tok.lower())


def build_filter(manifest, timing, input_indices, face_cut=None, third_start=None):
    blocks = timing["blocks"]
    b1, b2, b3, b4, b5 = blocks
    fight_start = 0.0
    duration = float(timing["duration"])
    # Video must be continuous even though the voice blocks contain small
    # intentional air gaps. Put visual cuts in the middle of those gaps.
    fight_end = (float(b2["end"]) + float(b3["start"])) / 2.0
    card_end = (float(b3["end"]) + float(b4["start"])) / 2.0
    if third_start is None or not (card_end < third_start < float(b4["end"])):
        third_start = float(b4["start"]) + (float(b4["end"]) - float(b4["start"])) * 0.64
    prompt_end = (float(b4["end"]) + float(b5["start"])) / 2.0
    plan = []
    if manifest.get("face"):
        fight_start = face_cut if face_cut is not None else 29.0
        plan.append(("face", 0.0, fight_start))
    plan.extend([
        ("fight", fight_start, fight_end),
        ("card", fight_end, card_end),
        ("team", card_end, third_start),
        ("prompt", third_start, prompt_end),
        ("closer", prompt_end, duration),
    ])
    filters = []
    vlabels = []
    for logical, start, end in plan:
        concat_entries(manifest.get(logical), logical, end - start, input_indices, filters, vlabels)
    filters.append("".join(vlabels) + f"concat=n={len(vlabels)}:v=1:a=0[vcat]")
    # Start exactly at zero and trim in case frame quantization overshoots.
    filters.append(f"[vcat]setpts=PTS-STARTPTS,fps={FPS}[vout]")
    return ";".join(filters)


def assemble(manifest_path, voice, timing_path, out, crf="20", preset="medium", face_cut=None):
    manifest = load_manifest(manifest_path)
    timing = json.load(open(timing_path, encoding="utf-8"))
    paths = []
    if face_cut is None and manifest.get("face"):
        face_cut = find_face_cut(voice)
    for key in ("face", "fight", "card", "team", "prompt", "closer"):
        for ent in entry_list(manifest.get(key)):
            if ent["path"] not in paths:
                paths.append(ent["path"])
    input_indices = {p: i for i, p in enumerate(paths)}
    video_inputs = []
    for p in paths:
        video_inputs.extend(["-i", p])
    voice_index = len(paths)
    filt = build_filter(manifest, timing, input_indices, face_cut, find_third_decision(voice))
    duration = float(timing["duration"])
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *video_inputs, "-i", voice,
           "-filter_complex", filt, "-map", "[vout]", "-map", f"{voice_index}:a:0",
           "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", preset, "-crf", crf,
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    got = probe_duration(out)
    print(f"rendered {out}: {got:.3f}s")
    if got > 180.0:
        raise SystemExit("over contest 180s cap")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--timing", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--crf", default="20")
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--face-cut", type=float)
    args = ap.parse_args()
    assemble(args.manifest, args.voice, args.timing, args.out, args.crf, args.preset, args.face_cut)


if __name__ == "__main__":
    main()
