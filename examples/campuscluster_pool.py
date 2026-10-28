"""Work units of the Campus Cluster run of experiment 10 and who holds them, for examples/campuscluster_worker.sbatch.

Each unit (examples/campuscluster_unit.sh) writes its own files, so workers on different nodes never write the same
file. State lives in a pool directory on a shared file system (Lustre, mounted with flock): claims/<unit> holds the
claiming job id and its restart count, done/<unit> marks a finished unit, failed/<unit> counts failures. Every change
happens under one flock. A claim is stale, and the unit claimable again, when its job is no longer running or was
requeued since (secondary preempts by requeueing). Standard library only.

    python3 examples/campuscluster_pool.py POOL claim JOBID RESTARTS    # prints the unit claimed, or nothing
    python3 examples/campuscluster_pool.py POOL done|release|fail UNIT
    python3 examples/campuscluster_pool.py POOL status                  # counts; exit 0 while work remains
"""
from __future__ import annotations

import fcntl
from pathlib import Path
import subprocess
import sys

MODELS = ("qwen", "llama")
BASE = ("none", "first@0.75", "first@0.5", "first@0.25", "last@0.75", "last@0.5", "last@0.25", "llmlingua2@0.75",
        "llmlingua2@0.5", "llmlingua2@0.25", "no_desc")
VGC = ("vgc@0.95", "vgc@0.9", "vgc@0.8", "vgc@0.7", "vgc@0.5", "vgc_text@0.95", "vgc_text@0.9", "vgc_text@0.8",
       "vgc_text@0.7", "vgc_text@0.5", "drop_description", "drop_param_description", "drop_optional_property")
MAX_FAILURES = 3


def units():
    """[(unit, dependencies)] in priority order: scoring first (the longest chain), then everything it does not gate."""
    out = [(f"score_{m}", ()) for m in MODELS]
    out += [(f"drift_{m}", ()) for m in MODELS]
    out += [(f"base_{m}_{c}", ()) for c in BASE for m in MODELS]
    out += [(f"vgc_{m}_{c}", (f"score_{m}",)) for c in VGC for m in MODELS]
    out += [(f"peak_{m}", ()) for m in MODELS]
    every = tuple(u for u, _ in out)
    return out + [("rerun", every), ("check", every + ("rerun",))]


def job_state(job):
    """(state, restarts) of a Slurm job, or (None, None) when Slurm no longer knows it."""
    try:
        text = subprocess.run(["scontrol", "-o", "show", "job", job], capture_output=True, text=True).stdout
    except OSError:
        return None, None
    fields = dict(w.split("=", 1) for w in text.split() if "=" in w)
    return fields.get("JobState"), fields.get("Restarts")


def main(argv) -> int:
    pool, command, args = Path(argv[0]), argv[1], argv[2:]
    for sub in ("claims", "done", "failed"):
        (pool / sub).mkdir(parents=True, exist_ok=True)
    with (pool / "pool.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        done = {p.name for p in (pool / "done").iterdir()}
        failures = {p.name: len(p.read_text().splitlines()) for p in (pool / "failed").iterdir()}
        if command == "claim":
            job, restarts = args
            for unit, deps in units():
                if unit in done or failures.get(unit, 0) >= MAX_FAILURES or not all(d in done for d in deps):
                    continue
                claim = pool / "claims" / unit
                if claim.exists():
                    holder, held_restarts = (claim.read_text().split() + ["", ""])[:2]
                    state, now_restarts = job_state(holder)
                    if state == "RUNNING" and now_restarts == held_restarts and (holder, held_restarts) != (job, restarts):
                        continue  # held by a live worker
                claim.write_text(f"{job} {restarts}\n")
                print(unit)
                return 0
            return 0
        unit = args[0] if args else None
        if command == "done":
            (pool / "done" / unit).touch()
            (pool / "claims" / unit).unlink(missing_ok=True)
        elif command == "release":
            (pool / "claims" / unit).unlink(missing_ok=True)
        elif command == "fail":
            with (pool / "failed" / unit).open("a") as stream:
                stream.write(" ".join(args[1:]) + "\n")
            (pool / "claims" / unit).unlink(missing_ok=True)
        elif command == "status":
            names = [u for u, _ in units()]
            stuck = [u for u in names if u not in done and failures.get(u, 0) >= MAX_FAILURES]
            claims = sorted(p.name for p in (pool / "claims").iterdir())
            print(f"{len(done)}/{len(names)} done, {len(claims)} claimed {claims}, gave up on {stuck}")
            return 0 if len(done) + len(stuck) < len(names) else 1
        else:
            raise SystemExit(f"unknown command {command}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
