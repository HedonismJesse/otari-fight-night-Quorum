# provenance: author=devin; created=2026-12-01; source=session-work; purpose=preflight fight-night capture files before final video assembly; intent=production-serving
# Preflight real screen captures before final assembly. Reports missing clips,
# resolution, duration, and the speed factor the conform will apply.
import json
import subprocess
import sys
from pathlib import Path


def probe(path):
    if not Path(path).exists():
        return None
    fmt = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path],capture_output=True,text=True,check=True).stdout.strip()
    stream = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','json',path],capture_output=True,text=True,check=True).stdout
    st = json.loads(stream)['streams'][0]
    return {'duration': float(fmt), 'width': st['width'], 'height': st['height'], 'fps': st['r_frame_rate']}


def norm(tok):
    import re
    return re.sub(r'[^a-z0-9]', '', tok.lower())


def verification_words(timing_path):
    stem = Path(timing_path).stem
    if not stem.startswith('voice-') or not stem.endswith('.timing'):
        return []
    core = stem[len('voice-'):-len('.timing')]
    take, sep, ver = core.rpartition('-v')
    if not sep:
        return []
    path = Path(f'video/verify_medium_{take}_v{ver}.json')
    if not path.exists():
        return []
    return json.load(open(path, encoding='utf-8')).get('words', [])


def find_third_start(timing_path):
    words = verification_words(timing_path)
    for i, w in enumerate(words):
        if i and norm(w.get('w','')) == 'third':
            return float(w['s'])
    return None


def find_face_cut(timing_path):
    words = verification_words(timing_path)
    toks = [norm(w.get('w','')) for w in words]
    seq = [norm(x) for x in 'what youre watching'.split()]
    for i in range(len(toks) - len(seq) + 1):
        if toks[i:i + len(seq)] == seq:
            return float(words[i]['s'])
    return 29.0


def entries(x):
    if isinstance(x, str): return [{'path': x}]
    if isinstance(x, dict): return [x]
    return x or []


def main(manifest_path='video/capture_manifest.json', timing_path='video/voice-hybrid-v3.timing.json'):
    m = json.load(open(manifest_path, encoding='utf-8'))
    timing = json.load(open(timing_path, encoding='utf-8'))
    if 'card' in m and 'closer' not in m:
        m['closer'] = m['card']
    b1,b2,b3,b4,b5 = timing['blocks']
    duration = float(timing['duration'])
    fight_end = (float(b2['end']) + float(b3['start'])) / 2.0
    card_end = (float(b3['end']) + float(b4['start'])) / 2.0
    third_start = find_third_start(timing_path)
    if third_start is None or not (card_end < third_start < float(b4['end'])):
        third_start = float(b4['start']) + (float(b4['end']) - float(b4['start'])) * 0.64
    prompt_end = (float(b4['end']) + float(b5['start'])) / 2.0
    face_entries = entries(m.get('face'))
    face_cut = find_face_cut(timing_path) if face_entries else 0.0
    targets = {}
    if face_entries:
        targets['face'] = face_cut
    targets.update({
        'fight': fight_end - face_cut,
        'card': card_end - fight_end,
        'team': third_start - card_end,
        'prompt': prompt_end - third_start,
        'closer': duration - prompt_end,
    })
    missing = False
    print(f'timing: {timing_path}, voice duration {timing["duration"]:.3f}s')
    for logical, target in targets.items():
        es = entries(m.get(logical))
        print(f'\n{logical}: target {target:.2f}s across {len(es)} clip(s)')
        if not es:
            missing = True; print('  MISSING manifest entries'); continue
        per = target / len(es)
        for ent in es:
            path = ent['path']; info = probe(path)
            if info is None:
                missing = True; print(f'  MISSING {path}'); continue
            start = float(ent.get('start', 0)); end = ent.get('end')
            selected = info['duration'] - start if end is None else float(end) - start
            factor = per / selected if selected > 0 else 0
            warn = []
            if info['width'] < 1280 or info['height'] < 720: warn.append('low resolution')
            if factor > 1.35: warn.append('will be slowed a lot')
            if factor < 0.45 and logical not in ('fight','face'): warn.append('will be heavily sped')
            print(f'  {path}: {info["width"]}x{info["height"]} {info["duration"]:.2f}s; selected {selected:.2f}s; fit factor {factor:.3f} ' + ('; '.join(warn) if warn else 'ok'))
    if missing:
        raise SystemExit(2)

if __name__ == '__main__':
    main(*(sys.argv[1:] or []))
