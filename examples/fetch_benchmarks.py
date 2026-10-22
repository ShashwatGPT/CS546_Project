"""Download pinned MetaTool, BFCL and RoTBench files and write the seeded evaluation samples under data/.

Standard library only. Each dataset folder gets the sampled file, the upstream license and a provenance.json with the
source revision, source hashes and the sampling rule, as data/metatool/provenance.json does for the schema sample.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
from pathlib import Path
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent

METATOOL_REV = "35e81bb7576826e980c80fed8f8c0a2b4a1e6fbb"
METATOOL = f"https://raw.githubusercontent.com/HowieHwong/MetaTool/{METATOOL_REV}"
BFCL_REV = "61fc0608cfd831fcfbbaa676ebdfef0ed963eeda"
BFCL = f"https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard/resolve/{BFCL_REV}"
BFCL_LICENSE = "https://raw.githubusercontent.com/ShishirPatil/gorilla/main/LICENSE"
ROTBENCH_REV = "637e43ae9a978036774c92bb2ab11a83609e304b"
ROTBENCH = f"https://raw.githubusercontent.com/Junjie-Ye/RoTBench/{ROTBENCH_REV}"


def fetch(url: str) -> bytes:
    with urlopen(url, timeout=60) as response:
        return response.read()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def jsonl(raw: bytes) -> list:
    return [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]


def write(folder: Path, name: str, value) -> str:
    folder.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    (folder / name).write_text(text, encoding="utf-8")
    return sha(text.encode("utf-8"))


def metatool(n: int, seed: int) -> None:
    folder = ROOT / "data/metatool"
    catalog_raw, queries_raw = fetch(f"{METATOOL}/dataset/plugin_des.json"), fetch(f"{METATOOL}/dataset/data/all_clean_data.csv")
    catalog = json.loads(catalog_raw)
    rows = [r for r in csv.DictReader(io.StringIO(queries_raw.decode("utf-8"))) if r["Tool"] in catalog]
    picked = sorted(random.Random(seed).sample(range(len(rows)), n))
    sample = [{"id": f"metatool_{i}", "query": rows[i]["Query"], "tool": rows[i]["Tool"]} for i in picked]
    (folder / "plugin_des.json").write_bytes(catalog_raw)
    digest = write(folder, f"queries_{n}.json", sample)
    provenance = json.loads((folder / "provenance.json").read_text())
    provenance["queries"] = {
        "source_url": f"{METATOOL}/dataset/data/all_clean_data.csv", "source_sha256": sha(queries_raw),
        "catalog_file": "plugin_des.json", "catalog_sha256": sha(catalog_raw), "source_rows": len(rows),
        "sample": n, "seed": seed, "sampling": "sorted(random.Random(seed).sample(range(rows), n)) over rows whose tool is in the catalog",
        "sample_sha256": digest}
    write(folder, "provenance.json", provenance)


def bfcl(n: int, seed: int) -> None:
    folder = ROOT / "data/bfcl"
    items, sources = [], {}
    for category in ("simple", "multiple"):
        questions_raw = fetch(f"{BFCL}/BFCL_v3_{category}.json")
        answers_raw = fetch(f"{BFCL}/possible_answer/BFCL_v3_{category}.json")
        answers = {a["id"]: a["ground_truth"] for a in jsonl(answers_raw)}
        questions = jsonl(questions_raw)
        for q in sorted(random.Random(seed).sample(questions, n), key=lambda q: int(q["id"].split("_")[-1])):
            items.append({"id": q["id"], "category": category, "question": q["question"],
                          "function": q["function"], "ground_truth": answers[q["id"]]})
        sources[category] = {"questions_sha256": sha(questions_raw), "answers_sha256": sha(answers_raw), "source_items": len(questions)}
    digest = write(folder, f"sample_{2 * n}.json", items)
    (folder / "LICENSE").write_bytes(fetch(BFCL_LICENSE))
    write(folder, "provenance.json", {
        "dataset": "BFCL v3", "revision": BFCL_REV, "source_url": BFCL, "sources": sources, "per_category": n,
        "seed": seed, "sampling": "random.Random(seed).sample(items, n) per category, sorted by id", "sample_sha256": digest,
        "license": "Apache-2.0 (gorilla repository LICENSE)"})


def rotbench() -> None:
    folder = ROOT / "data/rotbench"
    raw = fetch(f"{ROTBENCH}/Data/First_Turn/clean.json")
    digest = write(folder, "first_turn_clean.json", json.loads(raw))
    (folder / "LICENSE").write_bytes(fetch(f"{ROTBENCH}/LICENSE"))
    write(folder, "provenance.json", {
        "dataset": "RoTBench", "revision": ROTBENCH_REV, "source_url": f"{ROTBENCH}/Data/First_Turn/clean.json",
        "source_sha256": sha(raw), "items": len(json.loads(raw)), "sampling": "all Clean first-turn items",
        "sample_sha256": digest, "license": "Apache-2.0"})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metatool-queries", type=int, default=300)
    parser.add_argument("--bfcl-per-category", type=int, default=150)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)
    metatool(args.metatool_queries, args.seed)
    bfcl(args.bfcl_per_category, args.seed)
    rotbench()
    print("Wrote data/metatool, data/bfcl and data/rotbench samples.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
