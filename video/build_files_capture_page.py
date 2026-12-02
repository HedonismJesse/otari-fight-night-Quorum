# provenance: author=devin; created=2026-12-02; source=session-work; purpose=build the single continuous auto-scrolling capture page covering fight-card/team/policy files; intent=production-serving
"""Build one continuous capture page: fight-card.md, team.yml, then
prompts/policy-repair.md, scrolling piecewise-linearly with per-section
budgets and a settle hold at each section boundary. One Edge launch, one
recording; the conform slices sections by time offset."""

import html
import json
from pathlib import Path

SECTIONS = [
    # (source file, label, scroll seconds inside the section)
    ("fight-card.md", "fight-card.md", 27.0),
    ("team.yml", "team.yml", 30.0),
    ("prompts/policy-repair.md", "prompts/policy-repair.md", 17.0),
]
HOLD = 2.5
LEAD_IN = 2.0


def build(out="video/capture_pages/files_all.html", plan_out="video/capture_pages/files_plan.json"):
    """Write the combined capture page and its scroll plan."""
    parts = []
    plan = []
    t = LEAD_IN
    for src, label, secs in SECTIONS:
        text = Path(src).read_text(encoding="utf-8", errors="replace")
        parts.append(
            f'<div class="sec" id="sec-{len(plan)}">'
            f'<div class="sechdr">── {html.escape(label)} ──</div>'
            f"<pre>{html.escape(text)}</pre></div>"
        )
        plan.append({"label": label, "start": t, "scroll": secs})
        t += secs + HOLD
    total = t + 2.0
    body = "\n".join(parts)
    page = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>fight-night files</title>
<style>
  html,body{{margin:0;padding:0;background:#0d1117;color:#e6edf3;
    font-family:Consolas,'Cascadia Mono',monospace;cursor:none;overflow:hidden;}}
  pre{{white-space:pre-wrap;word-break:break-word;font-size:34px;line-height:1.55;
    margin:0;padding:0 6vw 8vh 6vw;}}
  .sechdr{{font-size:30px;color:#58a6ff;padding:6vh 6vw 2vh 6vw;text-align:center;}}
</style></head><body>
{body}
<script>
// Piecewise scroll plan: each section scrolls linearly through its own height
// in its own budget, with holds at boundaries. Deterministic, no input needed.
const plan = {json.dumps(plan)};
const HOLD = {HOLD};
const secTops = plan.map((p, i) => document.getElementById('sec-' + i).offsetTop);
const start = performance.now();
function posAt(timeS) {{
  for (let i = 0; i < plan.length; i++) {{
    const a = plan[i].start;
    const scrollEnd = a + plan[i].scroll;
    const next = (i + 1 < plan.length) ? secTops[i + 1] : document.documentElement.scrollHeight - window.innerHeight;
    const span = Math.max(1, next - secTops[i] - (i + 1 < plan.length ? 0 : 0));
    if (timeS < scrollEnd) {{
      const f = Math.max(0, (timeS - a) / plan[i].scroll);
      return secTops[i] + f * Math.max(0, next - secTops[i]);
    }}
    if (timeS < scrollEnd + HOLD || i === plan.length - 1) return next;
  }}
  return document.documentElement.scrollHeight;
}}
function tick(now) {{
  window.scrollTo(0, posAt((now - start) / 1000));
  if ((now - start) / 1000 < {total:.1f}) requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);
</script>
</body></html>"""
    Path(out).write_text(page, encoding="utf-8")
    json.dump({"total": total, "plan": plan}, open(plan_out, "w"), indent=2)
    print(out, "total", round(total, 1), "s; sections:", [(p["label"], p["start"]) for p in plan])


if __name__ == "__main__":
    build()
