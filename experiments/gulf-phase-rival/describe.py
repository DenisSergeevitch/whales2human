#!/usr/bin/env python3
"""Descriptive checks named in the plan, from the published tables.

    python3 experiments/gulf-phase-rival/describe.py

These describe the sample. They are not extra votes. The primary score stays
the rest-and-quiet mean in scores.csv. Does not import hold.py.
"""
import csv, datetime, pathlib
from collections import defaultdict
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


def interval(d):
    d = np.asarray(d, float)
    if len(d) == 0:
        return None
    g = np.random.default_rng(SEED)
    b = g.choice(d, (DRAWS, len(d))).mean(1)
    return float(d.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def report(name, diffs):
    d = np.asarray(diffs, float)
    got = interval(d)
    if got is None:
        print(f"{name}: none")
        return
    mean, lo, hi = got
    print(f"{name}: {len(d)} encounters, mean {mean:+.3f} ({lo:+.3f} to {hi:+.3f}), positive {int((d > 0).sum())} of {len(d)}")


def day(clock):
    return datetime.datetime.fromtimestamp(float(clock), datetime.timezone.utc).date().isoformat()


def main():
    encounters = list(csv.DictReader(open(TABLES / "encounters.csv")))
    pieces = {r["encounter"]: [] for r in encounters}
    for r in csv.DictReader(open(TABLES / "pieces.csv")):
        pieces[r["encounter"]].append((float(r["at"]), float(r["ms"]), float(r["way"]), float(r["score"])))
    whole = {}
    moment_net = {}
    for r in csv.DictReader(open(TABLES / "moments.csv")):
        c = r["encounter"]
        m = int(float(r["moment"]))
        whole.setdefault(c, {})[m] = r["whole"] == "1"
        moment_net.setdefault(c, {})[m] = float(r["net"])

    published = {r["encounter"]: r for r in csv.DictReader(open(HERE / "scores.csv"))}

    scored, unmatched_all, unmatched_same = [], [], []
    for r in encounters:
        c = r["encounter"]
        P = np.array(pieces[c], float).reshape(-1, 4)
        if not whole[c].get(0):
            continue
        others = [m for m in OTHERS if whole[c].get(m)]
        if len(others) < 5:
            continue
        call_phase = phase(P, 0.)
        call_net = moment_net[c][0]
        other_nets = [moment_net[c][m] for m in others]
        unmatched = call_net - float(np.mean(other_nets))
        unmatched_all.append(unmatched)
        kept = []
        for m in others:
            p = phase(P, m)
            if p[0] <= 0 and p[1] <= call_phase[1]:
                kept.append(m)
        row = published[c]
        if not kept:
            if row["status"] != "abstain":
                raise SystemExit(f"encounter {c} abstains here but scores.csv says {row['status']}")
            continue
        if row["status"] != "score":
            raise SystemExit(f"encounter {c} scores here but scores.csv says {row['status']}")
        unmatched_same.append(unmatched)
        scored.append({
            "encounter": c,
            "kind": r["kind"],
            "deployment": r["deployment"],
            "date": day(r["clock"]),
            "difference": float(row["difference"]),
            "unmatched": unmatched,
        })

    print(f"eligible {len(unmatched_all)} scored {len(scored)} abstain {len(unmatched_all) - len(scored)}")
    report("PRIMARY rest and quiet, from scores.csv", [s["difference"] for s in scored])
    report("unmatched, all eligible", unmatched_all)
    report("unmatched, same scored encounters", unmatched_same)
    report("fast primary", [s["difference"] for s in scored if s["kind"] == "fast"])
    report("slower primary", [s["difference"] for s in scored if s["kind"] == "slower"])

    print("by deployment, primary")
    for dep in sorted({s["deployment"] for s in scored}):
        sub = [s["difference"] for s in scored if s["deployment"] == dep]
        dates = len({s["date"] for s in scored if s["deployment"] == dep})
        d = np.asarray(sub, float)
        extra = ""
        got = interval(d) if len(d) >= 2 else None
        if got:
            extra = f" ({got[1]:+.3f} to {got[2]:+.3f})"
        print(f"  {dep}: {len(d)} encounters, {dates} dates, mean {d.mean():+.3f}{extra}, positive {int((d > 0).sum())} of {len(d)}")

    print("leave one UTC date, primary")
    dates = sorted({s["date"] for s in scored})
    for dt in dates:
        sub = [s["difference"] for s in scored if s["date"] != dt]
        dropped = sum(1 for s in scored if s["date"] == dt)
        print(f"  without {dt}: {len(sub)} encounters left, dropped {dropped}, mean {float(np.mean(sub)):+.3f}")


if __name__ == "__main__":
    main()
