# provenance: author=devin; created=2026-12-01; source=user-supplied-photo; purpose=build the optional face cold-open video from the user's still portrait using only deterministic ffmpeg edits; intent=production-serving
"""Build the optional face cold-open from the user's supplied still photo.

The treatment is deliberately conservative: blurred photographic backdrop,
sharp centered portrait, and a slow deterministic push-in. No generated or
synthetic imagery is added.
"""

import subprocess

SRC = "video/assets/face-cold-open-source.jpg"
OUT = "video/captures/face.mp4"
DURATION = 27.0
FPS = 30


def main() -> None:
    """Render the still-photo face cold-open to video/captures/face.mp4."""
    frames = int(DURATION * FPS)
    # Background: cover the frame with the same photograph, blurred/darkened.
    # Foreground: full portrait with a very slow push-in. zoompan is deterministic.
    filt = (
        "[0:v]split[bgin][fgin];"
        "[bgin]scale=1920:1080:force_original_aspect_ratio=increase,"
        "crop=1920:1080,gblur=sigma=32,eq=brightness=-0.13:saturation=0.82[bg];"
        "[fgin]crop=540:720:120:55,"
        f"zoompan=z='1+0.000055*in':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s=720x960:fps={FPS}[fg];"
        "[bg][fg]overlay=(W-w)/2:(H-h)/2:format=auto,"
        "scale=1920:1080,setsar=1,format=yuv420p[vout]"
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-framerate", str(FPS), "-i", SRC,
        "-filter_complex", filt,
        "-map", "[vout]", "-t", f"{DURATION:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart", OUT,
    ]
    subprocess.run(cmd, check=True)
    print(OUT)


if __name__ == "__main__":
    main()
