# provenance: author=devin; created=2026-12-02; source=session-work; purpose=run the full unattended fight-night capture session (fight + files) with verification frames; intent=production-serving
"""Unattended capture session: fight terminal recording, then the continuous
files recording. Verifies services first, protects the frozen card, prevents
display sleep, cleans up its own windows, extracts proof frames.

Usage: python video/run_capture_session.py [--files-only] [--fight-only]
"""
import ctypes
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "video"
CAPS = VIDEO / "captures"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PROFILE = VIDEO / "testmedia" / "edgeprof"
ES_CONTINUOUS = 0x80000000
ES_DISPLAY_REQUIRED = 0x2
ES_SYSTEM_REQUIRED = 0x1

FFMPEG_BASE = [
    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
    "-f", "gdigrab", "-framerate", "30", "-video_size", "2560x1440",
    "-offset_x", "0", "-offset_y", "0", "-draw_mouse", "1", "-i", "desktop",
]


def hold_display(on):
    """Keep the display and system awake while capturing."""
    flags = ES_CONTINUOUS | (ES_DISPLAY_REQUIRED | ES_SYSTEM_REQUIRED if on else 0)
    ctypes.windll.kernel32.SetThreadExecutionState(flags)


def record(out, seconds):
    """Record the primary display for seconds; waits for completion."""
    proc = subprocess.Popen(
        FFMPEG_BASE + ["-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast",
                       "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    )
    return proc


def kill_edge():
    """Kill only Edge processes belonging to our capture profile."""
    subprocess.run([
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | "
        "Where-Object {$_.CommandLine -match 'capture_pages|edgeprof'} | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],
        capture_output=True)


def proof_frames(video_path, tag, times):
    """Extract proof frames from a finished capture."""
    for tsec in times:
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-ss", str(tsec), "-i", str(video_path), "-frames:v", "1",
                        str(VIDEO / "inspect" / f"proof_{tag}_{int(tsec)}s.jpg")],
                       capture_output=True)


def preflight():
    """Run the capture preflight; abort the session unless it passes."""
    proc = subprocess.run([sys.executable, str(VIDEO / "preflight_capture.py")],
                          capture_output=True, text=True, cwd=ROOT)
    print(proc.stdout[-500:])
    if proc.returncode != 0:
        raise SystemExit("preflight FAILED — not capturing")


def fight_capture(duration=360):
    """Record the live fight in a maximized visible terminal."""
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-File", str(VIDEO / "backup_frozen_card.ps1")], check=True, capture_output=True)
    print("frozen card backed up")
    rec = record(CAPS / "fight.mp4", duration)
    time.sleep(1.5)
    subprocess.Popen(r'cmd /c start "fightcap" /max cmd /k "video\launch_fight_visible.cmd"',
                     shell=True, cwd=ROOT)
    print("fight terminal launched; recording", duration, "s")
    rec.wait()
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                    "-File", str(VIDEO / "restore_frozen_card.ps1")], capture_output=True)
    print("frozen card restored")
    proof_frames(CAPS / "fight.mp4", "fight", [20, duration // 2, duration - 15])


def files_capture(duration=100):
    """Record the continuous auto-scrolling files page in kiosk Edge."""
    subprocess.run([sys.executable, str(VIDEO / "build_files_capture_page.py")],
                   check=True, capture_output=True, cwd=ROOT)
    page = (VIDEO / "capture_pages" / "files_all.html").resolve().as_posix()
    proc = subprocess.Popen([
        EDGE, f"--user-data-dir={PROFILE.resolve()}", "--kiosk",
        "file:///" + page, "--no-first-run", "--disable-sync",
        "--disable-features=msEdgeSidebarV2,msHubApps"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("edge kiosk launched; settling 6s")
    time.sleep(6)
    rec = record(CAPS / "files.mp4", duration)
    rec.wait()
    kill_edge()
    print("files capture done")
    proof_frames(CAPS / "files.mp4", "files", [8, 40, 75])


def main():
    """Run the full session: preflight, fight, files, proofs."""
    files_only = "--files-only" in sys.argv
    fight_only = "--fight-only" in sys.argv
    CAPS.mkdir(exist_ok=True)
    (VIDEO / "inspect").mkdir(exist_ok=True)
    hold_display(True)
    try:
        preflight()
        if not files_only:
            fight_capture()
        if not fight_only:
            files_capture()
    finally:
        hold_display(False)
        kill_edge()
    print("capture session complete")


if __name__ == "__main__":
    main()
