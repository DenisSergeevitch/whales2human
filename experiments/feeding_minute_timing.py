"""T-878. See buzz-second-plan.md for times, units and comparison rules."""
import argparse
import csv
import hashlib
import io
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import numpy as np
import rdata

MIN = 60_000
GROUPS = ("199abc", "182ab", "186ab")
WINDOWS = {"182": ("2017-07-01T17:36", "2017-07-01T22:18"),
           "186": ("2017-07-05T23:40", "2017-07-06T04:12")}


def utc(s):
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()*1000)


def load(rd, zip_path):
    for path, sha in [
        (rd, "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
        (zip_path, "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5")
    ]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Unexpected input {path.name}")
    names = {("sw05_" if d.startswith("199") else "sw17_") + d[:3] + c
             for d in GROUPS for c in d[3:]}
    marks = defaultdict(list)
    with zipfile.ZipFile(zip_path) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for line, row in enumerate(csv.DictReader(io.TextIOWrapper(f, newline="")), 2):
            if row["ind"] in names:
                marks[row["ind"]].append((round(Decimal(row["sfromtot"])*1000), line))
    table = rdata.read_rda(rd)["mtab"]
    tags = {}
    for group in GROUPS:
        day = group[:3]
        for letter in group[3:]:
            name = day + letter
            key = ("sw05_" if day == "199" else "sw17_") + name
            g = table[table.Tag_ID == key]
            sec, elapsed, depth, rate, count = g[
                ["Start_UTC", "sfromtot", "depth_first", "fl_rate", "nBUZZ"]
            ].to_numpy(dtype=float, na_value=np.nan).T
            origin = sec - elapsed
            assert len(sec) and np.ptp(origin) < .0005
            start = round(np.median(origin)*1000)
            time = np.rint(1000*sec).astype(np.int64)
            assert np.all(np.diff(time) == MIN) and g.index.is_unique
            good = (g.Session == "Baseline").fillna(False).to_numpy(bool)
            if day in WINDOWS:
                lo, hi = map(utc, WINDOWS[day])
                good &= (time >= lo) & (time <= hi)
            events = sorted((start + t, line) for t, line in marks[key])
            assert events and len({t for t, _ in events}) == len(events)
            tags[name] = Tag(name, time, depth, rate, count, good, events,
                             g.index.to_numpy())
    return tags


@dataclass
class Tag:
    name: str
    time: np.ndarray
    z: np.ndarray
    rate: np.ndarray
    count: np.ndarray
    baseline: np.ndarray
    events: list
    row: np.ndarray

    def clocks(self, shift, log):
        bins = defaultdict(list)
        for t, line in self.events:
            t += shift
            bins[(t-self.time[0])//MIN].append((t, line))
        if log:
            known = np.flatnonzero(np.isfinite(self.count))
            agree = sum(len(bins[j]) == self.count[j] for j in known)
            print("clock", self.name, "starts", len(self.events), "in known bins",
                  sum(len(bins[j]) for j in known), "agree", agree, "/", len(known),
                  "unknown", len(self.time)-len(known))
        return bins

    def history(self, i):
        z = self.z[i-5:i+1]
        f = self.rate[i-5:i]
        k = self.count[i-5:i]
        if not all(np.isfinite(x).all() for x in [z, f, k]):
            return None
        last = z[-1]-z[-2]
        previous = np.flatnonzero(k[:-1] > 0)
        return [z[-1], last, z[-2]-z[-3], abs(last), z[-1]-z[0],
                f[-1], f.mean(), k[-1], k[:-1].sum(),
                4-previous[-1] if len(previous) else 5]


@dataclass
class Trial:
    a: str
    b: str
    t: int
    k: int
    r: float
    y: float
    pre: float
    x: list
    locator: tuple

    def augmented(self, r):
        return self.x + [r, r*self.x[1]]


def trials(a, b, guard, shift, details):
    bins = a.clocks(shift, details)
    lost = Counter()
    keep = []
    for j, t in enumerate(b.time):
        i = (t-guard-a.time[0])//MIN
        if j+1 == len(b.time):
            lost["end"] += 1
        elif j < 5 or not 5 <= i < len(a.time):
            lost["grid"] += 1
        elif not (a.baseline[i-5:i+1].all() and b.baseline[j-5:j+2].all()):
            lost["window"] += 1
        elif not np.isfinite(b.z[j+1]):
            lost["target"] += 1
        elif (bh := b.history(j)) is None or (ah := a.history(i)) is None:
            lost["history"] += 1
        elif ah[7] == 0:
            lost["no_positive"] += 1
        elif ah[7] != len(bins[i-1]):
            lost["count"] += 1
        else:
            last, line = bins[i-1][-1]
            k = len(bins[i-1])
            u = a.time[i]
            r = (last-a.time[i-1])/MIN - k/(k+1)
            assert guard <= t-u < guard+MIN and a.time[i-1] <= last < u
            h = (u-MIN-b.time[0])//MIN
            assert j-5 <= h-1 and b.time[h] <= u-MIN < b.time[h+1]
            x = bh + ah + [abs(bh[0]-ah[0]), (t-u)/1000]
            keep.append(Trial(a.name, b.name, int(t), k, r, b.z[j+1]-bh[0],
                              b.z[h]-b.z[h-1], x, (a.row[i-1], b.row[j], line)))
    assert len(keep)+lost.total() == len(b.time)
    print(a.name, b.name, len(keep), "/", len(b.time), dict(lost))
    return keep


def fit(x, y):
    x = np.asarray(x)
    # Range detects exact constants even when floating-point SD is tiny.
    use = np.ptp(x, axis=0) > 0
    mu, sd = x[:, use].mean(axis=0), x[:, use].std(axis=0)
    z = (x[:, use]-mu)/sd
    bias = np.mean(y)
    slope = np.linalg.solve(z.T@z + 20*np.eye(z.shape[1]), z.T@(y-bias))
    return lambda f: bias + ((np.asarray(f)[use]-mu)/sd)@slope


def evaluate(train, test):
    y = np.array([q.y for q in train])
    own = fit([q.x[:10] for q in train], y)
    hist = fit([q.x for q in train], y)
    full = fit([q.augmented(q.r) for q in train], y)
    blocks = defaultdict(list)
    for q in test:
        blocks[q.a, q.b, q.k].append(q)
    for q in test:
        q.pred = np.array([0., q.x[1], own(q.x[:10]), hist(q.x), full(q.augmented(q.r))])
        q.loss = abs(q.pred-q.y)
        # Every other row supplies r exactly once across nonzero shifts.
        decoy = [abs(full(q.augmented(p.r))-q.y)
                 for p in blocks[q.a, q.b, q.k] if p is not q]
        q.rot = np.mean(decoy) if decoy else np.nan


def gain(rows):
    return np.mean([q.loss[3]-q.loss[4] for q in rows])


def report(label, rows):
    if not rows:
        print(label, 0)
        return
    rot = [q for q in rows if np.isfinite(q.rot)]
    print(label, len(rows), "MAE zero repeat own history full",
          *np.round(np.mean([q.loss for q in rows], axis=0), 6),
          "gain", round(gain(rows), 6), "wins ties",
          sum(int(q.loss[4] < q.loss[3]) for q in rows),
          sum(int(q.loss[4] == q.loss[3]) for q in rows),
          "matched n full shifted", len(rot),
          *([round(np.mean([q.loss[4] for q in rot]), 6),
             round(np.mean([q.rot for q in rot]), 6)] if rot else []))


def diagnostics(rows):
    hours = sorted({q.t//(60*MIN) for q in rows})
    for h in hours:
        rest = [q for q in rows if q.t//(60*MIN) != h]
        if rest:
            stamp = datetime.fromtimestamp(h*3600, timezone.utc)
            print("omit", stamp.strftime("%m-%dT%H"), len(rest), round(gain(rest), 6))
    spaced, last = [], {}
    for q in rows:
        if q.t >= last.get(q.b, 0)+6*MIN:
            spaced.append(q)
            last[q.b] = q.t
    report("spaced", spaced)
    report("single", [q for q in rows if q.k == 1])
    report("underway", [q for q in rows if q.pre*q.y > 0])
    report("other", [q for q in rows if q.pre*q.y <= 0])
    if rows:
        for label, q in [("worst", max(rows, key=lambda q: q.loss[4])),
                         ("cost", max(rows, key=lambda q: q.loss[4]-q.loss[3])),
                         ("benefit", max(rows, key=lambda q: q.loss[3]-q.loss[4]))]:
            print(label, q.a, *q.locator, "prior actual predictions",
                  *np.round([q.pre, q.y, *q.pred], 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("minutes", type=Path)
    parser.add_argument("buzz", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = load(args.minutes, args.buzz)
    primary = {}
    for guard, shift in [(MIN, 0), (2*MIN, 0), (MIN, -5000), (MIN, 5000)]:
        print("guard shift ms", guard, shift)
        first = (guard, shift) == (MIN, 0)
        by_day = {}
        for group in GROUPS:
            day = group[:3]
            names = [day+letter for letter in group[3:]]
            rows = []
            for a, b in zip(names, names[1:]+names[:1]):
                rows.extend(trials(tags[a], tags[b], guard, shift, first))
            ids = {(q.b, q.t) for q in rows}
            assert len(ids) == len(rows)
            if first:
                primary[day] = ids
            print(day, len(ids), "shared B intervals", len(ids & primary[day]))
            by_day[day] = rows
        train = by_day.pop("199")
        if not train:
            print("No training rows")
            continue
        test = by_day["182"]+by_day["186"]
        evaluate(train, test)
        for day, rows in by_day.items():
            report(day, rows)
            for a in sorted({q.a for q in rows}):
                report(a, [q for q in rows if q.a == a])
            if first:
                diagnostics(rows)
        if args.details:
            print("row A B t_ms A_bin B_boundary csv_line k r y zero repeat own history full rotloss")
            for q in test:
                print("row", q.a, q.b, q.t, *q.locator, q.k, q.r, q.y, *q.pred, q.rot)


if __name__ == "__main__":
    main()
