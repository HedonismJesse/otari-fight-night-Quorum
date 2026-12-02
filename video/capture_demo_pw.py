"""Capture the quorum demo live-run via playwright real-browser recording.

Same choreography as the physical capture, but the browser is automated:
real chromium rendering the real app against the real pipeline. Output webm
at exactly 1920x1080, converted by the assembler like any other capture.
"""
import json, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_WEBM = ROOT / "video" / "captures" / "demo_pw.webm"
VIDDIR = ROOT / "video" / "captures" / "pwvideo"

def log(*a): print(f"[pw {time.strftime('%H:%M:%S')}]", *a, flush=True)

def main():
    from playwright.sync_api import sync_playwright
    h = json.loads(urllib.request.urlopen("http://localhost:8090/api/health", timeout=5).read())
    assert h.get("otari") == "up", f"otari not up: {h}"
    log("health ok:", h)
    VIDDIR.mkdir(exist_ok=True)
    for old in VIDDIR.glob("*.webm"):
        old.unlink()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            "--disable-extensions", "--mute-audio", "--force-device-scale-factor=1"])
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080},
                                  record_video_dir=str(VIDDIR),
                                  record_video_size={"width": 1920, "height": 1080})
        page = ctx.new_page()
        page.goto("http://localhost:8090/", wait_until="networkidle")
        log("hero loaded, holding 25s")
        time.sleep(25)

        body = (ROOT / "data" / "messy.csv").read_bytes()
        req = urllib.request.Request("http://localhost:8090/api/clean?name=messy.csv",
                                     data=body, method="POST")
        run_id = json.loads(urllib.request.urlopen(req, timeout=10).read())["run_id"]
        log("run fired:", run_id)
        page.goto(f"http://localhost:8090/?run={run_id}", wait_until="domcontentloaded")

        t0 = time.time()
        while True:
            time.sleep(4)
            d = json.loads(urllib.request.urlopen(f"http://localhost:8090/api/runs/{run_id}", timeout=5).read())
            if d.get("status") in ("done", "error"):
                log("run finished:", d.get("status"), "calls:", d.get("calls_done"), "elapsed:", d.get("elapsed"))
                break
            if time.time() - t0 > 260:
                log("WARN overtime")
                break

        time.sleep(4)  # let result render + scrollIntoView
        for _ in range(5):
            page.keyboard.press("PageDown")
            time.sleep(3.5)
        for _ in range(5):
            page.keyboard.press("PageUp")
            time.sleep(2)
        time.sleep(5)
        ctx.close()
        browser.close()

    vids = sorted(VIDDIR.glob("*.webm"), key=lambda f: f.stat().st_mtime)
    if not vids:
        log("ERROR: no video written"); return 1
    latest = vids[-1]
    if OUT_WEBM.exists():
        OUT_WEBM.unlink()
    latest.rename(OUT_WEBM)
    d = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", str(OUT_WEBM)]).decode().strip()
    log("capture done ->", OUT_WEBM.name, "duration", d)
    return 0

if __name__ == "__main__":
    sys.exit(main())
