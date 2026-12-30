"""Rebuild all synthetic results in an empty temporary directory (~1.1 GB free)."""
import csv
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
SCRIPTS = ("worlds.py", "methods.py", "decide.py", "diagnostic.py", "recount.py")
EXPECTED = {"passive.json", "assignments.json", "observational.csv", "contrasts.csv",
            "decisions.csv", "verdict.json", "nested.csv"}
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
           "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")


def read(path):
    def cell(text):
        try:
            return int(text)
        except ValueError:
            try:
                return float(text)
            except ValueError:
                return text

    with path.open(encoding="utf-8", newline="") as stream:
        if path.suffix == ".json":
            return json.load(stream)
        return [[cell(v) for v in row] for row in csv.reader(stream)]


def compare(old, new, key):
    """Check all counts, labels, hashes, ordering and dimensions exactly."""
    if type(old) is not type(new):
        raise AssertionError(f"{key}: type mismatch")
    if isinstance(old, dict):
        if old.keys() != new.keys():
            raise AssertionError(f"{key}: key mismatch")
        for field in old:
            compare(old[field], new[field], f"{key}.{field}")
    elif isinstance(old, list):
        if len(old) != len(new):
            raise AssertionError(f"{key}: length mismatch")
        for i, (a, b) in enumerate(zip(old, new)):
            compare(a, b, f"{key}[{i}]")
    elif isinstance(old, float):
        if not (math.isfinite(old) and math.isclose(old, new, rel_tol=0, abs_tol=1e-12)):
            raise AssertionError(f"{key}: {old} vs {new}")
    elif old != new:
        raise AssertionError(f"{key}: {old} vs {new}")


def outputs(folder):
    return {p.name for p in folder.iterdir() if p.suffix in (".csv", ".json")}


def main():
    before = time.monotonic()
    env = dict(os.environ, **dict.fromkeys(THREADS, "1"))
    print(f"Python {platform.python_version()}, NumPy {version('numpy')}, "
          f"SciPy {version('scipy')}", flush=True)
    with tempfile.TemporaryDirectory(prefix="synthetic-replay-") as work:
        root = Path(work)
        for name in SCRIPTS:
            shutil.copyfile(HERE / name, root / name)
        for name, *args in (("worlds.py",), ("worlds.py", "draws"), ("methods.py", "draws"),
                            ("decide.py",), ("diagnostic.py", "draws"), ("recount.py", "draws")):
            print("Running", name, *args, flush=True)
            subprocess.run([sys.executable, "-I", "-B", name, *args],
                           cwd=root, env=env, check=True)
        for folder in (HERE, root):
            diff = outputs(folder) ^ EXPECTED
            if diff:
                raise AssertionError(f"Unexpected or missing summaries: {sorted(diff)}")
        for name in sorted(EXPECTED):
            compare(read(HERE / name), read(root / name), name)
            print("PASS", name)
    print(f"PASS all {len(EXPECTED)} summaries, elapsed {time.monotonic()-before:.1f} s")


if __name__ == "__main__":
    main()
