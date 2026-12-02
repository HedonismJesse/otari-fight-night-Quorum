import subprocess, json, sys
f = sys.argv[1] if len(sys.argv) > 1 else 'renders/final_commercial_v1.mp4'
def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)
d = json.loads(sh(['ffprobe','-v','error','-show_entries','format=duration','-of','json',f]).stdout)
dur = float(d['format']['duration'])
s = json.loads(sh(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate,codec_name','-of','json',f]).stdout)
vs = [x for x in s['streams'] if x['codec_type']=='video'][0]
as_ = [x for x in s['streams'] if x['codec_type']=='audio']
print(f'duration {dur:.3f}s | video {vs["width"]}x{vs["height"]} {vs["r_frame_rate"]} {vs["codec_name"]} | audio streams {len(as_)}')
vol = sh(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'])
for line in vol.stderr.splitlines():
    if 'mean_volume' in line or 'max_volume' in line: print(line.strip().split('] ')[-1])
bg = sh(['ffmpeg','-i',f,'-vf','blackdetect=d=0.5:pix_th=0.08','-f','null','-'])
blacks = [l for l in bg.stderr.splitlines() if 'black_start' in l]
print('black gaps:', len(blacks), blacks[:2] if blacks else '')
ast = sh(['ffmpeg','-i',f,'-af','astats=metadata=1','-f','null','-'])
print('checks: duration<=180:', dur <= 180, '| 1080p:', vs['width']==1920 and vs['height']==1080)
