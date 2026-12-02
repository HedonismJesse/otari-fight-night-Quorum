"""Generate compositions/captions.html from transcript.json (whisper word timings).

Groups per captions.md: 3-5 words conversational, break at sentence end or a
pause >= 150ms. Bottom-center small mono pill, blur-in per word, hard kill.
"""
import json, html

words = json.load(open('transcript.json'))
words = [w for w in words if w.get('text','').strip() and '♪' not in w['text']]

groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    ends_sentence = w['text'].rstrip().endswith(('.', '!', '?'))
    next_gap = (words[i+1]['start'] - w['end']) if i + 1 < len(words) else 99
    if len(cur) >= 5 or (len(cur) >= 3 and (ends_sentence or next_gap >= 0.15)):
        groups.append(cur); cur = []
if cur:
    if groups and len(cur) <= 2:
        groups[-1].extend(cur)
    else:
        groups.append(cur)

clips, tweens = [], []
shown = [g for g in groups if g[0]['start'] < 147.5]
for gi, g in enumerate(shown):
    gs = max(0.1, g[0]['start'] - 0.06)
    ge = g[-1]['end'] + 0.12
    wid = f'cap{gi}'
    word_spans = ''.join(f'<span class="w">{html.escape(w["text"])} </span>' for w in g)
    clips.append(f'    <div class="capg clip" id="{wid}" data-start="{gs:.3f}" data-duration="{ge - gs:.3f}"><span class="pill">{word_spans.strip()}</span></div>')
    tweens.append(f'  tl.fromTo("#{wid} .w", {{opacity:0, filter:"blur(4px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.11, ease:"power2.out", stagger:0.045}}, {gs:.3f});')
    tweens.append(f'  tl.to("#{wid}", {{opacity:0, duration:0.12, ease:"power2.in"}}, {ge - 0.12:.3f});')

style = '''
<style>
  #root { position: absolute; inset: 0; font-family: "JetBrains Mono", monospace; overflow: hidden; pointer-events: none; }
  .capg { position: absolute; left: 0; width: 1920px; top: 948px; text-align: center; }
  .capg .pill { display: inline-block; background: rgba(8,11,16,0.6); border-radius: 9px;
    padding: 9px 20px; font-size: 28px; color: #e8ecf3; letter-spacing: 0.01em; line-height: 1.35; }
  .capg .w { display: inline-block; white-space: pre; }
</style>
'''

comp = f'''<template>
{style}
<div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
{chr(10).join(clips)}
</div>

<script>
{{
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
  window.__timelines = window.__timelines || {{}};
  window.__timelines["captions"] = tl;
}}
</script>
</template>
'''
open('compositions/captions.html', 'w', encoding='utf-8').write(comp)
print(f'captions.html: {len(shown)} groups from {len(words)} words')
