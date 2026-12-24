"""Replay T-2550 on two CIAN exports. Seconds relative to 15:00 on 14 January."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import gzip
import hashlib
from math import dist
from pathlib import Path
from statistics import mean, median


def inputs(root):
    for row in Path(__file__).with_name("monaco-tracks.sha256").read_text().splitlines():
        expected, name = row.split()
        with (root / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"changed input: {name}")
        yield root / name


def clock(value):
    h, m, s = value.split(":")
    return (int(h) - 15) * 3600 + int(m) * 60 + float(s)


def tracks(path):
    data = defaultdict(list)
    errors = []
    for line in path.read_text().splitlines():
        if line.startswith("Trajectoire_"):
            name = line.split("_")[1]
        elif ";" in line:
            x, y, z, day, elapsed, printed = line.split(";")
            t = float(elapsed) + 0.58745
            assert day == "20200114" and 0 < float(x) < 15 and 35 < float(y) < 50
            assert -5000 < float(z) <= 0
            data[name].append((t, 81000 * float(x), 111000 * float(y), float(z)))
            errors.append(abs(clock(printed) - t))
    print("tracks", {k: len(v) for k, v in data.items()},
          "printed error >1ms", sum(e > .001 for e in errors), "max s", max(errors))
    return {k: sorted(v) for k, v in data.items()}


def matches(rows, events, offset):
    pairs = {}
    for name, track in rows.items():
        for t, *_ in track:
            start = bisect_left(events, (t + offset - .001,))
            stop = bisect_right(events, (t + offset + .001, float("inf")))
            if stop == start + 1:
                pairs[name, t] = start
    used = Counter(pairs.values())
    return {k: i for k, i in pairs.items() if used[i] == 1}


def linkage(rows, path):
    events = []
    with gzip.open(path, "rt") as stream:
        for line in stream:
            fields = line.rstrip().split(",")
            if fields[1].startswith("2020-01-14 "):
                events.append((clock(fields[1][11:]), int(fields[15]), fields[-1]))
    events.sort()
    print("ONECAT", len(events))
    for offset in (0, -.25, .25, -.5, .5, -1.5, 1.5):
        pairs = matches(rows, events, offset)
        print("shift", offset, "hits/total", [
            (sum((t >= 3600) == later for _, t in pairs),
             sum((p[0] >= 3600) == later for tr in rows.values() for p in tr))
            for later in (False, True)])
        if offset == 0:
            groups = defaultdict(set)
            masks = Counter()
            for (name, t), i in pairs.items():
                _, group, flag = events[i]
                masks[flag] += 1
                if group != -1:
                    groups[group].add(name)
            print("mask", dict(masks), "cluster label counts", Counter(map(len, groups.values())))


def last(track, end):
    i = bisect_left(track, (end,))
    if i and track[i - 1][0] >= end - 5:
        return track[i - 1]


def pace(track, end):
    a, b = (bisect_left(track, (t,)) for t in (end - 20, end))
    if b - a >= 4:
        return median(track[i][0] - track[i - 1][0] for i in range(a + 1, b))


def predict(rows, name, t, guard):
    now, prev, older = (last(rows[name], t - dt) for dt in (0, 20, 40))
    if not (now and prev and older):
        return
    choices, group = [], []
    end = t - guard
    for other, tr in rows.items():
        if name == other:
            continue
        x, y = last(tr, end), last(tr, end - 20)
        if not (x and y):
            continue
        a = x[3] - y[3]
        group.append(a)
        distance = dist(x[1:], now[1:])
        if 100 <= distance <= 2500:
            p, q, r = (pace(tr, end - dt) for dt in (0, 20, 40))
            if None not in (p, q, r):
                choices.append((distance, other, a, p < q, q < r))
    if not choices:
        return
    _, other, a, quick, old = min(choices)
    b, d = now[3] - prev[3], prev[3] - older[3]
    c = (3 * b + median(group)) / 4
    follow = (c + a) / 2
    forecasts = dict(zero=0, own=b, two=(b + d) / 2, scene=c, both=(3 * c + a) / 4,
                     reverse=c if quick else follow, lag=follow if old else c,
                     cue=follow if quick else c)
    return other, quick, now[3], abs(d - a) - abs(b - a), forecasts


def score(rows, guard, details):
    decisions, errors, alignment = {}, {}, defaultdict(list)
    missing = Counter()
    for t in range(120, 7561, 20):
        for name, tr in rows.items():
            result = predict(rows, name, t, guard)
            if not result:
                continue
            other, quick, z, delta, estimates = result
            key = t, name
            decisions[key] = other, quick
            after = last(tr, t + 20)
            if details:
                print("row", guard, t, name, other, int(quick),
                      "NA" if not after else round(after[3] - z, 5),
                      *(round(v, 5) for v in estimates.values()))
            if not after:
                missing[quick] += 1
                continue
            alignment[quick].append(delta)
            errors[key] = {k: abs(v - (after[3] - z)) for k, v in estimates.items()}
    print("guard", guard, "decisions", len(decisions), "scored", len(errors))
    for q in (False, True):
        v = alignment[q]
        print("quick", q, "scored/missing", len(v), missing[q],
              "prior convergence", round(mean(v), 4) if v else None)
    return decisions, errors


def summary(errors):
    if not errors:
        return
    print("MAE", {k: round(mean(e[k] for e in errors.values()), 4)
                  for k in next(iter(errors.values()))})
    gains = {key: e["both"] - e["cue"] for key, e in errors.items()}
    for what, unit in (("later", lambda t, b: t >= 3600),
                       ("B", lambda t, b: b), ("bin", lambda t, b: t // 900)):
        for u in sorted({unit(*key) for key in gains}):
            kept = [v for key, v in gains.items() if unit(*key) == u]
            rest = [v for key, v in gains.items() if unit(*key) != u]
            print(what, u, len(kept), "gain", round(mean(kept), 4),
                  "without", round(mean(rest), 4) if rest else None)
    print("cue worse/tie/better", sum(v < 0 for v in gains.values()),
          sum(v == 0 for v in gains.values()), sum(v > 0 for v in gains.values()))
    print("worst cue error", max(errors, key=lambda key: errors[key]["cue"]),
          "worst loss", min(gains, key=gains.get))


def check(rows, decisions):
    for t in sorted({t for t, _ in decisions}):
        # Delete all future marks, inserting an impossible observation exactly at cutoff.
        changed = {k: v[:bisect_left(v, (t,))] + [(t, 0, 0, 99999)] for k, v in rows.items()}
        for k in rows:
            assert predict(rows, k, t, 5) == predict(changed, k, t, 5)
    assert matches({"a": [(1,), (1.0001,)]}, [(1, 0, "")], 0) == {}
    assert matches({"a": [(1,)]}, [(.9998, 1, ""), (1.0002, 2, "")], 0) == {}
    assert last([(15,), (20,)], 20) == (15,)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    positions, delays = inputs(args.directory)
    rows = tracks(positions)
    linkage(rows, delays)
    for guard in (5, 3, 7):
        selected, errors = score(rows, guard, args.details)
        summary(errors)
        if guard == 5:
            reference = selected
            check(rows, selected)
            # Extra diagnostics after seeing the two largest misses at t=4360.
            for label, kept in [
                ("omit 4360", [e for (t, _), e in errors.items() if t != 4360]),
                ("omit Cesar pairs", [e for k, e in errors.items()
                                      if "Cesar" not in (k[1], selected[k][0])]),
            ]:
                print(label, len(kept), "both/cue",
                      *(round(mean(e[m] for e in kept), 4) for m in ("both", "cue")))
        else:
            common = selected.keys() & reference.keys()
            print("common", len(common), "changed pair or class",
                  sum(selected[k] != reference[k] for k in common))
