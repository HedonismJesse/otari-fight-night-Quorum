# Multi-take voice renderer: public master with donor spans from radio.
# Uses render_voice_v2's text anchors + measured-silence snapping, but resolves
# and cuts each span against its own source take.
import json
import subprocess
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
import render_voice_v2 as rv

BASE_SRCS = {
    'radio': 'video/source-radio-edison.wav',
    'public': 'video/source-public-edison.wav',
}
PICKUP_SRC = __import__('os').environ.get('PICKUP_SRC', 'video/source-pickups.wav')


def active_sources(decisions=None):
    """Return source files needed by the current decision set."""
    takes = {d.get('take', 'public') for d in decisions or []}
    srcs = dict(BASE_SRCS)
    if 'pickup' in takes or Path(PICKUP_SRC).exists():
        srcs['pickup'] = PICKUP_SRC
    return srcs


def resolve_mixed(decisions):
    srcs = active_sources(decisions)
    words = {k: json.load(open(f'video/transcript_{k}.json', encoding='utf-8')) for k in srcs}
    toks = {k: [rv.norm(w['w']) for w in ws] for k, ws in words.items()}
    cur = {k: 0 for k in srcs}
    spans = []
    for d in decisions:
        take = d.get('take', 'public')
        sa = [rv.norm(x) for x in d['start'].split() if rv.norm(x)]
        ea = [rv.norm(x) for x in d['end'].split() if rv.norm(x)]
        si = rv.find_seq(toks[take], sa, cur[take], d.get('start_occurrence', 1))
        if si is None:
            raise ValueError(f"{take} START not found: {d['start']}")
        ei = rv.find_seq(toks[take], ea, si, d.get('end_occurrence', 1))
        if ei is None:
            raise ValueError(f"{take} END not found: {d['end']}")
        ws = words[take]
        spans.append({'take': take, 'start': ws[si]['s'], 'end': ws[ei + len(ea) - 1]['e'],
                      'block': d['block'], 'join_after': d.get('join_after'), 'min_end_air': d.get('min_end_air'), 'pitch_semitones': d.get('pitch_semitones'), 'text': ' '.join(w['w'] for w in ws[si:ei + len(ea)]).strip()})
        cur[take] = ei + len(ea)
    return spans


def snap_mixed(spans, gaps):
    by_take = []
    for sp in spans:
        one = rv.snap_spans([sp], gaps[sp['take']])[0]
        # Final plosives can sit inside what silencedetect labels as silence
        # (the closure before release). A span may therefore request a larger
        # minimum amount of measured trailing air while still keeping the cut
        # inside the same silence gap.
        if sp.get('min_end_air') and one.get('end_gap'):
            eg = one['end_gap']
            wanted = eg['start'] + float(sp['min_end_air'])
            if wanted > one['end_cut']:
                one['end_cut'] = min(eg['end'] - 0.02, wanted)
                one['trail_air'] = max(0.0, one['end_cut'] - eg['start'])
        by_take.append(one)
    return by_take


def build_units_mixed(spans, same_block_air=0.30, block_turn_air=0.55, xf=0.02):
    units = []
    joins = []
    for i, sp in enumerate(spans):
        units.append({'kind': 'seg', 'span': sp})
        if i + 1 >= len(spans):
            break
        nxt = spans[i + 1]
        if sp.get('join_after') is not None:
            target = float(sp['join_after'])
        elif nxt['block'] != sp['block'] or nxt.get('take') != sp.get('take'):
            target = block_turn_air
        else:
            target = same_block_air
        natural = sp['trail_air'] + nxt['lead_air']
        insert = max(0.0, target + xf - natural)
        if insert >= 0.035:
            units.append({'kind': 'silence', 'duration': insert})
        joins.append({'after_index': i, 'target_air': target, 'natural_air': natural,
                      'inserted_air': insert if insert >= 0.035 else 0.0,
                      'join': f"{sp['text'][-34:]}  |  {nxt['text'][:34]}"})
    return units, joins


def render_mixed(units, out_path, tempo=1.0, xf=0.02):
    srcs = active_sources()
    counts = {k: sum(1 for u in units if u['kind'] == 'seg' and u['span']['take'] == k) for k in srcs}
    filters = []
    input_takes = []
    for take, src in srcs.items():
        n = counts.get(take, 0)
        if n:
            input_takes.append((take, src))
    for i, (take, src) in enumerate(input_takes):
        n = counts[take]
        labs = ''.join(f'[{take}{j}]' for j in range(n))
        filters.append(f'[{i}:a]pan=mono|c0=0.5*c0+0.5*c1,aformat=sample_rates=44100:channel_layouts=mono,asplit={n}{labs}')
    labels = []
    pos = {k: 0 for k in srcs}
    for i, unit in enumerate(units):
        lab = f'u{i}'
        if unit['kind'] == 'seg':
            sp = unit['span']; take = sp['take']; j = pos[take]; pos[take] += 1
            chain = f'[{take}{j}]atrim=start={sp["start_cut"]:.3f}:end={sp["end_cut"]:.3f},asetpts=PTS-STARTPTS'
            if sp.get('pitch_semitones'):
                factor = 2.0 ** (float(sp['pitch_semitones']) / 12.0)
                chain += f',rubberband=pitch={factor:.6f}:formant=preserved:pitchq=quality'
            chain += f'[{lab}]'
            filters.append(chain)
        else:
            filters.append(f'anullsrc=r=44100:cl=mono,atrim=duration={unit["duration"]:.3f}[{lab}]')
        labels.append(f'[{lab}]')
    cur = labels[0]
    for n, lab in enumerate(labels[1:], 1):
        filters.append(f'{cur}{lab}acrossfade=d={xf}:c1=tri:c2=tri[x{n}]')
        cur = f'[x{n}]'
    post = []
    if abs(tempo - 1.0) > 1e-6: post.append(f'atempo={tempo:.5f}')
    post += ['loudnorm=I=-16:TP=-1.5:LRA=11', 'aformat=sample_fmts=s16:sample_rates=44100:channel_layouts=mono']
    filters.append(cur + ','.join(post) + '[outa]')
    cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
    for take, src in input_takes: cmd += ['-i', src]
    cmd += ['-filter_complex', ';'.join(filters), '-map', '[outa]', '-ar', '44100', '-ac', '1', out_path]
    subprocess.run(cmd, check=True)


def main():
    decisions_path = sys.argv[2] if len(sys.argv) > 2 else 'video/edit_decisions_hybrid_v2.json'
    decisions = json.load(open(decisions_path, encoding='utf-8'))
    out = sys.argv[1] if len(sys.argv) > 1 else 'video/voice-hybrid-v2.wav'
    spans = resolve_mixed(decisions)
    gaps = {k: rv.detect_silence(src) for k, src in active_sources(decisions).items()}
    snapped = snap_mixed(spans, gaps)
    units, joins = build_units_mixed(snapped)
    render_mixed(units, out, tempo=1.0)
    dur = rv.ffprobe_duration(out)
    report = {'output': out, 'duration': dur, 'tempo': 1.0, 'spans': snapped, 'joins': joins,
              'decisions': decisions_path, 'sources': active_sources(decisions)}
    report_path = str(Path(out).with_suffix('.report.json'))
    json.dump(report, open(report_path, 'w', encoding='utf-8'), indent=2)
    print('rendered', out, dur, 'spans', len(snapped))
    for i, s in enumerate(snapped): print(i, s['take'], round(s['start'], 2), round(s['end'], 2), s['text'][:80])

if __name__ == '__main__': main()
