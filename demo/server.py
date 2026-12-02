"""quorum service: a small web front for the real cleaning pipeline.

Run from the repo root:  uv run python demo/server.py
Serves http://localhost:8090 — upload a CSV, watch the team's stages decide it
live, download the cleaned file. Same prompts, same models, same Otari gateway
as `make clean`; nothing is simulated.

Replay mode:  uv run python demo/server.py --replay
Serves a recorded fight (demo/replay/: messy.csv, team.clean.csv, calls.jsonl)
with no Ollama or Otari needed — the feed streams the run's real 685 calls,
labeled "replay" in the health pills. Uploads are ignored in replay mode.

Endpoints:
  GET  /api/health            -> {otari, ollama, team}
  POST /api/clean?name=x.csv  -> {run_id}          (raw CSV body)
  GET  /api/runs/<id>         -> status + streamed call feed
  GET  /api/runs/<id>/result  -> per-cell diff + summary
  GET  /api/runs/<id>/clean.csv
"""

from __future__ import annotations

import csv
import io
import json
import threading
import time
import uuid
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO = Path(__file__).resolve().parent
DATA = DEMO / "data"
STATIC = DEMO / "static"
DATA.mkdir(exist_ok=True)

import sys

sys.path.insert(0, str(ROOT))

from fightnight.config import Settings  # noqa: E402
from fightnight.otari import Otari, OtariError  # noqa: E402
from fightnight.pipeline import run_team  # noqa: E402
from fightnight.referee import load_sample, read_any_csv  # noqa: E402
from fightnight.team import load_team  # noqa: E402

RUNS: dict[str, dict] = {}
REPLAY_DIR = DEMO / "replay"
REPLAY = False


def _settings():
    import os

    os.chdir(ROOT)
    return Settings.load()


def _health() -> dict:
    if REPLAY:
        return {"team": "team-quorum.yml", "otari": "replay",
                "ollama": "replay"}
    s = _settings()
    state = {"team": str(s.team_path), "otari": "down", "ollama": "unknown"}
    try:
        Otari(s.otari_url).wait_healthy(seconds=3)
        state["otari"] = "up"
    except Exception:
        pass
    try:
        from fightnight import ollama

        state["ollama"] = ollama.version(s.ollama_url)
    except Exception:
        state["ollama"] = "down"
    return state


def _stage_owners(team) -> dict[str, str]:
    owners = {}
    for st in team.stages:
        if st.type == "vote" and st.column:
            owners[st.column] = st.name
    # quorum-fast: no per-column vote seats — the repair stage is the only
    # cell-modifying stage, so every cell diff belongs to it.
    if not owners and any(st.name == "repair" for st in team.stages):
        owners["*"] = "repair"
    return owners


def _run_clean(run_id: str, csv_path: Path) -> None:
    run = RUNS[run_id]
    try:
        s = _settings()
        team = load_team(s.team_path)
        sample = load_sample()
        otari = Otari(s.otari_url, s.master_key)
        otari.wait_healthy(seconds=10)
        rows, columns, delimiter = read_any_csv(csv_path)
        run.update(status="running", columns=columns, rows_in=len(rows), t0=time.time())

        # same id-assignment rule as clean_file: exact dupes share an id.
        # rows matching the corruptor's junk shapes get an empty id, exactly
        # as they do inside a real fight, so the drops stage sees them.
        data_cols = [c for c in columns if c != "id"]

        def _junk_shape(r) -> bool:
            vals = [str(r.get(c, "")).strip() for c in data_cols]
            if vals and all(v == c for v, c in zip(vals, data_cols)):
                return True  # fake header row: every cell repeats its column name
            if vals and all(v == "---" for v in vals):
                return True  # dash filler row
            if str(r.get("vendor", "")).strip().upper() == "TOTAL":
                return True  # spreadsheet total row
            return False

        seen, n = {}, 0
        for r in rows:
            cells = tuple(str(r.get(c, "")).strip() for c in columns)
            if not any(cells) or _junk_shape(r):
                r["id"] = ""
                continue
            if cells not in seen:
                n += 1
                seen[cells] = f"R{n:05d}"
            r["id"] = seen[cells]

        def on_call(c):
            run["calls"].append(asdict(c))
            run["calls_done"] = len(run["calls"])

        cleaned, stages = run_team(
            team, [dict(r) for r in rows], sample,
            lambda m, msgs, mt: otari.chat(s.key_team, m, msgs, mt, s.timeout_seconds),
            on_call,
        )
        run["stages"] = [asdict(st) for st in stages]
        run["seconds"] = round(sum(c["seconds"] for c in run["calls"]), 1)

        # write cleaned csv (drop the synthesized id unless it was already there)
        had_id = "id" in columns
        out_cols = columns if had_id else [c for c in columns if c != "id"]
        out_path = DATA / f"{run_id}.clean.csv"
        with out_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore", delimiter=delimiter)
            w.writeheader()
            for r in cleaned:
                w.writerow({c: r.get(c, "") for c in out_cols})
        run["out_csv"] = str(out_path)

        diffs, dropped = _diff_result(rows, cleaned, columns, _stage_owners(team))
        run.update(status="done", diff=diffs, dropped=dropped,
                   rows_out=len(cleaned), elapsed=round(time.time() - run["t0"], 1))
        if not had_id:
            for r in cleaned:
                r.pop("id", None)
        run["cleaned"] = cleaned
        run["messy"] = rows
    except Exception as e:
        run.update(status="error", error=str(e), elapsed=round(time.time() - run.get("t0", time.time()), 1))


