# provenance: author=devin; created=2026-12-01; source=session-work; purpose=verify local fight services and frozen-card state before screen capture; intent=production-serving
"""Preflight the live-capture environment.

This checks service health, required Ollama models/digests, scored environment
settings, and whether the frozen fight card is clean in git. It does not start
or stop services and does not run a fight.
"""

import json
import os
import subprocess
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_json(url: str, timeout: float = 5.0) -> tuple[int, dict]:
    """Fetch JSON from a local service and return status plus object."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status, json.load(resp)
    except Exception as exc:
        return 0, {"error": f"{type(exc).__name__}: {exc}"}


def read_env() -> dict:
    """Read non-secret scalar settings from the repo .env file."""
    out = {}
    path = os.path.join(ROOT, ".env")
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8", errors="replace"):
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.rstrip("\n").split("=", 1)
            if key in {"ROWS", "SEED", "PRESET", "TEAM", "OTARI_URL", "OLLAMA_URL_FROM_DOCKER"}:
                out[key] = value
    return out


def git_clean(paths: list[str]) -> bool:
    """Return True when all paths are clean in git."""
    proc = subprocess.run(["git", "status", "--short", *paths], cwd=ROOT, capture_output=True, text=True)
    return proc.returncode == 0 and not proc.stdout.strip()


def main() -> int:
    """Run capture preflight checks and print a compact report."""
    failures = []
    otari_status, otari = get_json("http://localhost:8000/api/v1/health")
    ollama_status, tags = get_json("http://localhost:11434/api/tags")
    print(f"otari /api/v1/health: {otari_status} {otari.get('status', otari.get('error', ''))}")
    print(f"ollama /api/tags: {ollama_status}")
    if otari_status != 200 or otari.get("status") != "healthy":
        failures.append("otari gateway is not healthy")
    if ollama_status != 200:
        failures.append("ollama is not reachable")

    models = tags.get("models", []) if isinstance(tags, dict) else []
    required = {
        "qwen2.5:3b": "357c53fb659c",
        "qwen2.5:7b": "845dbda0ea48",
    }
    for name, digest in required.items():
        hit = next((m for m in models if m.get("name") == name or m.get("model") == name), None)
        if not hit:
            failures.append(f"missing Ollama model {name}")
            print(f"model {name}: MISSING")
            continue
        got = (hit.get("digest") or "").replace("sha256:", "")
        ok = got.startswith(digest)
        print(f"model {name}: digest {'ok' if ok else 'MISMATCH'}")
        if not ok:
            failures.append(f"digest mismatch for {name}")

    env = read_env()
    print("env:", {k: env.get(k) for k in ("ROWS", "SEED", "PRESET", "TEAM")})
    if env.get("ROWS") != "50" or env.get("PRESET") != "medium":
        failures.append(".env is not ROWS=50 PRESET=medium")
    if env.get("SEED") not in {"999", "777"}:
        failures.append(".env SEED is not the submission/capture seed 999 or 777")

    clean = git_clean(["fight-card.md", "fight-card.json"])
    print("frozen card git-clean:", clean)
    if not clean:
        failures.append("fight-card.md/json currently differ from git")

    print("preflight:", "PASS" if not failures else "FAIL")
    for failure in failures:
        print(" -", failure)
    return 0 if not failures else 2


if __name__ == "__main__":
    raise SystemExit(main())
