"""Recompute the May comparison from seven local worksheet/FLAC pairs."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
THREADS = {
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "OMP_NUM_THREADS": "1",
    "VECLIB_MAXIMUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
}
STAGES = (
    "may",
    "bands",
    "maydistance",
    "maycomponents",
    "mayearlier",
    "mayenergy",
    "mayrhythm",
    "maytolerance",
    "maybend",
    "maysmooth",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="A new output directory outside this repository")
    parser.add_argument("--may", type=Path, required=True, help="Folder with the 14 pinned inputs")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    for name in STAGES:
        print(name, flush=True)
        cmd = [sys.executable, "-IB", HERE / (name + ".py")]
        if name not in ("maybend", "maysmooth"):
            cmd.append(args.may)
        cmd.append(args.out)
        with (args.out / (name + ".txt")).open("xb") as f:
            subprocess.run(cmd, stdout=f, check=True, env={**os.environ, **THREADS})
    results = list(args.out.iterdir())
    if len(results) != 37:
        raise RuntimeError(f"Expected 37 reports, got {len(results)}")
    print("All 37 reports written. See may-rhythm.tsv and may-smooth-models.tsv.")


if __name__ == "__main__":
    main()
