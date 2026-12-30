#!/usr/bin/env python3
"""One command for the whole local agent: set up, start the servers, open the chat.

    ./start.sh        macOS / Linux
    start.bat         Windows

What it does, in order (each step is skipped when already done):
  1. Python envs: .venv (agent + model runtime) and .venv-backend (clinic backend).
  2. Clinic backend on SQLite (local_agent/clinic_test.db, seeded with the README test accounts),
     unless a backend already answers at http://127.0.0.1:8000 or --clinic-url is given.
  3. Model server. Apple Silicon Mac: MLX. Windows / Linux: a prebuilt llama.cpp server.
     Model files are pinned and checked with sha256.
  4. The chat (agent.py). Closing the chat stops the servers this script started.

Only the Python standard library is used here, so this file runs before anything is installed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BACKEND = REPO / "backend"
LOGS = HERE / "logs"
CACHE = Path(os.environ.get("CLINIC_AGENT_CACHE", Path.home() / ".cache" / "clinic-local-agent"))
WIN = os.name == "nt"
SYSTEM = platform.system()                                   # Darwin / Linux / Windows
ARCH = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "arm64",
        "aarch64": "arm64"}.get(platform.machine().lower(), platform.machine().lower())

# ---- pinned downloads -------------------------------------------------------------------
MLX_REPO, MLX_REVISION = "mlx-community/Qwen3.5-4B-4bit", "0e7ffd5c629ef7719d4cbc04069232580bfa9d9c"

GGUF_NAME = "Qwen3.5-4B-Q4_K_M.gguf"
GGUF_URL = ("https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF/resolve/"
            "8d43d974efc48399cb58957ad49c8b26bf5a109c/" + GGUF_NAME)
GGUF_SHA256 = "217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14"

LLAMA_TAG = "b13810"
LLAMA_BUILDS = {  # (system, arch, build) -> (release asset, sha256)
    ("Darwin", "arm64", "cpu"): ("llama-b13810-bin-macos-arm64.tar.gz",
                                 "cd053a6d0989273f9527c96f09f9de423dabf3940d7a9f6f1572f6f0f812c192"),
    ("Linux", "x86_64", "cpu"): ("llama-b13810-bin-ubuntu-x64.tar.gz",
                                 "b706b790b13ab9320bcfe9e1c6ea9c7d0bd67b9f29d6859cb7fa708b3fa6438d"),
    ("Linux", "x86_64", "vulkan"): ("llama-b13810-bin-ubuntu-vulkan-x64.tar.gz",
                                    "844df871a1cf1a080d92d61318f2ce6608589b24d2585fd34e65ae47c57093d9"),
    ("Linux", "arm64", "cpu"): ("llama-b13810-bin-ubuntu-arm64.tar.gz",
                                "17571bc337de55b5fed9cb158ef2a4941b4cd63e9094097d6dc6e392bde15111"),
    ("Windows", "x86_64", "cpu"): ("llama-b13810-bin-win-cpu-x64.zip",
                                   "569042e4175c4c478a426aed1d6493c658fe41ae4217b60791125d998faa8e88"),
    ("Windows", "x86_64", "vulkan"): ("llama-b13810-bin-win-vulkan-x64.zip",
                                      "7850b6925a12084c97f459ef95c710d979319f3fa1975d5f10f797418b9eb87a"),
    ("Windows", "arm64", "cpu"): ("llama-b13810-bin-win-cpu-arm64.zip",
                                  "f0e141d5580350070eb6a6473aac0a9a7ec62756a0bcaeec46eb73b83289ed28"),
}

NO_THINKING = '{"enable_thinking": false}'
CHILDREN: list[subprocess.Popen] = []


# ---- small helpers ----------------------------------------------------------------------
def say(msg: str) -> None:
    print(f"[start] {msg}", flush=True)


def die(msg: str) -> None:
    print(f"\n[start] ERROR: {msg}", file=sys.stderr, flush=True)
    sys.exit(1)


def child_env(**extra: str) -> dict:
    env = os.environ.copy()
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    env.update(extra)
    return env


def venv_python(venv: Path) -> Path:
    return venv / ("Scripts/python.exe" if WIN else "bin/python")


def uv_exe() -> str | None:
    return os.environ.get("UV") or shutil.which("uv")


def ensure_venv(venv: Path, requirements: Path) -> Path:
    """Create the env and install requirements; skip when the requirements did not change."""
    py = venv_python(venv)
    stamp = venv / ".installed"
    want = hashlib.sha256(requirements.read_bytes()).hexdigest()
    if py.exists() and stamp.exists() and stamp.read_text().strip() == want:
        return py
    say(f"Installing Python packages into {venv.name} (1-3 minutes the first time)...")
    uv = uv_exe()
    if uv:
        if not py.exists():
            subprocess.run([uv, "venv", str(venv), "--python", "3.12", "-q"], check=True)
        subprocess.run([uv, "pip", "install", "--python", str(py), "-q", "-r", str(requirements)],
                       check=True)
    else:  # no uv: use the Python running this script (needs 3.10–3.13)
        if not py.exists():
            subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        subprocess.run([str(py), "-m", "pip", "install", "-q", "-r", str(requirements)], check=True)
    stamp.write_text(want)
    return py


def pick_port(preferred: int) -> int:
    with socket.socket() as s:
        if not WIN:  # so a port still in TIME_WAIT from the last run counts as free (servers reuse it)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            s.bind(("127.0.0.1", 0))
            return s.getsockname()[1]


def get_json(url: str, timeout: float = 2):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError):
        return None


def start(name: str, cmd: list, env: dict, cwd: Path | None = None) -> subprocess.Popen:
    LOGS.mkdir(exist_ok=True)
    log = open(LOGS / f"{name}.log", "w", encoding="utf-8")
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WIN else {"start_new_session": True}
    p = subprocess.Popen([str(c) for c in cmd], cwd=cwd, env=env, stdout=log,
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **kw)
    CHILDREN.append(p)
    return p


def wait_ready(name: str, url: str, proc: subprocess.Popen, timeout: int) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            tail = (LOGS / f"{name}.log").read_text(encoding="utf-8", errors="replace")[-1500:]
            die(f"{name} stopped right after starting. End of the log ({LOGS / (name + '.log')}):\n{tail}")
        if get_json(url) is not None:
            return
        time.sleep(1)
    die(f"{name} was not ready after {timeout} seconds. See the log: {LOGS / (name + '.log')}")


def stop_children() -> None:
    for p in CHILDREN:
        if p.poll() is None:
            p.terminate()
    for p in CHILDREN:
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url: str, dest: Path, sha256: str) -> Path:
    """Download with resume and a progress line, then check sha256 (once; a stamp remembers it)."""
    ok = dest.with_name(dest.name + ".sha256ok")
    if dest.exists() and ok.exists() and ok.read_text().strip() == sha256:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        part = dest.with_name(dest.name + ".part")
        have = part.stat().st_size if part.exists() else 0
        req = urllib.request.Request(url, headers={"User-Agent": "clinic-local-agent",
                                                   **({"Range": f"bytes={have}-"} if have else {})})
        with urllib.request.urlopen(req, timeout=60) as r:
            if have and r.status != 206:      # server ignored the range: start again
                have = 0
            total = have + int(r.headers.get("Content-Length") or 0)
            with open(part, "ab" if have else "wb") as f:
                done, last = have, 0.0
                while block := r.read(1 << 20):
                    f.write(block)
                    done += len(block)
                    if time.time() - last > 1:
                        pct = f"{100 * done / total:5.1f}%" if total else ""
                        print(f"\r[start]   {dest.name}: {done / 1e9:.2f}/{total / 1e9:.2f} GB {pct}",
                              end="", flush=True)
                        last = time.time()
        print()
        part.replace(dest)
    say(f"Checking the sha256 of {dest.name}...")
    if sha256_file(dest) != sha256:
        dest.unlink()
        die(f"{dest.name} downloaded wrong (sha256 does not match). Run again to download it again.")
    ok.write_text(sha256)
    return dest


def extract(archive: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as z:
            z.extractall(dest)
    else:
        with tarfile.open(archive) as t:
            try:
                t.extractall(dest, filter="data")
            except TypeError:                 # Python without extraction filters
                t.extractall(dest)


# ---- the three parts --------------------------------------------------------------------
def start_backend(args) -> str:
    if args.clinic_url:
        return args.clinic_url.rstrip("/")
    if isinstance(get_json("http://127.0.0.1:8000/doctors/"), list):
        say("A clinic backend is already running at http://127.0.0.1:8000; using it.")
        return "http://127.0.0.1:8000"
    if not (BACKEND / "app" / "main.py").exists():
        die("No backend/ folder. The agent needs the backend code from the final_project branch:\n"
            "    git switch final_project")

    py = ensure_venv(HERE / ".venv-backend", REPO / "requirements.txt")
    db = HERE / "clinic_test.db"
    if args.reset_db and db.exists():
        db.unlink()

    def env_for(path: Path) -> dict:
        return child_env(
            DATABASE_URL=f"sqlite:///{path.as_posix()}",
            GOOGLE_API_KEY="not-used-by-the-local-agent",
            SECRET_KEY=secrets.token_hex(16), ALGORITHM="HS256", ACCESS_TOKEN_EXPIRE_MINUTES="60",
            REDIS_URL="redis://127.0.0.1:1/0",           # no Redis: the backend skips its cache
            FRONTEND_URL="http://localhost:3000")

    if not db.exists():
        say("Creating the SQLite database with sample data (test accounts in the main README)...")
        tmp = db.with_name(db.name + ".tmp")
        tmp.unlink(missing_ok=True)
        env = env_for(tmp)
        LOGS.mkdir(exist_ok=True)
        with open(LOGS / "seed.log", "w", encoding="utf-8") as log:
            subprocess.run([str(py), "-c", "from app.database import Base, engine; import app.models; "
                                           "Base.metadata.create_all(bind=engine)"],
                           cwd=BACKEND, env=env, check=True, stdout=log, stderr=subprocess.STDOUT)
            subprocess.run([str(py), "-m", "app.create_initial_admin"],
                           cwd=BACKEND, env=env, check=True, stdout=log, stderr=subprocess.STDOUT)
        tmp.replace(db)

    port = pick_port(8000)
    proc = start("backend", [py, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
                             "--port", port], env_for(db), cwd=BACKEND)
    url = f"http://127.0.0.1:{port}"
    say(f"Starting the clinic backend at {url} ...")
    wait_ready("backend", url + "/doctors/", proc, timeout=90)
    return url


def start_llm(args, agent_py: Path) -> tuple[str, str]:
    engine = args.engine
    if engine == "auto":
        engine = "mlx" if (SYSTEM == "Darwin" and ARCH == "arm64") else "llamacpp"
    port = pick_port(8080)
    free_gb = shutil.disk_usage(Path.home()).free / 1e9
    if free_gb < 5:
        say(f"Warning: only {free_gb:.1f} GB of disk space left; the model needs about 3 GB.")

    if engine == "mlx":
        say(f"Model: {MLX_REPO} (MLX). The first run downloads about 2.9 GB...")
        out = subprocess.run([str(agent_py), "-c",
                              "from huggingface_hub import snapshot_download as s; "
                              f"print(s('{MLX_REPO}', revision='{MLX_REVISION}'))"],
                             check=True, stdout=subprocess.PIPE, text=True, env=child_env())
        model = out.stdout.strip().splitlines()[-1]
        cmd = [agent_py, "-m", "mlx_lm.server", "--model", model, "--host", "127.0.0.1",
               "--port", port, "--chat-template-args", NO_THINKING, "--log-level", "WARNING"]
    else:
        build = os.environ.get("LLAMA_BUILD", "cpu")
        key = (SYSTEM, ARCH, build)
        if key not in LLAMA_BUILDS:
            die(f"No llama.cpp build for {SYSTEM}/{ARCH}/{build}. "
                f"Available: {sorted(set(k[:2] for k in LLAMA_BUILDS))}")
        asset, sha = LLAMA_BUILDS[key]
        say(f"Model: {GGUF_NAME} on llama.cpp {LLAMA_TAG} ({build}).")
        archive = download(f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/{asset}",
                           CACHE / "llama.cpp" / asset, sha)
        bin_dir = CACHE / "llama.cpp" / asset.split(".")[0]
        exe_name = "llama-server.exe" if WIN else "llama-server"
        if not any(bin_dir.rglob(exe_name)):
            extract(archive, bin_dir)
        server = next(bin_dir.rglob(exe_name))
        gguf = download(GGUF_URL, CACHE / "models" / GGUF_NAME, GGUF_SHA256)
        model = "qwen3.5-4b"
        cmd = [server, "-m", gguf, "--host", "127.0.0.1", "--port", port, "--jinja", "-c", "8192",
               "--alias", model, "--chat-template-kwargs", NO_THINKING]

    proc = start("model", cmd, child_env())
    url = f"http://127.0.0.1:{port}/v1"
    say(f"Starting the model server at {url} (loading takes 10-60 seconds)...")
    wait_ready("model", url + "/models", proc, timeout=600)
    return url, model


def main() -> None:
    p = argparse.ArgumentParser(description="Set up and run the local clinic agent in one command.")
    p.add_argument("--engine", choices=["auto", "mlx", "llamacpp"], default="auto",
                   help="auto: MLX on Apple Silicon, llama.cpp elsewhere")
    p.add_argument("--clinic-url", help="use the backend already running at this URL (e.g. the Docker one)")
    p.add_argument("--reset-db", action="store_true", help="delete and recreate the sample SQLite database")
    p.add_argument("--serve-only", action="store_true",
                   help="only start the model and the backend, no chat (Ctrl+C to stop)")
    args, agent_args = p.parse_known_args()

    # Closing the terminal (SIGHUP) or a kill (SIGTERM) must also stop the servers we start.
    def on_signal(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGINT, signal.default_int_handler)
    for name in ("SIGTERM", "SIGHUP", "SIGBREAK"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), on_signal)

    say(f"Machine: {SYSTEM} {ARCH}, Python {platform.python_version()}")
    try:
        agent_py = ensure_venv(HERE / ".venv", HERE / "requirements.txt")
        clinic_url = start_backend(args)
        llm_url, model = start_llm(args, agent_py)
        say("Ready.\n")
        if args.serve_only:
            print(f"  Model API (OpenAI-compatible): {llm_url}   model = {model}\n"
                  f"  Clinic backend:                {clinic_url}\n  Press Ctrl+C to stop.")
            while all(c.poll() is None for c in CHILDREN):
                time.sleep(1)
            return
        subprocess.call([str(agent_py), str(HERE / "agent.py"), "--llm-url", llm_url,
                         "--model", model, "--clinic-url", clinic_url, *agent_args],
                        env=child_env())
    except KeyboardInterrupt:
        pass
    except subprocess.CalledProcessError as e:
        die(f"command failed: {' '.join(map(str, e.cmd))}")
    finally:
        for name in ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK"):   # don't stop half-way through
            if hasattr(signal, name):
                signal.signal(getattr(signal, name), signal.SIG_IGN)
        if CHILDREN:
            say("Stopping the servers started here...")
            stop_children()


if __name__ == "__main__":
    main()
