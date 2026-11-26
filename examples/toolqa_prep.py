"""One-time preparation of ToolQA's external corpus for examples/toolqa_tools.py (no model calls except the embedder).

    --tables       each tabular database as $TOOLQA_HOME/cache/<name>.sqlite, table <name>_data, every value the string
                   pandas' astype(str) gives (ToolQA's table tool compares such strings). Needs pandas: run it with
                   $TOOLQA_HOME/venv/bin/python.
    --embeddings   the agenda and SciREX corpora as <corpus>_docs.json and <corpus>_embeddings.npy
                   (sentence-transformers/all-mpnet-base-v2, mean pooled, normalised). Needs torch and transformers
                   (.venv-baselines); a GPU makes it minutes.

Writes runs_toolqa/prep.json (row counts and file sizes). The corpus is ToolQA's own download (README, "External
Corpus Download"), unpacked to $TOOLQA_HOME/corpus/external_corpus.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from examples.toolqa_tools import CACHE, CORPUS, DATABASES, EMBED_MODEL, RESOURCES

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / os.environ.get("VGC_RUNS_ROOT", "runs_toolqa")
FILES = {"flights": "flights/Combined_Flights_2022.csv", "coffee": "coffee/coffee_price.csv",
         "airbnb": "airbnb/Airbnb_Open_Data.csv", "yelp": "yelp/yelp_academic_dataset_business.json"}
TEXT = {"agenda": ("agenda/agenda_descriptions_merged.jsonl", "event"), "scirex": ("scirex/Preprocessed_Scirex.jsonl", "content")}


def tables(report, only=None):
    import pandas as pd
    for name in only or DATABASES:
        path = CORPUS / FILES[name]
        if name == "yelp":  # as ToolQA's db_loader: one JSON object per line
            with path.open() as stream:
                data = pd.DataFrame([json.loads(line) for line in stream])
        else:
            data = pd.read_csv(path)
        data = data.astype(str)
        out = CACHE / f"{name}.sqlite"
        out.unlink(missing_ok=True)
        conn = sqlite3.connect(out)
        columns = ", ".join(f'"{c}" TEXT' for c in data.columns)
        conn.execute(f'CREATE TABLE "{name}_data" ({columns})')
        marks = ", ".join("?" for _ in data.columns)
        conn.executemany(f'INSERT INTO "{name}_data" VALUES ({marks})', data.itertuples(index=False, name=None))
        conn.commit()
        conn.close()
        report["tables"][name] = {"rows": len(data), "columns": len(data.columns), "bytes": out.stat().st_size}
        print(f"{name}: {len(data)} rows, {len(data.columns)} columns", flush=True)


def embeddings(report):
    import numpy as np
    for corpus, (file, key) in TEXT.items():
        with (CORPUS / file).open(encoding="utf-8") as stream:
            docs = [json.loads(line)[key] for line in stream if line.strip()]
        matrix = RESOURCES.embed(docs)
        (CACHE / f"{corpus}_docs.json").write_text(json.dumps(docs, ensure_ascii=False), encoding="utf-8")
        np.save(CACHE / f"{corpus}_embeddings.npy", matrix)
        report["embeddings"][corpus] = {"docs": len(docs), "dim": int(matrix.shape[1]), "model": EMBED_MODEL}
        print(f"{corpus}: {len(docs)} documents embedded", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tables", action="store_true")
    parser.add_argument("--embeddings", action="store_true")
    parser.add_argument("--only", nargs="+", choices=DATABASES, help="with --tables: these databases only")
    args = parser.parse_args(argv)
    CACHE.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / "prep.json"
    report = json.loads(path.read_text()) if path.exists() else {}
    report.setdefault("tables", {}), report.setdefault("embeddings", {})
    if args.tables:
        tables(report, args.only)
    if args.embeddings:
        embeddings(report)
    path.write_text(json.dumps(report, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
