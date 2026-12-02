"""Capture the quorum demo live-run as one continuous screen recording.

Choreography (all real screen, real pipeline, no fakery):
  1. Edge kiosk (prewarmed popup-free profile) fullscreen on localhost:8090 hero
  2. record full screen via ffmpeg gdigrab
  3. 25s of hero footage (ensemble-backstory visual)
  4. POST data/messy.csv off-screen -> run_id; clipboard-paste navigate kiosk to ?run=<id>
  5. console streams the real quorum-fast run (~75s)
  6. result lands (diff table) — record 35s more with gentle scrolling for the closer
"""
import ctypes, json, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "video"
OUT = VIDEO / "captures" / "demo.mp4"
PROFILE = VIDEO / "testmedia" / "edgeprof2"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not Path(EDGE).exists():
    EDGE = r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"

def log(*a): print(f"[capture {time.strftime('%H:%M:%S')}]", *a, flush=True)

def wake_lock():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000040)

def wake_release():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)

def sendkeys(keys: str):
    ps = f'Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait("{keys}")'
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True)

def set_clipboard(text: str):
    subprocess.run(["powershell", "-NoProfile", "-Command", f'Set-Clipboard -Value "{text}"'], capture_output=True)

def main():
    wake_lock()
    try:
        # preflight
        h = json.loads(urllib.request.urlopen("http://localhost:8090/api/health", timeout=5).read())
        assert h.get("otari") == "up", f"otari not up: {h}"
        log("health:", h)
        if OUT.exists():
            aside = OUT.with_suffix(f".backup-{int(time.time())}.mp4")
            OUT.rename(aside)
            log("existing demo.mp4 moved aside ->", aside.name)

        # kill any leftover kiosk from a previous capture (same profile = singleton)
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | Where-Object { $_.CommandLine -match 'edgeprof2' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],
                       capture_output=True)
        time.sleep(2)
        # kiosk on hero
        edge = subprocess.Popen([
            EDGE, "--kiosk", f"--user-data-dir={PROFILE}",
            "--no-first-run", "--disable-session-crashed-bubble",
            "http://localhost:8090/"
        ])
        log("edge kiosk launching, settling 8s")
        time.sleep(8)

        # start recorder: 230s cap (25 hero + ~90 run + 35 result + slack)
        rec_out = str(OUT)
        ffargs = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-y",
                  "-f", "gdigrab", "-framerate", "30", "-video_size", "2560x1440",
                  "-offset_x", "0", "-offset_y", "0", "-draw_mouse", "0",
                  "-i", "desktop", "-t", "320", "-c:v", "libx264", "-preset", "ultrafast",
                  "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", rec_out]
        rec = subprocess.Popen(ffargs, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log("recording started")
        time.sleep(25)  # hero footage

        # fire the real run off-screen
        body = (ROOT / "data" / "messy.csv").read_bytes()
        req = urllib.request.Request("http://localhost:8090/api/clean?name=messy.csv",
                                     data=body, method="POST")
        run_id = json.loads(urllib.request.urlopen(req, timeout=10).read())["run_id"]
        log("run fired:", run_id)

        # navigate kiosk via clipboard paste (fast, minimal artifact)
        set_clipboard(f"localhost:8090/?run={run_id}")
        sendkeys("^l")
        time.sleep(0.4)
        sendkeys("^v")
        time.sleep(0.3)
        sendkeys("{ENTER}")
        log("kiosk navigating to run")
        t0 = time.time()

        # wait for run completion (poll API off-screen)
        while True:
            time.sleep(4)
            d = json.loads(urllib.request.urlopen(f"http://localhost:8090/api/runs/{run_id}", timeout=5).read())
            if d.get("status") in ("done", "error"):
                log("run finished:", d.get("status"), "calls:", d.get("calls_done"), "elapsed:", d.get("elapsed"))
                break
            if time.time() - t0 > 260:
                log("WARN: run overtime, continuing capture anyway")
                break

        # result footage: gentle scrolling through the diff table
        time.sleep(4)
        for _ in range(5):
            sendkeys("{PGDN}")
            time.sleep(4)
        for _ in range(5):
            sendkeys("{PGUP}")
            time.sleep(2)
        time.sleep(6)

        log("stopping recorder")
        try:
            rec.stdin.write(b"q")
            rec.stdin.flush()
            rec.wait(timeout=15)
        except Exception:
            rec.kill()
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-Process msedge -ErrorAction SilentlyContinue | Where-Object {$_.CommandLine -match 'edgeprof2'} | Stop-Process -Force"], capture_output=True)
        # kill kiosk by profile match is unreliable; close all kiosk edges started by us
        log("done ->", rec_out)
    finally:
        wake_release()

if __name__ == "__main__":
    sys.exit(main())
