# provenance: author=devin; created=2026-12-02; source=session-work; purpose=build auto-scrolling fullscreen HTML views of real repo files for screen capture; intent=production-serving
"""Render a repo file into a self-scrolling HTML capture page.

The page shows the real file bytes in large monospace type on dark background
and scrolls linearly from top to bottom over a fixed duration, then holds.
Deterministic: scroll duration comes from the query/JS constant, no network.
"""

import html
import sys
from pathlib import Path

TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>
  html,body{{margin:0;padding:0;background:#0d1117;color:#e6edf3;
    font-family:Consolas,'Cascadia Mono',monospace;}}
  #content{{white-space:pre-wrap;word-break:break-word;padding:5vh 7vw;
    font-size:{fontsize}px;line-height:1.55;}}
  body{{overflow:hidden;cursor:none;}}
</style></head><body>
<div id="content">{body}</div>
<script>
// Linear auto-scroll over scrollSeconds, then hold. Deterministic.
const scrollSeconds = {seconds};
const start = performance.now();
function tick(now) {{
  const el = document.documentElement;
  const max = el.scrollHeight - window.innerHeight;
  const t = Math.min(1, (now - start) / (scrollSeconds * 1000));
  window.scrollTo(0, max * t);
  if (t < 1) requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);
</script>
</body></html>"""


def build(src, out, title=None, seconds=40, fontsize=34):
    """Write an auto-scrolling capture page for src at out."""
    text = Path(src).read_text(encoding="utf-8", errors="replace")
    page = TEMPLATE.format(
        title=html.escape(title or Path(src).name),
        body=html.escape(text),
        seconds=float(seconds),
        fontsize=int(fontsize),
    )
    Path(out).write_text(page, encoding="utf-8")
    print(out, len(text), "chars", seconds, "s scroll")


if __name__ == "__main__":
    build(*sys.argv[1:])
