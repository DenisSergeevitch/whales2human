"""Predict paired SON timing in HP6 from HPC and HPD. See plan.md."""
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from statistics import median
from typing import NamedTuple

CSV = Path(__file__).resolve().parents[1] / "click-imprint" / "transmission_slots.csv"
SHA = "f07091cb027cd3d114674fb862f94c8215ad8f5728871b9dbfb7e0d25f28816f"
SESSIONS = ("HPC", "HPD", "HP6")
LIMIT = F(1, 10)


class Point(NamedTuple):
    slot: int
    time: F
    delay: F   # sum for selection
    z: F       # difference to predict

    @property
    def group(self):
        return (self.slot - 1) // 11 + 1


def match(expected, starts):
    """A start shared with any other candidate slot is ineligible."""
    ordered = sorted(starts)
    edges = [range(bisect_left(ordered, t-7), bisect_right(ordered, t+7)) for t in expected]
    degree = Counter(i for neighbours in edges for i in neighbours)
    return {j: ordered[r[0]] for j, r in enumerate(edges) if len(r) == 1 and degree[r[0]] == 1}


def align(rows, tag):
    offset = 4230 if tag == "b" else 0
    starts = [F(s) + offset for row in rows for s in row[f"son_{tag}_s"].split("|") if s]
    expected = [F(row["t_s"]) + F(row[f"range_{tag}_m"])/1500 for row in rows]
    return len(starts), match(expected, starts)


def read(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Expected the pinned T-2648 text extract")
    rows = list(csv.DictReader(raw.decode("ascii").splitlines()))
    keys = [(int(r["session"]), r["signal"], int(r["slot"])) for r in rows]
    if keys != [(i, name, slot) for i, name in enumerate(SESSIONS, 1) for slot in range(1, 122)]:
        raise ValueError("Unexpected schedule")
    by_tag = []
    for tag, counts in (("a", (297, 292)), ("b", (295, 291))):
        n, all_matches = align(rows, tag)
        _, train = align(rows[:242], tag)
        if train != {i: v for i, v in all_matches.items() if i < 242}:
            raise ValueError("HP6 changes calibration matches")
        if (n, len(all_matches)) != counts:
            raise ValueError("Unexpected number of SON starts or matches")
        print(tag, "starts/matched", n, len(all_matches), "cutoff OK")
        by_tag.append(all_matches)
    a, b = by_tag
    pairs = [(rows[i], a[i], b[i]) for i in sorted(a.keys() & b.keys())]
    if Counter(r["signal"] for r, _, _ in pairs) != dict(zip(SESSIONS, (101, 86, 80))):
        raise ValueError("Unexpected paired counts")
    return pairs


def points(pairs, speed):
    sessions = [[], [], []]
    for r, a, b in pairs:
        t = F(r["t_s"])
        ea = a - t - F(r["range_a_m"]) / speed
        eb = b - t - F(r["range_b_m"]) / speed
        sessions[int(r["session"])-1].append(Point(int(r["slot"]), t, ea+eb, ea-eb))
    return sessions


def groups(rows):
    return sorted({r.group for r in rows})


def select(rows, spread):
    ranked = sorted(rows, key=lambda r: (r.delay, r.slot))
    if not spread:
        return ranked[:(len(rows)+9)//10]
    first = {}
    for r in ranked:
        first.setdefault(r.group, r)
    return list(first.values())


def line(a, b):
    rate = (b[1]-a[1]) / (b[0]-a[0])
    return lambda t: b[1] + rate * (t-b[0])


def fit(first, second, verbose=False):
    models = {}
    for name, spread in (("spread", True), ("pooled", False)):
        anchors = []
        for rows in (first, second):
            chosen = select(rows, spread)
            t = median(r.time for r in chosen)
            z = median(r.z for r in chosen)
            anchors.append((t, z))
            if verbose:
                print(name, "groups", sorted(r.group for r in chosen),
                      f"anchor ({float(t):.6f}, {float(z):.6f})")
        models[name] = line(*anchors)
        models[name+" hold"] = lambda t, value=anchors[1][1]: value
    all_hpd = median(r.z for r in second)
    models["all hold"] = lambda t: all_hpd
    models["zero"] = lambda t: F(0)
    return models


def errors(sessions, verbose=False):
    if min(len(groups(rows)) for rows in sessions) < 6:
        raise ValueError("Inconclusive: fewer than six occupied groups")
    first, second, test = sessions
    models = fit(first, second, verbose)
    if verbose:
        at = median(r.time for r in test)
        print(f"median HP6 time {float(at):.6f}", "predictions (ms)",
              {k: ms(fn(at)) for k, fn in models.items()})
    return {name: [abs(r.z - fn(r.time)) for r in test] for name, fn in models.items()}


def ms(value):
    return f"{float(1000*value):.3f}"


def gains(err):
    return [median(err[name])-median(err["spread"]) for name in ("pooled", "spread hold")]


def omissions(sessions):
    results = []
    for i, rows in enumerate(sessions):
        for g in groups(rows):
            cut = sessions.copy()
            cut[i] = [r for r in rows if r.group != g]
            results.append((SESSIONS[i], g, gains(errors(cut))))
    print("omissions", len(results))
    worst = []
    for i, name in enumerate(("pooled", "spread hold")):
        margins = [row[2][i] for row in results]
        lo = min(margins)
        ties = [(session, group) for session, group, d in results if d[i] == lo]
        worst.append(lo)
        print("gain vs", name, ms(lo), "to", ms(max(margins)), "worst", ties,
              "positive", sum(x > 0 for x in margins))
    return min(worst)


def report(sessions, err):
    test = sessions[2]
    print("method median p90 max (ms) worst_slot within_100ms")
    for name, values in err.items():
        q90 = sorted(values)[(9*len(values)-1)//10]
        print(name, ms(median(values)), ms(q90), ms(max(values)),
              test[values.index(max(values))].slot, sum(v <= LIMIT for v in values))
    print("gains vs pooled, spread hold (ms)", *map(ms, gains(err)))
    for name in ("pooled", "spread hold"):
        delta = [y-x for x, y in zip(err["spread"], err[name], strict=True)]
        wins = [r.slot for r, d in zip(test, delta, strict=True) if d > 0]
        losses = [r.slot for r, d in zip(test, delta, strict=True) if d < 0]
        print("vs", name, "wins/losses/ties", len(wins), len(losses), delta.count(0),
              "first win/loss", wins[:1], losses[:1])
    print("HP6 group n median ms in method order")
    for g in range(1, 12):
        ids = [i for i, r in enumerate(test) if r.group == g]
        print(g, len(ids), *[ms(median(v[i] for i in ids)) for v in err.values() if ids])


def main():
    pairs = read(CSV)
    for speed in (1500, 1450, 1550):
        sessions = points(pairs, speed)
        print("speed", speed, "pairs", *map(len, sessions),
              "groups", *(len(groups(rows)) for rows in sessions))
        err = errors(sessions, verbose=True)
        report(sessions, err)
        if speed == 1500:
            margin = omissions(sessions)
            passed = min(gains(err)) >= LIMIT and margin > 0
            print("Improvement", "pass" if passed else "fail")
            print("Majority within 100 ms", sum(v <= LIMIT for v in err["spread"]) >= 41)


if __name__ == "__main__":
    main()
