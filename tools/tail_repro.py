"""Repro for the seed42 v10 broke-clean tail: T0026 note-emptying, T0019 amount contamination.
Batch-1 faithful: one row per call, per seat, N draws. Usage: uv run python tools/tail_repro.py"""
import json, sys, urllib.request

def ask(model, system, user):
    req = urllib.request.Request(
        'http://localhost:11434/api/chat',
        data=json.dumps({'model': model, 'stream': False, 'options': {'temperature': 0.2},
                         'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}).encode(),
        headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())['message']['content']

NOTE_CUR = open('prompts/vote-note.md', encoding='utf-8').read()
NOTE_NEW = NOTE_CUR.replace(
    "- if the note is empty, keep it empty - do not write anything into it",
    "- if the note is empty, keep it empty - do not write anything into it\n- if the note is not empty, never make it empty - a non-empty note always has a non-empty answer")

AMT_CUR = open('prompts/vote-amount.md', encoding='utf-8').read()
# strip the concrete example digits from the swap clause - models copy visible digits
AMT_NEW = AMT_CUR.replace(
    'the category cell may read "41.90 USD" or "USD 41.90", and "41.90" is the answer. They are already printed in that cell, just copy them',
    'those digits are already printed in that cell, just copy them')

def user_msg(row):
    return 'Fix this row.\n' + json.dumps(row, ensure_ascii=False)

T0026 = {'id': 'T0026', 'date': '2026-11-03', 'vendor': 'Daily Pantry', 'amount': '11.54', 'category': 'food shopping', 'note': 'shared with roommate'}
T0019 = {'id': 'T0019', 'date': '2026-11-14', 'vendor': 'Riverside Theater', 'amount': '18.18', 'category': '', 'note': ''}
# regressions: blank note must stay blank; swap row must still pull digits from category
NOTE_BLANK = dict(T0026, note='  ')
AMT_SWAP = {'id': 'T9901', 'date': '2026-11-14', 'vendor': 'Riverside Theater', 'amount': 'entertainment', 'category': '27.50 USD', 'note': ''}

def cell_of(out, key):
    try:
        arr = json.loads(out[out.index('['):out.rindex(']') + 1])
        return arr[0].get(key)
    except Exception:
        return '<unparsed>'

N = 4
print('== notes on T0026 (want: shared with roommate) ==')
for tag, prompt in (('current', NOTE_CUR), ('patched', NOTE_NEW)):
    for seat in ('qwen2.5:3b', 'qwen2.5:1.5b', 'qwen2.5:0.5b'):
        outs = [cell_of(ask(seat, prompt, user_msg(T0026)), 'note') for _ in range(N)]
        ok = sum(1 for o in outs if o == 'shared with roommate')
        print(f'{tag:8s} {seat:14s} {ok}/{N} correct', sorted(set(repr(o) for o in outs if o != 'shared with roommate'))[:2])
print('== notes regression: blank stays blank ==')
for tag, prompt in (('current', NOTE_CUR), ('patched', NOTE_NEW)):
    outs = [cell_of(ask('qwen2.5:3b', prompt, user_msg(NOTE_BLANK)), 'note') for _ in range(N)]
    print(f'{tag:8s} blank-in ->', sorted(set(repr(o) for o in outs)))
print('== amounts on T0019 (want: 18.18) ==')
for tag, prompt in (('current', AMT_CUR), ('patched', AMT_NEW)):
    for seat in ('qwen2.5:7b', 'qwen2.5:3b'):
        outs = [cell_of(ask(seat, prompt, user_msg(T0019)), 'amount') for _ in range(N)]
        ok = sum(1 for o in outs if o == '18.18')
        print(f'{tag:8s} {seat:12s} {ok}/{N} correct', sorted(set(repr(o) for o in outs if o != '18.18'))[:3])
print('== amounts regression: swap row pulls digits from category (want: 27.50) ==')
for tag, prompt in (('current', AMT_CUR), ('patched', AMT_NEW)):
    outs = [cell_of(ask('qwen2.5:7b', prompt, user_msg(AMT_SWAP)), 'amount') for _ in range(N)]
    print(f'{tag:8s} swap ->', sorted(set(repr(o) for o in outs)))
