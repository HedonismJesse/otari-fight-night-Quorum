# provenance: author=devin; created=2026-12-01; source=session-work; purpose=technical preflight verification of the final fight-night MP4 before upload; intent=production-serving
"""Technical preflight for the final Fight Night MP4.

Checks duration, resolution, frame rate, audio presence/loudness, and long
whole-frame black gaps. Also writes a small contact sheet for human visual
review. This does not replace watching the video once at normal speed.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    """Run one command and capture stdout/stderr as text."""
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def probe_json(path: str) -> dict:
    """Return ffprobe stream/format JSON for path."""
    proc = run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", path,
    ])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip())
    return json.loads(proc.stdout)


def volume(path: str) -> dict:
    """Measure ffmpeg volumedetect mean/max dB for the first audio stream."""
    proc = run(["ffmpeg", "-i", path, "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"])
    text = proc.stderr
    out = {}
    for key in ("mean_volume", "max_volume"):
        match = re.search(key + r":\s*(-?[0-9.]+) dB", text)
        out[key] = float(match.group(1)) if match else None
    return out


def black_gaps(path: str) -> list[dict]:
    """Return whole-frame black intervals longer than 0.35 seconds."""
    proc = run([
        "ffmpeg", "-i", path, "-vf", "blackdetect=d=0.35:pix_th=0.08",
        "-an", "-f", "null", "-",
    ])
    gaps = []
    for match in re.finditer(r"black_start:([0-9.]+) black_end:([0-9.]+)", proc.stderr):
        start, end = float(match.group(1)), float(match.group(2))
        gaps.append({"start": start, "end": end, "duration": end - start})
    return gaps


def contact_sheet(path: str, out: str, duration: float) -> None:
    """Write a 3x2 JPEG contact sheet sampled across the video."""
    points = [max(0.0, duration * x) for x in (0.03, 0.2, 0.38, 0.58, 0.78, 0.96)]
    esc = chr(92)
    select = "+".join(f"between(t{esc},{t:.2f}{esc},{t + 0.05:.2f})" for t in points)
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", path,
        "-vf", f"select='{select}',scale=640:360,tile=3x2", "-frames:v", "1", out,
    ], check=True)


def main() -> int:
    """Verify one final MP4 and print a machine-readable report."""
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--contact", default="")
    args = ap.parse_args()
    path = args.video
    meta = probe_json(path)
    video_stream = next((s for s in meta["streams"] if s.get("codec_type") == "video"), {})
    audio_stream = next((s for s in meta["streams"] if s.get("codec_type") == "audio"), {})
    duration = float(meta["format"]["duration"])
    fps_num, fps_den = video_stream.get("r_frame_rate", "0/1").split("/")
    fps = float(fps_num) / float(fps_den or 1)
    vol = volume(path) if audio_stream else {}
    gaps = black_gaps(path)
    contact = args.contact or str(Path(path).with_suffix(".contact.jpg"))
    contact_sheet(path, contact, duration)
    failures = []
    if duration > 180.0:
        failures.append("duration over 180s cap")
    if video_stream.get("width") != 1920 or video_stream.get("height") != 1080:
        failures.append("not 1920x1080")
    if abs(fps - 30.0) > 0.05:
        failures.append("not 30fps")
    if not audio_stream:
        failures.append("no audio stream")
    elif vol.get("mean_volume") is None or vol["mean_volume"] < -35.0:
        failures.append("audio missing or extremely quiet")
    if gaps:
        failures.append("whole-frame black gaps detected")
    report = {
        "video": path,
        "duration": duration,
        "width": video_stream.get("width"),
        "height": video_stream.get("height"),
        "fps": fps,
        "audio_codec": audio_stream.get("codec_name"),
        "volume": vol,
        "black_gaps": gaps,
        "contact_sheet": contact,
        "pass": not failures,
        "failures": failures,
    }
    print(json.dumps(report, indent=2))
    return 0 if not failures else 2


if __name__ == "__main__":
    raise SystemExit(main())
