"""Offline recount. Only NumPy and the small outcome tables are needed."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
TESTS = ("q", "half", "linear", "mirror", "early", "late", "reverse")
FLAGS = ("drift", "flat")


def load(folder, name):
    path = folder / (name+".csv")
    with path.open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


VIEWS = {r["window"] + r["device"]: r for r in load(HERE, "views")}


def date(r):
    return VIEWS[r["t"]]["date"]


def other(r):
    return r["wday"] if "wday" in r else VIEWS[r["w"]]["date"]


def target(r):
    return VIEWS[r["t"]]["device"]


def wrong(r):
    return date(r) != other(r)


def key(r):
    return r["t"], int(r["a"]), int(r["b"])


def totals(rows, fields):
    return [sum(int(r[k]) for r in rows) for k in fields]


def select(seq, k):
    return [g for g in seq if int(g[k])]


def counts(title, rows):
    print(title, len(rows), *totals(rows, TESTS))


def overlapping(rows):
    events, probes = set(), set()
    ordered = sorted(rows, key=lambda g: (g["t"], int(g["at_q"])))
    for i, r in enumerate(ordered):
        if i and r["t"] == ordered[i-1]["t"] and int(r["at_q"])-int(ordered[i-1]["at_q"]) <= 128:
            probes.update([key(r), key(ordered[i-1])])
        if r["q"] == "1":
            events.add((r["t"], int(r["at_q"])+int(r["offset"])))
    print("overlapping searches", len(probes), "distinct hit samples", len(events))
    counts("isolated", [r for r in rows if key(r) not in probes])


def describe(flow, all_rows):
    for flag in (False, True):
        print("different dates" if flag else "simultaneous")
        block = [r for r in flow if wrong(r) == flag]
        raw = [r for r in all_rows if wrong(r) == flag]
        gaps = select(raw, "keep")
        cols = "directions trains trials unique duplicate crowded visible gaps".split()
        stats = totals(block, cols)
        assert stats[3] == sum(stats[4:]) and stats[-1] == len(gaps) == len(set(map(key, gaps)))
        assert all(VIEWS[r["t"]]["window"] == VIEWS[r["w"]]["window"] or flag for r in raw)
        print(*cols)
        print(*stats)
        print("visible timing q half linear mirror early late",
              *totals(block, ["time_"+k for k in TESTS[:-1]]))
        print("gaps n q half linear mirror early late reverse")
        counts("all views", raw)
        print("q hits per 1000 trains before collapsing", round(1000*len(select(raw, "q"))/stats[1], 5))
        counts("one per bracket", gaps)
        for label in FLAGS:
            counts("brackets passing "+label, select(gaps, label))
        counts("clear", select(gaps, "clear"))
        counts("below", select(gaps, "below"))
        overlapping(gaps)
        for k in ("early", "late", "linear"):
            d = Counter(int(g["q"])-int(g[k]) for g in gaps)
            print(k, "wins ties losses", d[1], d[0], d[-1])


def matrices(days, flow, gaps):
    # A diagonal cell uses one date. Off-diagonal cells need both date roles.
    cells = np.zeros((len(days), len(days), 13))
    for g in gaps:
        a = cells[days.index(date(g)), days.index(other(g))]
        if wrong(g):
            a[:4] += [1, *map(int, (g["q"], g["early"], g["late"]))]
        if int(g["q"]):
            i = 4 if wrong(g) else 7
            a[i:i+3] += [1, int(g["drift"]), int(g["flat"])]
    for row in flow:
        if not wrong(row):
            i = days.index(date(row))
            cells[i, i, 10:] += [int(row["time_"+k]) for k in ("q", "drift", "flat")]
    return cells


def measures(cells, weights):
    # No replacement of the retained witness when its date is left out.
    w = weights[:, :, None] * weights[:, None, :]
    idx = np.arange(len(cells))
    w[:, idx, idx] = weights
    a = (w.reshape(len(w), -1) @ cells.reshape(-1, 13)).T
    assert np.array_equal(a[1], a[4])
    with np.errstate(divide="ignore", invalid="ignore"):
        cols = {"wrong_hit": a[1]/a[0], "excess": (a[1]-np.maximum(a[2], a[3]))/a[0]}
        for j, k in enumerate(FLAGS, 1):
            bad, real, visible = (a[base+j]/a[base] for base in (4, 7, 10))
            cols.update({k+"_wrong": bad, k+"_pulse": real, k+"_visible": visible,
                         k+"_difference": visible-bad})
    return {k:100*x for k, x in cols.items()}


def verdict(enough, test):
    if not enough:
        return "inconclusive"
    return "supported" if test else "failed"


def decision(site, flow, gaps):
    days = sorted(set(map(date, flow)))
    devices = sorted(set(map(target, flow)))
    n = len(days)
    cells = matrices(days, flow, gaps)
    print("date or target, wrong gaps hits early late drift flat, matched hits drift flat,",
          "visible-timed drift flat")
    for label, a in zip(days+["total"], [*cells.sum(1), cells.sum((0, 1))]):
        print(label, *a[:4].astype(int), *a[5:].astype(int))
    group = []
    for dev in devices:
        stats = matrices(days, [r for r in flow if target(r) == dev],
                         [r for r in gaps if target(r) == dev])
        group.append(stats)
        a = stats.sum((0, 1)).astype(int)
        print(dev, *a[:4], *a[5:])
    all_days = np.ones((1, n))
    estimates = measures(cells, all_days)
    by_target = [measures(m, all_days) for m in group]
    deleted = measures(cells, 1-np.eye(n))
    ids = np.random.default_rng(4624).integers(n, size=(20000, n))
    draw = measures(cells, np.stack([(ids == i).sum(1) for i in range(n)], axis=1))
    for k, vals in estimates.items():
        good = np.isfinite(draw[k])
        interval = np.quantile(draw[k][good], [.025, .975]) if good.any() else []
        if not good.any() and not np.isfinite(vals[0]):
            print(k, "no eligible cases, empty", len(good))
            continue
        print(k, round(vals[0], 3), "delete", np.round(deleted[k], 3), "interval",
              np.round(interval, 3), "empty", np.count_nonzero(~good))
    if site != "B":
        return

    def covered(j, total, each):
        a = cells[:, :, j]
        return (a.sum() >= total and min(m[:, :, j].sum() for m in group) >= each
                and min(np.count_nonzero(a.sum(k)) for k in (0, 1)) >= 5)

    def robust(k, threshold):
        return all(r[k][0] > threshold for r in by_target) and np.all(deleted[k] > threshold)

    risk = estimates["wrong_hit"][0] >= 10 and estimates["excess"][0] >= 5 and robust("excess", 0)
    print("false corroboration", verdict(covered(0, 100, 15), risk))
    enough = covered(4, 30, 5) and all(m[:, :, 10].sum() >= 100 for m in group)
    for k in FLAGS:
        good = (estimates[k+"_wrong"][0] <= 20 and estimates[k+"_pulse"][0] >= 70
                and estimates[k+"_visible"][0] >= 80 and robust(k+"_difference", 50))
        print(k, verdict(enough, good))


def challenge(gaps, twins):
    real = {key(g): g for g in gaps if not wrong(g)}
    linked = [(real[key(g)], g) for g in gaps if wrong(g) and key(g) in real]
    paired = [(x, y) for x, y in linked if x["q"] == y["q"] == "1"]

    def peak(g):
        return int(g["at_q"])+int(g["offset"])

    shared = [(x, y) for x, y in paired if peak(x) == peak(y)]
    print("shared brackets", len(linked), "both hit", len(paired), "same peak", len(shared))
    for x, y in shared:
        if x["drift"] == y["drift"] == "1":
            print("both pass drift", x["t"], x["a"], x["w"], y["w"], "peak", peak(x))
    all_rows = [{**real[key(r)], **r} for r in twins]
    assert len(all_rows) == len(set(map(key, twins)))
    assert all(wrong(r) and int(r["donors"]) > 0 for r in all_rows)
    print("no donor", len(real)-len(all_rows))
    fields = "q nearest median linear half mirror".split()
    print("n", *fields)
    print("matched", len(all_rows), *totals(all_rows, fields))
    sep = [r for r in all_rows if abs(int(r["at_nearest"])-int(r["at_q"])) > 128]
    print("disjoint", len(sep), *totals(sep, fields))


def main(folder):
    flow, data, twins = [load(folder, k) for k in ("flow", "gaps", "twins")]
    assert len(VIEWS) == len(set(r["raw"] for r in VIEWS.values())) == 313
    assert len(flow) == len({(r["t"], r["wday"]) for r in flow})
    assert set(VIEWS) == {r["t"] for r in flow}
    assert len(data) == len({(r["w"], key(r)) for r in data})
    for site in "BN":
        print("BLAKE" if site == "B" else "NORWAY")
        f, r, t = [[row for row in b if row["t"].startswith(site)] for b in (flow, data, twins)]
        describe(f, r)
        g = select(r, "keep")
        decision(site, f, g)
        challenge(g, t)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
