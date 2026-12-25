"""T01. Audit actual departures and prediction errors. See surface-pairs-plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations, product
from math import floor
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

DAYS = ("106ab", "114ab", "119ab", "078abc", "090ab", "091ab", "100ab", "133ab")
RELEASE = {"078a": 35600, "090b": 32485, "106a": 30655, "106b": 32175,
           "114b": 23390, "119a": 33470, "119b": 31620}
HASH = {name: h for h, name in (l.split() for l in
        Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
HASH.update({
    "S06/sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "S06/sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
})


class Call(NamedTuple):
    row: int
    tag: str
    wearer: bool
    gaps: tuple
    t: tuple

    @property
    def fast(self):
        return sum(self.gaps) < .5


def checked(file, key):
    if sha256(file.read_bytes()).hexdigest() != HASH[key]:
        raise ValueError(key)
    return file


def links(s01):
    calls, marks = defaultdict(list), defaultdict(list)
    with checked(s01, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            g = tuple(float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            t = tuple(accumulate(g, initial=float(r["TsTo"])))
            marks[tag].extend((s, n) for s in t)
            if len(g) >= 4 and min(g[:4]) > 0:
                calls[tag].append(Call(n, tag, r["Whale"] == "1", g[:4], t[:5]))
    for day in DAYS:
        pairs = []
        for a, b in combinations([day[:3]+s for s in day[3:]], 2):
            bins = defaultdict(list)
            for x, y in product(calls[a], calls[b]):
                if all(abs(u-v) < .002 for u, v in zip(x.gaps, y.gaps)):
                    bins[round(y.t[0]-x.t[0])].append((x, y))
            sizes = Counter({k: len(v) for k, v in bins.items()}).most_common()
            print("clock", a, b, len(calls[a]), len(calls[b]), sizes[:2])
            if sizes and sizes[0][1] >= 5 and (len(sizes) == 1 or sizes[0][1] > sizes[1][1]):
                pairs.extend(bins[sizes[0][0]])
        many = Counter(c.row for p in pairs for c in p)
        tally = Counter()
        for x, y in pairs:
            if max(many[x.row], many[y.row]) > 1:
                tally["multiple"] += 1
            elif x.wearer == y.wearer:
                tally["both" if x.wearer else "neither"] += 1
            elif x.fast != y.fast:
                tally["tempo"] += 1
            elif any(n != c.row and abs(s-u) < .002 for c in (x, y)
                     for u in c.t for s, n in marks[c.tag]):
                tally["competing"] += 1
            else:
                tally["directed"] += 1
                yield (x, y) if x.wearer else (y, x)
        print("screen", day, len(pairs), dict(tally))


def sensors(folder, tag):
    year = "16" if tag.startswith("133") else ("14" if tag[0] == "1" else "15")
    name = f"sw{year}_{tag}prh{'13' if tag == '133b' else '10'}.mat"
    if not (folder/name).exists():
        print("missing", name)
        return None
    m = loadmat(checked(folder/name, "S06/"+name), squeeze_me=True,
                variable_names=["fs", "p", "pitch"])
    rate = float(m["fs"])
    if rate != (12.5 if tag == "133b" else 10):
        raise ValueError(name)
    end = int((RELEASE[tag]-30)*rate) if tag in RELEASE else None
    p = m["p"][:end].astype(float)
    pitch = np.degrees(m["pitch"][:end])
    depth = np.full(len(p), np.nan)
    depth[4:] = np.median(np.lib.stride_tricks.sliding_window_view(p, 5), axis=1)
    lag = round(5*rate)
    velocity = np.full(len(p), np.nan)
    velocity[lag:] = (depth[lag:]-depth[:-lag])*rate/lag
    return rate, np.array([depth, velocity, pitch])


def window(c, sensors, shift, listener):
    if sensors is None:
        return None
    fs, data = sensors
    adjust = shift - (7446.3355 if c.tag == "133a" else 0)
    i, j = (floor((t+adjust)*fs) for t in (c.t[0], c.t[4]))
    start, stop = i-round(5*fs), j+(round(60*fs) if listener else 0)
    if start < 0 or stop >= data.shape[1] or not np.isfinite(data[:, start:stop+1]).all():
        return None
    p, v, pitch = data
    return (max(p[i:j+1]), max(v[start:j+1]), min(pitch[start:j+1]),
            p[j]+60*v[j], max(p[j:stop+1]), p[i])


def contrast(groups):
    """Equal weight per date. Exact one-sided sign flips, exploratory."""
    if not groups:
        return "no pairs"
    means = [mean(g) for g in groups.values()]
    top = max(groups, key=lambda d: (len(groups[d]), d))
    other = [mean(g) for d, g in groups.items() if d != top]
    p = sum(sum(x*s for x, s in zip(means, signs)) >= sum(means)-1e-10
            for signs in product((-1, 1), repeat=len(means))) / 2**len(means)
    return (f"days={len(groups)} gain={mean(means):.6f} p={p:.6f} "
            f"omit={top} remaining={mean(other) if other else None}")


def score(pairs, traces, shift, veto):
    last, scores, counts = {}, defaultdict(list), Counter()
    for a, b in sorted(pairs, key=lambda p: (p[1].tag, p[1].t[4], p[1].row)):
        x = window(a, traces[a.tag], shift, False)
        y = window(b, traces[b.tag], shift, True)
        if x is None or y is None:
            reason = "coverage"
        elif y[0] > 10:
            reason = "deep"
        elif veto and (y[1] >= .9 or y[2] <= -10):
            reason = "moving"
        elif b.t[4]-last.get(b.tag, -1e9) <= 60:
            reason = "repeat"
        else:
            reason = "score"
            last[b.tag] = b.t[4]
            scores[b.tag[:3]].append((a.fast, bool(y[3] > 30), bool(y[4] > 30)))
        counts[reason, int(a.fast)] += 1
        if shift == 0 and veto:
            print("case", a.row, b.row, b.tag, int(a.fast), reason,
                  None if y is None else tuple(round(float(q), 4) for q in y))
        elif reason == "score":
            print("kept", a.row, b.row, scores[b.tag[:3]][-1])
    print("scenario", shift, veto, dict(counts))
    for d, rows in sorted(scores.items()):
        print("predictions", d, rows)
    for i in (0, 1, 2):
        # 0 sound, 1 extrapolation, 2 no departure
        print("matrix", i, "prediction/outcome", dict(Counter(
            (int(i < 2 and r[i]), int(r[2])) for rows in scores.values() for r in rows)))
        if i:
            print(contrast({d: [int(r[0] == r[2])-int((i < 2 and r[i]) == r[2]) for r in rows]
                            for d, rows in scores.items()}))


if __name__ == "__main__":
    linked = list(links(Path(sys.argv[1])))
    data = {t: sensors(Path(sys.argv[2]), t) for t in sorted({c.tag for p in linked for c in p})}
    for offset, guard in ((0, True), (-1, True), (1, True), (0, False)):
        score(linked, data, offset, guard)
