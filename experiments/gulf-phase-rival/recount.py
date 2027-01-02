#!/usr/bin/env python3
"""Recount the primary mean from scores.csv, without turn.py.

    python3 experiments/gulf-phase-rival/recount.py
"""
import csv, pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SEED, DRAWS = 20270101, 20000


def main():
    rows = [r for r in csv.DictReader(open(HERE / "scores.csv")) if r["status"] == "score"]
    d = np.array([float(r["difference"]) for r in rows])
    g = np.random.default_rng(SEED)
    b = g.choice(d, (DRAWS, len(d))).mean(1) if len(d) else np.array([])
    dates = {r["date"] for r in rows}
    print(f"recount encounters {len(rows)} dates {len(dates)}")
    if len(d):
        print(f"recount mean {d.mean():+.6f} ({np.percentile(b, 2.5):+.6f} to {np.percentile(b, 97.5):+.6f})")
    abstain = sum(r["status"] == "abstain" for r in csv.DictReader(open(HERE / "scores.csv")))
    print(f"recount abstain {abstain}")


if __name__ == "__main__":
    main()
