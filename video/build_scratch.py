# Timing-scratch conform: maps the existing measurement film onto the voice
# block timeline. This is explicitly labeled NOT submission footage; it exists
# so the radio/public narration choice can be made in context before the real
# screen-capture conform.
import json
import subprocess
from pathlib import Path

SRC = "video/renders/video_2026-12-01_00-29-29.mp4"
# Visual stand-ins, reordered to the narration: ensemble hook, repair counter,
# card receipt, mechanism/why, card closer.
SEGMENTS = [
    ("hook", 0.0, 16.0, "1 hook - ensemble measurement"),
    ("fight", 16.0, 48.0, "2 fight - repair montage"),
    ("receipt", 66.0, 80.0, "3 receipt - fight card"),
    ("why", 48.0, 66.0, "4 why - measured mechanisms"),
    ("closer", 72.0, 80.0, "5 closer - the card"),
]


def build(name, timing_path=None, voice_path=None, out_path=None):
    timing = json.load(open(timing_path or f"video/voice-{name}-v3.timing.json"))
    blocks = timing["blocks"]
    duration = float(timing["duration"])
    if len(blocks) != 5:
        raise ValueError(f"{name}: expected 5 blocks")
    # Force the final visual boundary onto the exact audio duration.
    blocks = [dict(b) for b in blocks]
    blocks[-1]["end"] = duration

    parts = []
    labels = []
    for i, ((slug, s0, s1, label), blk) in enumerate(zip(SEGMENTS, blocks)):
        sd = s1 - s0
        td = blk["end"] - blk["start"]
        factor = td / sd
        parts.append(
            f"[0:v]trim=start={s0:.3f}:end={s1:.3f},"
            f"setpts=(PTS-STARTPTS)*{factor:.8f},fps=30[v{i}]"
        )
        labels.append((blk["start"], blk["end"], label))
    cat = "".join(f"[v{i}]" for i in range(5)) + "concat=n=5:v=1:a=0[cat]"
    font = r"C\:/Windows/Fonts/consola.ttf"
    draws = [
        "scale=1280:720",
        "setsar=1",
        "format=yuv420p",
        (
            f"drawtext=fontfile='{font}':text='TIMING SCRATCH - NOT SUBMISSION FOOTAGE':"
            "x=18:y=16:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.72:boxborderw=7"
        ),
    ]
    for start, end, label in labels:
        safe = label.replace(":", "-").replace("'", "")
        draws.append(
            f"drawtext=fontfile='{font}':text='{safe}':x=18:y=684:fontsize=20:"
            f"fontcolor=white@0.88:box=1:boxcolor=black@0.62:boxborderw=6:"
            f"enable='between(t,{start:.2f},{end:.2f})'"
        )
    filters = parts + [cat, "[cat]" + ",".join(draws) + "[vout]"]
    out = out_path or f"video/renders/scratch_{name}_v3.mp4"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", SRC, "-i", (voice_path or f"video/voice-{name}-v3.wav"),
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "1:a:0",
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        out,
    ]
    subprocess.run(cmd, check=True)
    print(out)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "hybrid4":
        build("hybrid_v4", "video/voice-hybrid-v4.timing.json", "video/voice-hybrid-v4.wav", "video/renders/scratch_hybrid_v4.mp4")
    elif len(sys.argv) > 1 and sys.argv[1] == "hybrid3":
        build("hybrid_v3", "video/voice-hybrid-v3.timing.json", "video/voice-hybrid-v3.wav", "video/renders/scratch_hybrid_v3.mp4")
    elif len(sys.argv) > 1 and sys.argv[1] == "hybrid":
        build("hybrid_v2", "video/voice-hybrid-v2.timing.json", "video/voice-hybrid-v2.wav", "video/renders/scratch_hybrid_v2.mp4")
    else:
        build("radio")
        build("public")
