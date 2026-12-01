"""Controlled dup-detection probe: does miss rate depend on pair distance?
Pure-scan hypothesis predicts distance-invariance; comparison/attention predicts degradation."""
import sys, json, time
sys.path.insert(0, 'tools')
sys.path.insert(0, '.')
from pathlib import Path
from policy_harness import chat_ollama, USER_TEMPLATE, MAP_EXTRA
from fightnight.pipeline import parse_rows
from fightnight.corrupt import make_golden
import random

prompt = Path('prompts/drops-covered.md').read_text(encoding='utf-8')

def build(n_rows, dup_src_idx, distance):
    rows = make_golden(n_rows, random.Random(42))
    for i, r in enumerate(rows):
        r['id'] = f'T{i:04d}'
    src = dict(rows[dup_src_idx])
    pos = min(dup_src_idx + distance, len(rows))
    rows.insert(pos, src)  # dup copy shares the id
    return rows, src['id']

def probe(model, n_rows, distance, variants=3):
    hits, tot = 0, 0
    for v in range(variants):
        rows, did = build(n_rows, 3 + v * 2, distance)
        user = USER_TEMPLATE.format(rows=json.dumps(rows, ensure_ascii=False), extra=MAP_EXTRA)
        text = chat_ollama(model, prompt, user, 120 * len(rows) + 200)
        parsed = parse_rows(text) or []
        # did the model flag ANY object carrying the dup id with drop true?
        flagged = [o for o in parsed if str(o.get('id','')).strip()==did and str(o.get('drop','')).strip().lower() in ('true','yes','1')]
        objs_with_id = [o for o in parsed if str(o.get('id','')).strip()==did]
        hits += 1 if flagged else 0
        tot += 1
        st = 'HIT' if flagged else ('present-unflagged' if objs_with_id else 'ID-MISSING')
        print(f'    d={distance} v{v}: {st} ({len(parsed)} objs out of {len(rows)})')
    return hits, tot

model = 'qwen2.5:7b'
print('dup-distance probe, 30-row files, 3 variants each:')
for d in (1, 5, 12, 25):
    h, t = probe(model, 30, d)
    print(f'  distance {d}: {h}/{t} detected')
