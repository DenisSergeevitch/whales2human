"""Predict a turn after three clicks. CSV row numbers include the header."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product, accumulate
from math import floor
from pathlib import Path
import csv

import numpy as np
from scipy.io import loadmat

DAYS = ("106ab", "114ab", "119ab", "061b", "078abc", "085a", "090ab")
TAGS = {d[:3] + t for d in DAYS for t in d[3:]}
LIMIT = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}
LEDGER = Path(__file__).resolve().parents[1] / "inputs.sha256"
HASH = {name: h for h, name in (line.split() for line in LEDGER.read_text().splitlines())}
RETAGS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Bad digest on {path.name}")
    return path


@dataclass
class Call:
    row: int
    tag: str
    wearer: bool
    time: tuple
    gaps: tuple

    @property
    def accelerated(self):
        return self.gaps[1] <= .9 * self.gaps[0]


def close(a, b, k=2, tol=.002):
    return (len(a.gaps) >= k and len(b.gaps) >= k
            and min(a.gaps[:k] + b.gaps[:k]) > 0
            and max(abs(x-y) for x, y in zip(a.gaps[:k], b.gaps[:k])) < tol)


def links(dialogues, retags):
    """Rebuild day offsets from five clicks, then match the opening two gaps."""
    calls, pulses, credits = defaultdict(list), defaultdict(list), defaultdict(list)
    for path, is_credit in [(checked(dialogues, HASH["S01/sperm-whale-dialogues.csv"]), False),
                            (checked(retags, RETAGS), True)]:
        with path.open(newline="") as stream:
            for i, r in enumerate(csv.DictReader(stream), 2):
                tag = r["REC"][2:6]
                if tag not in TAGS or (is_credit and not r["Focal"]):
                    continue
                n = int(r["nClicks"])
                if is_credit:
                    n = min(n, 3)
                gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, n))
                time = tuple(accumulate(gaps, initial=float(r["TsTo"])))
                wearer = bool(float(r["Focal"])) if is_credit else r["Whale"] == "1"
                if not is_credit:
                    pulses[tag].extend((i, t) for t in time)
                if len(gaps) >= 2 and min(gaps[:2]) > 0:
                    (credits if is_credit else calls)[tag].append(Call(i, tag, wearer, time, gaps))
    pairs, five = [], []
    for day in DAYS:
        for i, j in combinations(day[3:], 2):
            a, b = day[:3] + i, day[:3] + j
            matched = [(x, y, round(y.time[0] - x.time[0])) for x, y in product(calls[a], calls[b])
                       if close(x, y)]
            modes = Counter(o for x, y, o in matched if close(x, y, 4)).most_common()
            if not modes or modes[0][1] < 5 or (len(modes) > 1 and modes[1][1] == modes[0][1]):
                continue
            pairs.extend((x, y) for x, y, o in matched if o == modes[0][0])
            five.extend((x, y) for x, y, o in matched if o == modes[0][0] and close(x, y, 4))
            print("clock seconds, anchor links", a, b, modes[0])

    def competition(c, k):
        return any(i != c.row and abs(u-t) < .002 for t in c.time[:k] for i, u in pulses[c.tag])

    def clean(pairs, k):
        multiplicity = Counter(c.row for pair in pairs for c in pair)
        rejected = Counter()
        for x, y in pairs:
            if max(multiplicity[x.row], multiplicity[y.row]) > 1:
                rejected["multiple"] += 1
            elif x.wearer == y.wearer:
                rejected["both" if x.wearer else "neither"] += 1
            elif competition(x, k) or competition(y, k):
                rejected["competing"] += 1
            elif k == 5 and (sum(x.gaps[:4]) < .5) != (sum(y.gaps[:4]) < .5):
                rejected["tempo"] += 1
            else:
                yield (x, y) if x.wearer else (y, x)
        print(k, "clicks, matched, rejected", len(pairs), dict(rejected))

    def credit(c):
        return [v.wearer for v in credits[c.tag] if abs(v.time[0]-c.time[0]) < .001
                and close(v, c, tol=.001)] == [c.wearer]

    anchors = {(a.row, b.row) for a, b in clean(five, 5)}
    assert len(anchors) == 97
    source = list(clean(pairs, 3))
    agree = [(a, b) for a, b in source if a.accelerated == b.accelerated]
    valid = [(a, b, (a.row, b.row) in anchors) for a, b in agree if credit(a) and credit(b)]
    print("directed, acceleration agrees, plus S19A", len(source), len(agree), len(valid))
    print("roles and cue", dict(Counter((a.tag, b.tag, int(a.accelerated)) for a, b, _ in valid)))
    return sorted(valid, key=lambda x: (x[1].tag, x[1].time[2]))


def traces(root, pairs):
    out = {}
    for tag in sorted({c.tag for a, b, _ in pairs for c in (a, b)}):
        path = root / ("sw" + ("14" if tag[0] == "1" else "15") + "_" + tag + "prh10.mat")
        data = loadmat(checked(path, HASH["S06/" + path.name]), squeeze_me=True,
                       variable_names=["head", "pitch", "p", "fs"])
        assert data["fs"] == 10
        end = (LIMIT[tag]-30)*10 if tag in LIMIT else len(data["head"])
        head = data["head"][:end]
        # Smooth each finite stretch separately to avoid bridging missing samples.
        h = np.full(end, np.nan)
        edges = np.diff(np.r_[False, np.isfinite(head), False].astype(int))
        for lo, hi in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            if hi-lo >= 5:
                h[lo+4:hi] = np.convolve(np.degrees(np.unwrap(head[lo:hi])),
                                         np.full(5, .2), mode="valid")
        out[tag] = np.array([h, np.degrees(data["pitch"][:end]), data["p"][:end]])
    return out


def series(c, data, shift, follow):
    t = floor(10*c.time[2]) + shift
    start = min(t-20, floor(10*c.time[0])+shift) if follow else t-20
    stop = t + (50 if follow else 0)
    m = data[c.tag]
    if start < 0 or stop >= m.shape[1]:
        return "coverage"
    win = m[:, start:stop+1]
    if not np.isfinite(win).all():
        return "missing"
    if abs(win[1]).max() > 60:
        return "pitch"
    return m, t, start


def turn(a):
    h, t, _ = a
    return h[0, t-10]-h[0, t-20], h[0, t]-h[0, t-10]


def eligible(a, b, mode):
    x, y = turn(a)
    if x+y == 0:
        return False
    if mode == "strict" and (abs(x+y) < 5 or x*y <= 0 or min(abs(x), abs(y)) < 1):
        return False
    if mode == "broad" and (abs(x+y) < 2 or x*y <= 0):
        return False
    if mode != "all":
        h, t, start = b
        if np.ptp(h[0, start:t+1]) > (3 if mode == "strict" else 6):
            return False
    return True


def select(pairs, data, mode, shift=0, anchor=False, only_b=False):
    counts, records = Counter(), []
    last = defaultdict(lambda: -np.inf)
    for a, b, agreed in pairs:
        if anchor and not agreed:
            continue
        x = series(a, data, 0 if only_b else shift, False)
        y = series(b, data, shift, True)
        arm = int(a.accelerated)
        if isinstance(x, str) or isinstance(y, str):
            counts[(x if isinstance(x, str) else y, arm)] += 1
        elif not eligible(x, y, mode):
            counts[("motion", arm)] += 1
        elif b.time[2] - last[b.tag] < 5:
            counts[("overlap", arm)] += 1
        else:
            last[b.tag] = b.time[2]
            ha, i, _ = x
            hb, j, _ = y
            direction = np.sign(sum(turn(x)))
            delta = direction * (hb[0,j+50]-hb[0,j])
            label = int(delta >= 5) - int(delta <= -5)
            sep = abs((ha[0,i]-hb[0,j]+180)%360-180)
            features = np.array([abs(sum(turn(x)))/5, direction*sum(turn(y))/5,
                                 ha[1,i]/20, hb[1,j]/20, sep/45, ha[2,i]/50, hb[2,j]/50])
            records.append((a.tag[:3], a.row, b.row, a.accelerated,
                            int(direction), label, features))
    print(mode, "shift", shift, "five", anchor, "B-only", only_b, "n", len(records), dict(counts))
    return records


def score(rows, pool, omit=None, details=False):
    bydate = defaultdict(list)
    # Pool all motion types on other dates. Omit a date from both the
    # prediction set and the neighbor search for each sensitivity check.
    for day, ai, bi, fast, side, event, x in rows:
        if day == omit:
            continue
        train = [(np.linalg.norm(r[-1]-x), r[1], r[5] == 1) for r in pool if r[0] not in (day, omit)]
        neighbors = sorted(train)[:5]
        if len(neighbors) < 5:
            continue
        p = (1 + sum(y for _, _, y in neighbors)) / 7
        bydate[day].append((ai, bi, side, event, p, fast))
    if not bydate:
        print("Omit", omit, "No score available.")
        return
    losses = []
    for day, data in bydate.items():
        values = []
        for i, (ai, bi, side, event, p, fast) in enumerate(data):
            hit = event == 1
            q = 1.5*p/(1+.5*p)
            pred = [p, q if fast else p, q, q if data[i-1][-1] else p]
            err = [(v-hit)**2 for v in pred]
            values.append(err)
            if details and omit is None:
                print(day, ai, bi, side, int(fast), event, "base/cue", *(round(v,5) for v in pred[:2]))
        losses.append(np.mean(values, axis=0))
        if omit is None:
            print(day, "arm/direction", dict(Counter((int(z[-1]), z[3]) for z in data)),
                  "Brier", np.round(losses[-1], 6))
    print("Omit", omit, "Brier", np.round(np.mean(losses, axis=0), 6),
          "scored", {k: len(v) for k, v in bydate.items()})


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for key in ["s01", "s19a", "s06"]:
        cli.add_argument(key, type=Path)
    cli.add_argument("--details", action="store_true")
    args = cli.parse_args()
    pairs = links(args.s01, args.s19a)
    data = traces(args.s06, pairs)
    print("available", sorted(data))
    print("Brier order: prior, acceleration, always, shifted")
    # The last two checks shift only B's samples. They are post hoc.
    for shift, anchor, only_b in [(0, False, False), (0, True, False), (-10, False, False),
                                  (10, False, False), (-10, False, True), (10, False, True)]:
        pool = select(pairs, data, "all", shift, only_b=only_b)
        for mode in ["strict", "broad", "all"]:
            if mode == "all" and (shift or anchor):
                continue
            rows = select(pairs, data, mode, shift, anchor, only_b) if mode != "all" else pool
            print("A turn signs", dict(Counter(r[4] for r in rows)))
            score(rows, pool, details=args.details)
            if not (shift or anchor):
                for day in sorted({p[0] for p in pool}):
                    score(rows, pool, omit=day)
