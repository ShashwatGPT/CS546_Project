"""Check that this machine matches environment.lock.json before any run is started or resumed.

Every committed result was produced with one setting: the machine, the Ollama build and its server settings, the
exact model files (digests), the Python and package versions, the tokenizer revisions, and the committed code. A
resumed run must use the same one, or its rows would not be comparable with the rows already in the repo. This script
checks each of these and exits with status 1 on any difference, naming it. Standard library only.

    python3 examples/check_environment.py            # before examples/run_rotbench_noisy.sh (which calls it too)
    python3 examples/check_environment.py --lock environment.lock.campuscluster.json    # a separate setting (GPU)

A lock whose "machine" names a "gpu" instead of a "chip" is checked with nvidia-smi (GPU model, driver, CUDA); one
with "gpu_any_of" accepts any of those GPU types and checks the software only.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent


def sh(*cmd, cwd=ROOT):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True, cwd=cwd).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def get(base_url, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    with urlopen(base_url + path, data=data, timeout=30) as response:
        return json.loads(response.read())


def server_env(base_url="http://localhost:11434"):
    """Environment of the running `ollama serve` (a client cannot ask the server for it).

    Only this user's servers; on a shared node, the one whose OLLAMA_HOST port is the port of `base_url`."""
    pids = (sh("pgrep", "-u", str(os.getuid()), "-f", "ollama serve") or "").split()
    if not pids:
        return None
    envs = []
    for pid in pids:
        env = {}
        for word in (sh("ps", "eww", "-o", "command=", "-p", pid) or "").split():
            key, _, value = word.partition("=")
            if key.startswith("OLLAMA_"):
                env[key] = value
        envs.append(env)
    port = base_url.rstrip("/").rsplit(":", 1)[-1]
    matching = [e for e in envs if e.get("OLLAMA_HOST", "").rsplit(":", 1)[-1] == port]
    return (matching or envs)[0]


def gpu_info():
    """GPU model, driver and CUDA version of the visible GPUs (nvidia-smi), or None without one."""
    names = sh("nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader")
    if not names:
        return None
    header = sh("nvidia-smi") or ""
    cuda = header.split("CUDA Version:")[1].split()[0] if "CUDA Version:" in header else None
    gpus = sorted({tuple(x.strip() for x in line.split(",")) for line in names.splitlines()})
    return {"gpu": ", ".join(g[0] for g in gpus), "driver": ", ".join(g[1] for g in gpus), "cuda": cuda}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lock", default="environment.lock.json", help="Lock file of the setting (repo-relative)")
    args = parser.parse_args(argv)
    lock = json.loads((ROOT / args.lock).read_text())
    base_url = os.environ.get("OLLAMA_HOST_URL", "http://localhost:11434")
    problems, checks = [], []

    def check(name, expected, actual):
        checks.append((name, expected, actual))
        if expected != actual:
            problems.append(f"{name}: expected {expected!r}, found {actual!r}")

    machine = lock["machine"]
    if "gpu_any_of" in machine:  # mixed GPUs (user decision): any listed type; the GPU is recorded per unit instead
        gpu = (gpu_info() or {}).get("gpu")
        allowed = any(kind in (gpu or "") for kind in machine["gpu_any_of"])
        check("gpu", gpu if allowed else f"one of {machine['gpu_any_of']}", gpu)
    elif "gpu" in machine:
        gpu = gpu_info() or {}
        for key in ("gpu", "driver", "cuda"):
            check(key, machine[key], gpu.get(key))
    else:
        check("chip", machine["chip"], sh("sysctl", "-n", "machdep.cpu.brand_string"))
        memory = sh("sysctl", "-n", "hw.memsize")
        check("memory_bytes", machine["memory_bytes"], int(memory) if memory else None)

    try:
        check("ollama version", lock["ollama"]["version"], get(base_url, "/api/version").get("version"))
        tags = {m["name"]: m["digest"] for m in get(base_url, "/api/tags")["models"]}
        for model, digest in lock["ollama"]["models"].items():
            check(f"model {model}", digest, tags.get(model))
    except OSError as exc:
        problems.append(f"Ollama is not reachable at {base_url} ({exc}); start it as TODOs.md, section 0, says")
    env = server_env(base_url)
    if env is None:
        problems.append("no `ollama serve` process found, so its settings cannot be checked")
    else:
        for key, value in lock["ollama"]["server_env"].items():
            check(f"ollama serve {key}", value, env.get(key))

    py = lock["python"]
    check("runner python", py["runner"], sh(py["runner_path"], "-c", "import platform; print(platform.python_version())"))
    venv = ROOT / py["venv_path"]
    if not venv.exists():
        problems.append(f"{py['venv_path']} is missing; create it from requirements-baselines.txt")
    else:
        check("venv python", py["venv"], sh(str(venv), "-c", "import platform; print(platform.python_version())"))
        script = ("import importlib.metadata as m, json, sys; "
                  "print(json.dumps({p: m.version(p) for p in sys.argv[1:]}))")
        found = json.loads(sh(str(venv), "-c", script, *py["venv_packages"]) or "{}")
        for package, version in py["venv_packages"].items():
            check(f"venv {package}", version, found.get(package))

    hub = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface")) / "hub"
    for repo, revision in lock["hf_revisions"].items():
        folder = hub / ("models--" + repo.replace("/", "--"))
        ref = folder / "refs/main"
        check(f"HF {repo} (refs/main)", revision, ref.read_text().strip() if ref.exists() else None)

    git = lock["git"]
    check("git branch", git["branch"], sh("git", "rev-parse", "--abbrev-ref", "HEAD"))
    sh("git", "fetch", "-q", git["remote"])
    upstream = f"{git['remote']}/{git['branch']}"
    if args.lock == "environment.lock.json":
        behind = sh("git", "rev-list", "--count", f"HEAD..{upstream}")
        check("commits behind origin (pull first)", "0", behind)
    else:
        # A separate setting (e.g. Campus Cluster) commits its results while origin may get docs commits: only code,
        # data or this lock changed on origin since the common ancestor (HEAD...origin) means the run would differ.
        code = ("vgc", "examples", "data", args.lock)
        changed = sh("git", "diff", "--name-only", f"HEAD...{upstream}", "--", *code)
        check("vgc/ examples/ data/ lock changed on origin (pull first)", "", changed)
    dirty = sh("git", "status", "--porcelain", "--", "vgc", "examples", "data", "environment.lock.json", args.lock)
    check("uncommitted changes in vgc/ examples/ data/", "", dirty)

    for name, expected, actual in checks:
        print(f"{'ok ' if expected == actual else 'BAD'} {name}: {actual}")
    if problems:
        print(f"\nThe environment differs from {args.lock}, so a run here would not match the committed "
              "results:\n  - " + "\n  - ".join(problems), file=sys.stderr)
        return 1
    print(f"\nEnvironment matches {args.lock}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
