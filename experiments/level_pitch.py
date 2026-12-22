"""T-618. Predict absolute pitch on the other tag after three clicks."""
import argparse
from collections import defaultdict
import csv
from itertools import product
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recipient_sex as pair


def references(root, tags):
    groups = defaultdict(list)
    with pair.checked(root, "Assayag/roles.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if float(r["Focal"] or 0) != 1 or not int(r["IDN"] or 0):
                continue
            pulses = [float(r[f"IPI{i}"] or 0) for i in (1, 2, 3)]
            good = [x for x in pulses if 1 <= x <= 6]
            if len(good) >= 2:
                groups[int(r["IDN"])].append((r["Tag"][2:], median(good)))
    refs = {}
    for tag in tags:
        values = [m for other, m in groups[pair.ROSTER[tag][1]] if other != tag]
        if len(values) >= 3:
            refs[tag] = median(values)
        print("other deployment", tag, len(values), refs.get(tag))
    return refs


def support(a, b, refs, ipis):
    values = [ipis[a.line], ipis[b.line]]
    if (None in values or a.tag not in refs or b.tag not in refs
            or abs(refs[a.tag]-refs[b.tag]) < .20):
        return "unclear"
    hits = [label for label, call in [("A", a), ("B", b)]
            if all(abs(v-refs[call.tag]) <= .10 for v in values)]
    return hits[0] if len(hits) == 1 else "unclear"


def predict(a, b, raw, starts, earlier=0):
    az, _, af, _ = pair.state(a, raw[a.tag], starts[a.tag], 0, 0, earlier)
    bz, _, bf, _ = pair.state(b, raw[b.tag], starts[b.tag], 2, 0, earlier)
    features = np.column_stack([af, bf, abs(az-bz)/2])
    distance = abs(features[1:]-features[0]).sum(axis=1)
    near = 1+np.argsort(distance, kind="stable")[:5]
    k = b.k+10*(2-earlier-pair.LAGS)

    def tilt(offset):
        return abs(np.median(raw[b.tag][k[:, None]+offset-np.arange(10), 1], axis=1))

    now, end = tilt(0), tilt(40)
    h = np.clip(now[0]+median(end[near]-now[near]), 0, 90)
    cue = int(b.gaps[1] < b.gaps[0])
    return np.array([now[0], h, h*(1-.1*cue), h*.9, end[0], cue, now[0] < tilt(-40)[0]])


def main(root, spent):
    pairs = [("091a", "091b")] if spent else [
        ("119a", "119b"), ("078a", "078c"), ("090a", "090b")]
    tags = [t for group in pairs for t in group]
    calls, ipis = pair.read_calls(root, tags)
    refs = references(root, tags)
    raw = {t: pair.trace(root, t) for t in tags}
    starts = {t: sorted(x.start for x in calls[t]) for t in tags}
    rows = [t for group in pairs for t in pair.select(group, calls, ipis, raw, True)]
    actual, back, swap = [], [], []
    blocks = defaultdict(list)
    days = defaultdict(list)
    print("trial A B lines onset-index-B old-pulse other-pulse now history new flat truth cue falling")
    for i, (a, b, pulse) in enumerate(rows):
        blocks[a.tag].append(i)
        days[a.tag[:3]].append(i)
        actual.append(predict(a, b, raw, starts))
        back.append(predict(a, b, raw, starts, 8))
        swap.append(predict(b, a, raw, starts))
        print("trial", a.tag, b.tag, a.line, b.line, b.k, pulse, support(a, b, refs, ipis),
              *actual[-1])

    def errors(trials):
        x = np.stack(trials)
        return abs(x[:, :4]-x[:, 4:5])

    def savings(trials):
        e = errors(trials)
        return e[:, 1]-e[:, 2]

    e = errors(actual)
    g, placebo, flip = map(savings, (actual, back, swap))
    cue, falling = np.stack(actual)[:, 5:].T.astype(bool)
    weights = np.zeros(len(rows))
    strict = np.array([min(len(a.gaps), len(b.gaps)) >= 4 and pair.matches(a, b, 4)
                       and None not in (ipis[a.line], ipis[b.line])
                       and abs(ipis[a.line]-ipis[b.line]) <= .10 for a, b, _ in rows])
    for day, ix in days.items():
        weights[ix] = 1/(len(days)*len(ix))
        clean = [i for i in ix if not falling[i]]
        tight = [i for i in ix if strict[i]]
        print("audit", day, "strict", len(tight), "updates", cue[tight].sum(),
              "gain", g[tight].mean() if tight else None, "flip-all", flip[ix].mean())
        print("date", day, len(ix), cue[ix].sum(), "MAE", e[ix].mean(axis=0),
              "gain", g[ix].mean(), "past", placebo[ix].mean(),
              "clean", len(clean), g[clean].mean() if clean else None)
    print("overall", weights @ e, "gain", weights @ g, "past", weights @ placebo,
          "flip bounds", weights @ np.minimum(g, flip), weights @ np.maximum(g, flip))
    print("wins ties losses", (g > 0).sum(), (g == 0).sum(), (g < 0).sum())
    if len(days) > 1:
        for day in days:
            print("omit", day, np.mean([g[ix].mean() for key, ix in days.items() if key != day]))
    increments = weights*(flip-g)
    order = [i for i in np.argsort(-increments) if increments[i] > 0]
    running = weights @ g
    for i in order:
        if running >= 0:
            break
        running += increments[i]
        print("flip", rows[i][0].line, rows[i][1].line, running)
    by_day = [[g[ix].mean(), flip[ix].mean()] for ix in days.values()]
    alternatives = [np.mean(case) for case in product(*by_day)]
    print("whole-pair range", min(alternatives), max(alternatives))
    tables = []
    for ix in blocks.values():
        possible = weights[ix]*(e[ix, 1]-e[ix, 3])
        tables.append([possible @ np.roll(cue[ix], r) for r in range(len(ix))])
    draws = np.array([sum(z) for z in product(*tables)])
    print("rotations", (draws >= weights @ g - 1e-12).sum(), len(draws),
          "95th", np.percentile(draws, 95))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--spent", action="store_true")
    args = parser.parse_args()
    main(args.folder, args.spent)
