#!/usr/bin/env python3
"""Recount the primary score from the piece table and the coverage flags.

    python3 experiments/gulf-phase-rival/recount_pieces.py

Written from the plan and the dated note. Does not import hold.py.
"""
import csv, datetime, pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
TABLES = HERE / "tables"
SLOPE = .3
FROM, TO = 360., 1080.
OTHERS = list(range(-48 * 60, -14 * 60, 3 * 60)) + list(range(15 * 60, 55 * 60, 3 * 60))
SEED, DRAWS = 20270101, 20000


def net(way):
    way = np.asarray(way, float)
    return float(((way >= SLOPE - 1e-6).sum() - (way <= -SLOPE + 1e-6).sum()) / (len(way) + 3))


def phase(pieces, moment):
    t = pieces[:, 0]
    before = pieces[(t > moment - 900) & (t <= moment)]
    quiet = int(((t > moment - 360) & (t <= moment)).sum())
    return net(before[:, 2]) if len(before) else net([]), quiet


def main():
    encounters = list(csv.DictReader(open(TABLES / "encounters.csv")))
    pieces = {r["encounter"]: [] for r in encounters}
    for r in csv.DictReader(open(TABLES / "pieces.csv")):
        pieces[r["encounter"]].append((float(r["at"]), float(r["ms"]), float(r["way"]), float(r["score"])))
    whole = {}
    for r in csv.DictReader(open(TABLES / "moments.csv")):
        whole.setdefault(r["encounter"], {})[int(float(r["moment"]))] = r["whole"] == "1"

    diffs, dates, abstain, eligible = [], set(), 0, 0
    for r in encounters:
        c = r["encounter"]
        P = np.array(pieces[c], float).reshape(-1, 4)
        if not whole[c].get(0):
            continue
        others = [m for m in OTHERS if whole[c].get(m)]
        if len(others) < 5:
            continue
        eligible += 1
        call_phase = phase(P, 0.)
        kept = []
        for m in others:
            p = phase(P, m)
            if p[0] <= 0 and p[1] <= call_phase[1]:
                kept.append(m)
        if not kept:
            abstain += 1
            continue
        call_net = net(P[(P[:, 0] > FROM) & (P[:, 0] <= TO), 2])
        matched = float(np.mean([net(P[(P[:, 0] > m + FROM) & (P[:, 0] <= m + TO), 2]) for m in kept]))
        diffs.append(call_net - matched)
        dates.add(datetime.datetime.fromtimestamp(float(r["clock"]), datetime.timezone.utc).date().isoformat())

    d = np.array(diffs, float)
    g = np.random.default_rng(SEED)
    b = g.choice(d, (DRAWS, len(d))).mean(1)
    print(f"eligible {eligible} scored {len(d)} abstain {abstain} dates {len(dates)}")
    print(f"call net mean and matched mean are not printed here; difference {d.mean():+.6f}")
    print(f"95% {np.percentile(b, 2.5):+.6f} to {np.percentile(b, 97.5):+.6f}")
    print(f"positive {int((d > 0).sum())} of {len(d)}")


if __name__ == "__main__":
    main()