def _diff_result(rows: list[dict], cleaned: list[dict], columns: list[str],
                 owners: dict[str, str]) -> tuple[list[dict], list[dict]]:
    """Per-cell diff + dropped-copy count, keyed by id."""
    messy_by_id: dict[str, list[dict]] = {}
    for r in rows:
        messy_by_id.setdefault(r.get("id", ""), []).append(r)
    clean_by_id: dict[str, list[dict]] = {}
    for r in cleaned:
        clean_by_id.setdefault(r.get("id", ""), []).append(r)
    diffs, dropped = [], []
    for rid, group in messy_by_id.items():
        kept = len(clean_by_id.get(rid, []))
        if kept < len(group):
            dropped.append({"id": rid, "copies": len(group) - kept})
    for r in cleaned:
        rid = r.get("id", "")
        before = messy_by_id.get(rid, [{}])[0]
        for col in columns:
            if col == "id":
                continue
            b, a = str(before.get(col, "")), str(r.get(col, ""))
            if a != b:
                diffs.append({"id": rid, "column": col, "before": b, "after": a,
                              "stage": owners.get(col, owners.get("*", "clean"))})
    return diffs, dropped


def _read_csv(path: Path) -> tuple[list[dict], list[str]]:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    rd = csv.DictReader(io.StringIO(text))
    return [dict(r) for r in rd], list(rd.fieldnames or [])


def _run_replay(run_id: str) -> None:
    """Serve the recorded fight: stream its real call feed, then its real result."""
    run = RUNS[run_id]
    try:
        rows, columns = _read_csv(REPLAY_DIR / "messy.csv")
        cleaned, _ = _read_csv(REPLAY_DIR / "team.clean.csv")
        calls = [json.loads(l) for l in (REPLAY_DIR / "calls.jsonl").open()]
        run.update(status="running", columns=columns, rows_in=len(rows),
                   t0=time.time())
        for c in calls:
            run["calls"].append(c)
            run["calls_done"] = len(run["calls"])
            time.sleep(0.09)  # ~60s of feed for 685 calls
        team = load_team(ROOT / "team-quorum.yml")
        diffs, dropped = _diff_result(rows, cleaned, columns, _stage_owners(team))
        run["seconds"] = round(sum(c["seconds"] for c in calls), 1)
        out_path = DATA / f"{run_id}.clean.csv"
        out_path.write_bytes((REPLAY_DIR / "team.clean.csv").read_bytes())
        run["out_csv"] = str(out_path)
        run.update(status="done", diff=diffs, dropped=dropped,
                   rows_out=len(cleaned), cleaned=cleaned, messy=rows,
                   elapsed=round(time.time() - run["t0"], 1))
    except Exception as e:
        run.update(status="error", error=str(e),
                   elapsed=round(time.time() - run.get("t0", time.time()), 1))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path: Path, ctype: str):
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/" or path == "/index.html":
            return self._file(STATIC / "index.html", "text/html; charset=utf-8")
        if path == "/app.js":
            return self._file(STATIC / "app.js", "text/javascript; charset=utf-8")
        if path == "/styles.css":
            return self._file(STATIC / "styles.css", "text/css; charset=utf-8")
        if path == "/api/health":
            return self._json(_health())
        if path.startswith("/api/runs/"):
            parts = path.split("/")
            run_id = parts[3]
            run = RUNS.get(run_id)
            if not run:
                return self._json({"error": "no such run"}, 404)
            if len(parts) == 4:
                return self._json({k: v for k, v in run.items()
                                   if k not in ("cleaned", "messy", "diff")})
            if parts[4] == "result":
                if run["status"] != "done":
                    return self._json({"status": run["status"]}, 202)
                return self._json({
                    "columns": run["columns"], "rows_in": run["rows_in"],
                    "rows_out": run["rows_out"], "diff": run["diff"],
                    "dropped": run["dropped"], "seconds": run["seconds"],
                    "elapsed": run["elapsed"], "calls": run["calls_done"],
                    "messy": run["messy"], "cleaned": run["cleaned"],
                })
            if parts[4] == "clean.csv":
                return self._file(Path(run["out_csv"]), "text/csv; charset=utf-8")
        return self._json({"error": "not found"}, 404)

    def do_POST(self):
        path = self.path.split("?")[0]
        if path == "/api/clean":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            name = "upload.csv"
            if "?" in self.path:
                for kv in self.path.split("?", 1)[1].split("&"):
                    if kv.startswith("name="):
                        name = kv.split("=", 1)[1].split("/")[-1].split("\\")[-1]
            run_id = uuid.uuid4().hex[:10]
            csv_path = DATA / f"{run_id}_{name}"
            csv_path.write_bytes(body)
            RUNS[run_id] = {"status": "queued", "name": name, "calls": [],
                            "calls_done": 0, "stages": []}
            if REPLAY:
                threading.Thread(target=_run_replay, args=(run_id,), daemon=True).start()
            else:
                threading.Thread(target=_run_clean, args=(run_id, csv_path), daemon=True).start()
            return self._json({"run_id": run_id})
        return self._json({"error": "not found"}, 404)


if __name__ == "__main__":
    REPLAY = "--replay" in sys.argv
    port = 8090
    mode = "replay of recorded fight" if REPLAY else "live pipeline"
    print(f"quorum service on http://localhost:{port} [{mode}]")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
