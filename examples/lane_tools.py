"""Helpers of the ICRN lanes (lanes/README.md): the lane side (examples/lane_worker.sh) and the coordinator side
(the Campus Cluster session, which owns the pool). Standard library only.

Lane side (run in the lane's clone, on the lane's branch):
    python3 examples/lane_tools.py next <lane>               the next unit of lanes/<lane>/queue.txt to run ("" if none)
    python3 examples/lane_tools.py preflight <unit>          Ollama version and the unit's model digest against the lock
    python3 examples/lane_tools.py calibrate <lane> <key>    25 MetaTool + 25 BFCL `none` tasks against the committed rows
    python3 examples/lane_tools.py meta <lane> <unit>        this unit's run_meta entries -> runs_offload/<lane>/meta/

Coordinator side (run in the Campus Cluster checkout of shashwat_runs, after `git fetch origin`):
    python3 examples/lane_tools.py report                    every lane: check-in, calibration, units done / running / queued
    python3 examples/lane_tools.py harvest <pool>            copy finished, checked units from origin/<lane> into the tree
                                                             (staged) and print them; the caller commits and marks done
    python3 examples/lane_tools.py allot <pool> <lane> <unit>...     add units to a lane's queue, mark them offloaded
    python3 examples/lane_tools.py takeback <pool> <lane> <unit>...  remove not-started units from a lane's queue
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from examples import campuscluster_pool as pool_module  # noqa: E402

LANES = ("Atharva_ICRN", "Ishwar_ICRN", "Anushka_ICRN")
MODEL = {"qwen": "qwen2.5:7b-instruct-q8_0", "llama": "llama3.1:8b-instruct-q8_0"}
MAIN = {"metatool": "selection", "bfcl": "arguments", "rotbench": "cf", "rotbench_noisy": "cf"}
CALIBRATION = ("metatool", "bfcl")  # 25 tasks each of `none`; run-to-run noise is under 1% of verdicts on both
CALIBRATION_MIN = 47  # of 50 verdicts equal to the committed rows; fewer means the setup differs, not noise
MAX_FAILURES = 2
KEEP = "token repeat limit reached"  # a failure a rerun reproduces exactly; the row stays, scored as wrong


def git(*args, check=True):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=check, cwd=ROOT).stdout


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def key_of(unit):
    return unit.split("_")[1]


def queue(lane, text=None):
    text = (ROOT / "lanes" / lane / "queue.txt").read_text() if text is None else text
    return [line.split()[0] for line in text.splitlines() if line.strip() and not line.startswith("#")]


def events(text):
    """progress.txt lines: `<UTC time> <EVENT> <unit or key> <detail...>`."""
    return [line.split(None, 3) for line in text.splitlines() if len(line.split()) >= 2]


def having(rows, event):
    return [r[2] for r in rows if r[1] == event and len(r) > 2]


def result_paths(lane, unit):
    """What a lane commits for a unit: the unit's files except run_meta.json (kept as a per-unit copy), and its log."""
    paths = [p for p in pool_module.unit_paths(unit) if not p.endswith("run_meta.json")]
    extra = [f"runs_offload/{lane}/logs/units/{unit}.log"]
    if unit.startswith("nr_"):
        extra.append(f"runs_offload/{lane}/meta/{unit}.json")
    return paths, extra


# ---- lane side -------------------------------------------------------------------------------------------------------

def next_unit(lane):
    rows = events((ROOT / "lanes" / lane / "progress.txt").read_text())
    done, failed = set(having(rows, "DONE")), having(rows, "FAILED")
    for unit in queue(lane):
        if unit not in done and failed.count(unit) < MAX_FAILURES:
            print(unit)
            return 0
    return 0


def preflight(unit):
    lock = json.loads((ROOT / "environment.lock.campuscluster.json").read_text())["ollama"]
    base = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
    try:
        version = json.loads(urlopen(base + "/api/version", timeout=30).read())["version"]
        tags = {m["name"]: m["digest"] for m in json.loads(urlopen(base + "/api/tags", timeout=30).read())["models"]}
    except OSError as error:
        print(f"no Ollama server at {base}: {error}")
        return 1
    model = MODEL[key_of(unit)]
    problems = []
    if version != lock["version"]:
        problems.append(f"Ollama is {version}, the lock says {lock['version']}")
    if tags.get(model) != lock["models"][model]:
        problems.append(f"{model} digest is {tags.get(model)}, the lock says {lock['models'][model]}")
    print("; ".join(problems) or f"Ollama {version}, {model} digest matches the lock")
    return 1 if problems else 0


def calibrate(lane, key):
    slug = MODEL[key].replace(":", "_")
    same = total = 0
    for dataset in CALIBRATION:
        mine = [json.loads(line) for line in
                (ROOT / "runs_offload" / lane / "calibration" / slug / dataset / "none.jsonl").read_text().splitlines()]
        theirs = {r["id"]: r for r in map(json.loads, (ROOT / "runs/baselines" / slug / dataset / "none.jsonl")
                                          .read_text().splitlines())}
        for row in mine:
            total += 1
            same += row["error"] is None and bool(row[MAIN[dataset]]) == bool(theirs[row["id"]][MAIN[dataset]])
    print(f"agree={same}/{total}")
    return 0 if total == 25 * len(CALIBRATION) and same >= CALIBRATION_MIN else 1


