#!/usr/bin/env python3
"""T-1264 follow-up: can the comparison see a planted partner effect? See partner-power-plan.md.

Usage: python3 -I experiments/partner-power.py /path/to/sperm-whale-dialogues.csv [--dedup]
Requires NumPy. Reads the file only; writes nothing. Takes several minutes.
"""
import runpy
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

SHIFTS, DRAWS, SEED = 199, 20, 1264
base_script = runpy.run_path(str(Path(__file__).with_name("partner-loss.py")), run_name="base")
score = base_script["score"]


def prepare(path):
    recordings = base_script["load"](path)
    rows, _ = base_script["build"](recordings)
    if "--dedup" in sys.argv[2:]:
        rows, _ = base_script["second_views"](rows)
    y = np.array([r["y"] for r in rows])
    day = np.array([r["date"] for r in rows])
    own = np.array([r["own"] for r in rows], float)
    partner = np.array([r["partner"] for r in rows], float)
    opening = [r["match"] for r in rows]  # log(partner's last opening / own last opening)
    groups = {}
    for index, row in enumerate(rows):
        groups.setdefault(row["group"], []).append(index)
    return y, day, own, partner, np.array(opening), list(groups.values())


def decide(task):
    y, day, own, partner, groups, absolute = task
    days = sorted(set(day.tolist()))
    base = score(own, y, day, days, absolute)
    gain = base - score(np.column_stack([own, partner]), y, day, days, absolute)
    result = [gain.mean(), int((gain > 0).sum()), False]
    leave = min(np.delete(gain, i).mean() for i in range(len(days)))
    if gain.mean() > 0 and (gain > 0).sum() * 3 >= 2 * len(days) and leave > 0:
        rng = np.random.default_rng(SEED)
        above = 0
        for _ in range(SHIFTS):
            moved = partner.copy()
            for index in groups:
                if len(index) > 1:
                    moved[index] = partner[np.roll(index, rng.integers(1, len(index)))]
            null = (base - score(np.column_stack([own, moved]), y, day, days, absolute)).mean()
            above += null >= gain.mean()
        result[2] = bool(above <= 0.05 * SHIFTS)
    return result


def main(path):
    y, day, own, partner, opening, groups = prepare(path)
    wider = np.column_stack([partner, opening])
    change = partner[:, 0] - partner[:, 0].mean()
    with get_context("fork").Pool() as pool:
        def run(label, targets, features, absolute):
            out = pool.map(decide, [(t, day, own, features, groups, absolute) for t in targets])
            print(f"{label:34s} gain={np.mean([o[0] for o in out]):+.5f} "
                  f"dates={np.mean([o[1] for o in out]):4.1f}/13 detected={sum(o[2] for o in out)}/{len(out)}", flush=True)

        for name, absolute in (("squared", False), ("absolute", True)):
            print(f"\n[{name} loss]")
            for b in (0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
                run(f"follow change b={b}", [y + b * change], partner, absolute)
            for label, features in (("T-1215 features", partner), ("with opening ratio", wider)):
                for fraction in (0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
                    rng = np.random.default_rng(SEED)
                    targets = [np.where(rng.random(len(y)) < fraction, opening, y) for _ in range(DRAWS)]
                    run(f"match f={fraction}, {label}", targets, features, absolute)
            run("REAL data, with opening ratio", [y], wider, absolute)


if __name__ == "__main__":
    main(sys.argv[1])
