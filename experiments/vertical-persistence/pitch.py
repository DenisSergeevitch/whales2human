"""Recount the pitch correction with a second assignment solver. See pitch.md."""

import hashlib
import sys
from functools import partial
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

here = Path(__file__).resolve().parent
repo = here.parents[1]
sys.path[:0] = [str(here), str(repo / "tools")]
import s06
from score import lm, match, result, tally
from reverse import measures


def solve(rows):
    # Build edges directly in physical units. Each time can be used once.
    edges = []
    for i, a in enumerate(rows):
        if not a["mark"]:
            continue
        for j, b in enumerate(rows):
            if b["mark"] or abs(a["t"] - b["t"]) < 120:
                continue
            z = [(a[k][m] - b[k][m]) / unit for k in ("x", "y")
                 for m, unit in enumerate((10, .25, 10, 10))]
            cost = (sum(x*x for x in z) / 8) ** .5
            if cost <= 1.5:
                edges.append((i, j, cost))
    if not edges:
        return set()
    # Losing a pair costs more than the maximum sum of all distances.
    incidence = np.zeros((len(rows), len(edges)))
    for k, (i, j, _) in enumerate(edges):
        incidence[[i, j], k] = 1
    solution = milp([c - 2*len(rows) for _, _, c in edges], integrality=1,
                    bounds=Bounds(0, 1), constraints=LinearConstraint(incidence, 0, 1),
                    options={"mip_rel_gap": 0.0})
    assert solution.success
    return {(rows[i]["t"], rows[j]["t"]) for (i, j, _), v in zip(edges, solution.x) if v > .5}


def crosses(r):
    for tag, time in [(r["a"], r["t"] + r["off"]), (r["b"], r["t"])]:
        path, = (data / "S06").glob("sw??_" + tag + "prh10.mat")
        end = int(10 * time)
        if any(end - 50 < np.ceil(10 * x) < end for x in s06.jumps(path.name[:9])):
            return True
    return False


def contrast(by_day):
    return np.mean([np.mean(part, axis=0) for part in by_day.values() if part], axis=0)


def compare(rows, label):
    near = [r for r in rows if r["primary"] and r["near"]]
    safe = [r for r in rows if r["primary"] and r["safe"]]
    print(label, "near", tally(near, "near"), "departure", tally(safe, "safe"))
    keys = set()
    hits = [0, 0]
    whole, omit = {}, {}
    for tag in lm.clocks:
        day = [r for r in near if r["a"] == tag]
        pairs = match(day)
        assert solve(day) == {(m["t"], c["t"]) for m, c, _ in pairs}
        whole[tag], omit[tag] = [], []
        for m, c, distance in pairs:
            a, b = measures([m, c])
            whole[tag].append((a - b)[4:])
            if not (m["out"]["near"] or c["out"]["near"]):
                omit[tag].append((a - b)[4:])
            keys.add((tag, m["t"], c["t"]))
            for i, r in enumerate((m, c)):
                hits[i] += r["out"]["near"]
                if r["out"]["near"]:
                    gap = abs(r["x"][0] - r["y"][0])
                    print("split", tag, m["t"], c["t"], "distance", round(distance, 5),
                          "gap", round(gap, 4), round(gap + r["change"], 4))
    print("matches", len(keys), "events", hits)
    print("error and time contrasts", contrast(whole), "post hoc omit split pairs", contrast(omit))
    return keys, hits


if __name__ == "__main__":
    data = Path(sys.argv[1])
    assert hashlib.sha256((here.parent / "nose-axis/stays.csv").read_bytes()).hexdigest() == (
        "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"
    )
    for mode in ("raw", "pitch", "acc", "mag"):
        repair = {"raw": (), "pitch": ("posture",)}.get(mode, s06.ALL + ("posture",))
        lm.sensor.cache_clear()
        lm.loadmat = partial(s06.loadmat, repair=repair, blame="mag" if mode == "mag" else "acc")
        rows, _ = result(data, repo)
        keys, hits = compare(rows, mode)
        outcomes = {(r["a"], r["t"]): (r["mark"], r["out"]["near"], r["change"])
                    for r in rows if r["primary"] and r["near"]}
        safe = {(r["a"], r["t"], r["mark"]) for r in rows if r["primary"] and r["safe"]}
        if mode == "raw":
            departures = safe
            assert (len(keys), hits) == (17, [0, 0])
            old, before = keys, outcomes
            continue
        if mode == "pitch":
            assert before == outcomes and (len(keys), hits) == (19, [0, 1])
            print("removed", sorted(old - keys), "added", sorted(keys - old))
            print("departure opportunities lost, gained", len(departures - safe), len(safe - departures))
            repaired = keys
        print("changes from pitch only", len(repaired ^ keys))
        kept = [r for r in rows if not crosses(r)]
        print("excluded", len(rows) - len(kept))
        clean, _ = compare(kept, mode + " without boundaries")
        print("changed pairs", len(keys ^ clean))