def meta(lane, unit):
    """Lanes do not commit runs/baselines/<model>/run_meta.json (every site appends to it, so branches would conflict);
    the entries this unit added go to runs_offload/<lane>/meta/<unit>.json instead."""
    path = next((p for p in pool_module.unit_paths(unit) if p.endswith("run_meta.json")), None)
    if path is None or not (ROOT / path).exists():
        return 0
    new = json.loads((ROOT / path).read_text())
    old = json.loads(git("show", f"HEAD:{path}"))
    runs = new["runs"][len(old["runs"]):]
    out = ROOT / "runs_offload" / lane / "meta" / f"{unit}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"unit": unit, "lane": lane, "gpu": os.environ.get("VGC_GPU"), "runs": runs,
                               "server": new.get("server"), "settings": new.get("settings")}, indent=2) + "\n")
    print(f"{len(runs)} run entries -> {out.relative_to(ROOT)}")
    return 0


# ---- coordinator side ------------------------------------------------------------------------------------------------

def lane_file(lane, path):
    return subprocess.run(["git", "show", f"origin/{lane}:{path}"], capture_output=True, text=True, cwd=ROOT)


def lane_state(lane):
    shown = lane_file(lane, f"lanes/{lane}/progress.txt")
    rows = events(shown.stdout) if shown.returncode == 0 else []
    return rows, queue(lane)


def report():
    for lane in LANES:
        rows, units = lane_state(lane)
        done, started, failed = set(having(rows, "DONE")), having(rows, "START"), having(rows, "FAILED")
        calib = {r[2]: r[3].strip() for r in rows if r[1] == "CALIB" and len(r) > 3}
        last = " ".join(rows[-1]) if rows else "no check-in yet"
        running = [u for u in units if u in started and u not in done]
        print(f"{lane}: queue {len(units)}, done {sum(u in done for u in units)}, started not done {running or '-'}, "
              f"failed {sorted(set(failed)) or '-'}, calibration {calib or '-'}; last: {last}")
    return 0


def check_unit(lane, unit, rows):
    """Problems that keep a unit a lane reports DONE from being accepted ([] if none)."""
    calib = {r[2]: r[3] for r in rows if r[1] == "CALIB" and len(r) > 3}
    if "ok" not in calib.get(key_of(unit), "").split():
        return [f"no passed calibration for {key_of(unit)}"]
    paths, extra = result_paths(lane, unit)
    problems = []
    for path in paths + extra:
        shown = lane_file(lane, path)
        if shown.returncode != 0:
            problems.append(f"{path} is not on origin/{lane}")
            continue
        if not (path.endswith(".jsonl") and path.startswith("runs/baselines/")):
            continue
        got = [json.loads(line) for line in shown.stdout.splitlines()]
        reference = ROOT / Path(path).parent / "none.jsonl"
        want = [json.loads(line)["id"] for line in reference.read_text().splitlines()]
        if [r["id"] for r in got] != want:
            problems.append(f"{path}: {len(got)} rows, not the {len(want)} tasks of none.jsonl in order")
        bad = sum(bool(r.get("error")) and KEEP not in r["error"] for r in got)  # as examples/drop_failed_rows.py
        if bad:
            problems.append(f"{path}: {bad} rows whose request failed (drop_failed_rows.py, then run the unit again)")
    return problems


def harvest(pool):
    done_here = {p.name for p in (pool / "done").iterdir()}
    for lane in LANES:
        rows, units = lane_state(lane)
        reported = set(having(rows, "DONE"))
        for unit in units:
            if unit in done_here or unit not in reported:
                continue
            problems = check_unit(lane, unit, rows)
            if problems:
                print(f"REJECT {lane} {unit}: {'; '.join(problems)}")
                continue
            paths, extra = result_paths(lane, unit)
            git("checkout", f"origin/{lane}", "--", *paths, *extra)
            print(f"ACCEPT {lane} {unit} {' '.join(paths + extra)}")
    return 0


def allot(pool, lane, units):
    known = {u for u, _ in pool_module.units()}
    path = ROOT / "lanes" / lane / "queue.txt"
    queued = {u for other in LANES for u in queue(other)}
    (pool / "offloaded").mkdir(exist_ok=True)
    for unit in units:
        if unit not in known or key_of(unit) not in MODEL:
            print(f"skip {unit}: not a 7B/8B unit of the pool")
        elif unit in queued or (pool / "done" / unit).exists() or (pool / "claims" / unit).exists():
            print(f"skip {unit}: already queued, done or claimed on Campus Cluster")
        else:
            (pool / "offloaded" / unit).write_text(f"{lane} {now()}\n")
            with path.open("a") as stream:
                stream.write(f"{unit}\n")
            print(f"allotted {unit} -> {lane}")
    return 0


def takeback(pool, lane, units):
    rows, _ = lane_state(lane)
    started = set(having(rows, "START")) | set(having(rows, "DONE"))
    path = ROOT / "lanes" / lane / "queue.txt"
    lines = path.read_text().splitlines()
    for unit in units:
        if unit in started:
            print(f"keep {unit}: {lane} has started it")
            continue
        lines = [line for line in lines if line.split()[:1] != [unit]]
        (pool / "offloaded" / unit).unlink(missing_ok=True)
        print(f"took back {unit} from {lane}")
    path.write_text("\n".join(lines) + "\n")
    return 0


def main(argv):
    command, args = argv[0], argv[1:]
    if command == "next":
        return next_unit(args[0])
    if command == "preflight":
        return preflight(args[0])
    if command == "calibrate":
        return calibrate(args[0], args[1])
    if command == "meta":
        return meta(args[0], args[1])
    if command == "report":
        return report()
    if command == "harvest":
        return harvest(Path(args[0]))
    if command == "allot":
        return allot(Path(args[0]), args[1], args[2:])
    if command == "takeback":
        return takeback(Path(args[0]), args[1], args[2:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
