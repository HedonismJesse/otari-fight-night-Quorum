const $ = (id) => document.getElementById(id);
const STAGES = ["drops", "drops-recheck", "drops-recheck2", "repair"];

async function health() {
  try {
    const h = await (await fetch("/api/health")).json();
    $("pill-otari").textContent = `otari ${h.otari}`;
    $("pill-otari").className = "pill " + (h.otari === "up" ? "ok" : "bad");
    $("pill-ollama").textContent = `ollama ${h.ollama === "down" ? "down" : "up"}`;
    $("pill-ollama").className = "pill " + (h.ollama === "down" ? "bad" : "ok");
    $("foot-team").textContent = h.team.split("/").pop();
  } catch {
    $("pill-otari").textContent = "service down";
    $("pill-otari").className = "pill bad";
  }
}

const dz = $("dz-inner"), fi = $("file-input");
dz.onclick = () => fi.click();
dz.ondragover = (e) => { e.preventDefault(); dz.classList.add("drag"); };
dz.ondragleave = () => dz.classList.remove("drag");
dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove("drag"); upload(e.dataTransfer.files[0]); };
fi.onchange = () => upload(fi.files[0]);

let runId = null, poller = null;

async function upload(file) {
  if (!file) return;
  $("console").classList.remove("hidden");
  $("result").classList.add("hidden");
  $("console-title").textContent = `cleaning ${file.name}`;
  $("feed").innerHTML = `<div class="line"><span class="pulse">▸ uploaded, starting pipeline…</span></div>`;
  renderStageBar([]);
  $("console").scrollIntoView({ behavior: "smooth" });
  const res = await fetch(`/api/clean?name=${encodeURIComponent(file.name)}`, { method: "POST", body: file });
  const { run_id, error } = await res.json();
  if (error) { $("console-title").textContent = error; return; }
  runId = run_id;
  poller = setInterval(poll, 900);
  poll();
}

function renderStageBar(seen) {
  const bar = $("stage-bar");
  bar.innerHTML = "";
  const current = seen.length ? seen[seen.length - 1] : null;
  for (const s of STAGES) {
    const chip = document.createElement("span");
    chip.className = "stage-chip";
    if (seen.includes(s)) chip.classList.add(seen[seen.length - 1] === s ? "active" : "done");
    chip.textContent = s;
    bar.appendChild(chip);
  }
  return current;
}

async function poll() {
  const run = await (await fetch(`/api/runs/${runId}`)).json();
  if (run.status === "queued") return;
  const calls = run.calls || [];
  const seenStages = [...new Set(calls.map(c => c.stage))];
  renderStageBar(seenStages);
  const feed = $("feed");
  feed.innerHTML = "";
  calls.forEach((c, i) => {
    feed.innerHTML += `<div class="line"><span class="n">${i + 1}</span>
      <span class="st">${c.stage}</span><span class="md">${c.model.replace("ollama:", "")}</span>
      <span class="rw">${c.rows_in} rows</span><span class="sc">${c.seconds.toFixed(1)}s</span></div>`;
  });
  if (run.status === "running")
    feed.innerHTML += `<div class="line"><span class="pulse">▸ ${calls.length ? "next call…" : "starting…"}</span></div>`;
  feed.scrollTop = feed.scrollHeight;
  $("console-meta").textContent =
    `${calls.length} requests · ${(run.seconds || calls.reduce((a, c) => a + c.seconds, 0)).toFixed(0)}s model time`;
  if (run.status === "done" || run.status === "error") {
    clearInterval(poller);
    if (run.status === "error") {
      $("console-title").textContent = `failed: ${run.error}`;
    } else {
      $("console-title").textContent = `cleaned in ${run.elapsed}s wall · ${run.calls_done} requests`;
      showResult();
    }
  }
}

async function showResult() {
  const r = await (await fetch(`/api/runs/${runId}/result`)).json();
  $("result").classList.remove("hidden");
  $("result-meta").textContent =
    `${r.rows_in} → ${r.rows_out} rows · ${r.calls} requests · ${r.seconds}s model time`;
  $("download-btn").href = `/api/runs/${runId}/clean.csv`;
  $("download-btn").download = "clean.csv";
  const nCells = r.diff.length, nDrop = r.dropped.reduce((a, d) => a + d.copies, 0);
  const byStage = {};
  r.diff.forEach(d => { byStage[d.stage] = (byStage[d.stage] || 0) + 1; });
  $("diff-summary").innerHTML =
    `<b>${nCells}</b> cells repaired` + (nDrop ? ` · <b>${nDrop}</b> duplicate/junk rows removed` : "") +
    ` · ` + Object.entries(byStage).map(([s, n]) => `${s}: ${n}`).join(" · ");
  const cols = r.columns.filter(c => c !== "id");
  const totalById = {}, dropById = {};
  (r.messy || []).forEach(row => { const i = row.id || ""; totalById[i] = (totalById[i] || 0) + 1; });
  r.dropped.forEach(d => { dropById[d.id] = (dropById[d.id] || 0) + d.copies; });
  const keptById = {};
  Object.keys(totalById).forEach(i => { keptById[i] = totalById[i] - (dropById[i] || 0); });
  const changed = {};
  r.diff.forEach(d => { changed[`${d.id}|${d.column}`] = d; });
  let html = "<tr><th>id</th>" + cols.map(c => `<th>${c}</th>`).join("") + "</tr>";
  const seenCount = {};
  (r.messy || []).forEach(row => {
    const id = row.id || "";
    const idx = (seenCount[id] = (seenCount[id] || 0) + 1);
    const isDroppedCopy = idx > (keptById[id] ?? 1);
    html += `<tr${isDroppedCopy ? ' class="row-dropped"' : ""}><td>${id || "—"}</td>` +
      cols.map(c => {
        const d = changed[`${id}|${c}`];
        return d ? `<td class="changed" title="${esc(d.before)} → ${esc(d.after)} [${d.stage}]">${esc(d.after)}<span class="delta"> was ${esc(d.before)}</span></td>`
                 : `<td>${esc(row[c] ?? "")}</td>`;
      }).join("") + "</tr>";
  });
  $("diff-table").innerHTML = html;
  $("result").scrollIntoView({ behavior: "smooth" });
}

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// open a run started elsewhere (shareable link): /?run=<id>
const qrun = new URLSearchParams(location.search).get("run");
if (qrun) {
  runId = qrun;
  $("console").classList.remove("hidden");
  $("result").classList.add("hidden");
  $("console-title").textContent = "cleaning…";
  $("feed").innerHTML = `<div class="line"><span class="pulse">▸ attached to run ${qrun}…</span></div>`;
  renderStageBar([]);
  $("console").scrollIntoView({ behavior: "smooth" });
  poller = setInterval(poll, 900);
  poll();
}

health();
setInterval(health, 30000);
