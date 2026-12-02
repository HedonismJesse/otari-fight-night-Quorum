import subprocess, time, sys
from pathlib import Path
prof = Path(r"video/testmedia/edgeprof2").resolve()
page = Path("video/capture_pages/files_all.html").resolve().as_posix()
url = "file:///" + page
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
warm = "--warm" in sys.argv
p = subprocess.Popen([edge, f"--user-data-dir={prof}", "--kiosk", url, "--no-first-run"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if warm:
    print("prewarm 25s")
    time.sleep(25)
else:
    print("capturing: settle 6 then record 100s")
    time.sleep(6)
    rec = subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-y",
        "-f","gdigrab","-framerate","30","-video_size","2560x1440","-offset_x","0","-offset_y","0",
        "-draw_mouse","1","-i","desktop","-t","100","-c:v","libx264","-preset","veryfast","-crf","18",
        "-pix_fmt","yuv420p","-movflags","+faststart","video/captures/files.mp4"])
    rec.wait()
    print("record done")
subprocess.run(["powershell","-NoProfile","-Command",
  "Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | Where-Object {$_.CommandLine -match 'edgeprof2'} | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],capture_output=True)
time.sleep(2)
print("edge cleaned")
if not warm:
    for t in (6,20,45,70,90):
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",str(t),"-i","video/captures/files.mp4","-frames:v","1",f"video/inspect/proof_files_{t}s.jpg"],capture_output=True)
    print("proof frames written")
