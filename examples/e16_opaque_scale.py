"""E16 at scale: examples/e16_opaque.py (unchanged) on Qwen 14B, Qwen 32B and Llama 70B, written to a separate file so
the committed 7B/8B table (runs/baselines/e16_opaque.csv) is left as it is. Holm over the 36 drop rows of these models.

    python3 examples/e16_opaque_scale.py   ->  runs/analysis/e16_opaque_scale.csv
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import examples.e16_opaque as E
from examples.e18_paired import RUNS, write
E.MODELS = ("qwen2.5_14b-instruct-q8_0", "qwen2.5_32b-instruct-q8_0", "llama3.3_70b-instruct-q4_K_M")
missing = []
rows = E.e16(RUNS, missing)
write(rows, E.FIELDS, RUNS / "analysis/e16_opaque_scale.csv")
print(f"E16 at scale: {len(rows)} rows, missing {missing}")
