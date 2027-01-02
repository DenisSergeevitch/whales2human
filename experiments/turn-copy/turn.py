"""Signed turn where copying the change and aligning the headings disagree."""
import csv
import gzip
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parents[1]
GROUPS = ["199a 199b 199c", "182a 182b", "186a 186b", "244a 245a", "255b 255c", "259a 259b"]
M = 60000


def read(path, digest):
    file = BASE / path
    assert sha256(file.read_bytes()).hexdigest() == digest
    with gzip.open(file, "rt") as f:
        yield from csv.DictReader(f)


def inputs():
    wanted = {f"sw{year}_{tag}" for year, group in zip(("05", "17", "17", "19", "19", "19"), GROUPS)
              for tag in group.split()}
    minutes, buzz, trains = defaultdict(dict), defaultdict(set), defaultdict(set)
    for r in read("tagged-course/norway/headings.csv.gz",
                  "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"):
        if r["tag"] not in wanted:
            continue
        tag = r["tag"][-4:]
        start = datetime.fromisoformat(r["start_utc"]).replace(tzinfo=timezone.utc)
        e = round(start.timestamp()*1000) + M
        assert e not in minutes[tag]
        row = [float(r[k] or "nan") for k in ("heading_deg", "pitch_deg", "least_depth_m")]
        minutes[tag][e] = (*row, int(r["sonar"] == "yes"), r["usable"] in ("yes", "care"))
    excluded = 0
    for r in read("dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz",
                  "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"):
        if r["ind"] not in wanted:
            continue
        try:
            t, duration = (round(1000 * float(r[k])) for k in ("GMTtime", "duration"))
            if duration <= 0:
                raise ValueError
        except (ValueError, OverflowError):
            excluded += 1
            continue
        if r["label"] == "BUZZ":
            buzz[r["ind"][-4:]].add(t)
        else:
            assert r["label"] == "RC"
            trains[r["ind"][-4:]].add((t, t+duration))
    print("Invalid marks dropped on included tags", excluded)
    return minutes, {k: sorted(v) for k, v in buzz.items()}, {k: disjoint(v) for k, v in trains.items()}


def rc(intervals, start, end):
    def accumulated(at):
        i = bisect_right(intervals, (at, math.inf))
        if not i:
            return 0
        left, right, before = intervals[i-1]
        return before + min(at, right) - left
    return (accumulated(end) - accumulated(start)) / 1000


def disjoint(intervals):
    result = []
    for a, b in sorted(intervals):
        if result and result[-1][1] >= a:
            x, y, total = result.pop()
            result.append((x, max(y, b), total))
        else:
            total = 0
            if result:
                x, y, total = result[-1]
                total += y-x
            result.append((a, b, total))
    return result


def turn(earlier, later):
    return (math.sin(math.radians(later[0] - earlier[0])) *
            math.cos(math.radians(earlier[1])) * math.cos(math.radians(later[1])))


def angle(a, b):
    return ((round(10*a[0]) - round(10*b[0]) + 1800) % 3600 - 1800) / 10


@dataclass
class Case:
    group: int
    a: str
    b: str
    t: int
    d: float
    h: float
    features: list
    y: float

    @property
    def name(self):
        return f"{self.a}/{self.b}/{self.t}"


def history(rows, sounds, trains, e):
    table = [rows.get(e-i*M) for i in range(4, -1, -1)]
    if any(not row or not row[4] or not all(map(math.isfinite, row[:3])) for row in table):
        return
    v = table[-1]
    if v[2] < 100 or rc(trains, e-2*M, e) < 10:
        return
    j = [bisect_left(sounds, e-i*M) for i in range(6)]
    recent = sounds[j[1]:j[0]]
    old = sounds[j[4]:j[3]]
    x = [v[2], v[1], v[2]-table[-2][2], v[2]-table[0][2], turn(table[-2], v),
         turn(table[-4], table[-3]), rc(trains, e-5*M, e), j[0]-j[5],
         int(bool(recent)), int(bool(old)), max(row[3] for row in table)]
    return table[-2], v, x, recent+old


def cases(data, offset=0, report=False):
    minutes, buzz, trains = data
    out = []
    for group, tagset in enumerate(GROUPS):
        tags = tagset.split()
        counts = Counter()
        for a, b in zip(tags, tags[1:]+tags[:1]):
            times = sorted(minutes[a])
            for t, now in sorted(minutes[b].items()):
                counts["ends"] += 1
                j = bisect_right(times, t-15000-offset)
                if j == 0 or times[j-1]+offset <= t-75000:
                    counts["clock"] += 1
                    continue
                u = times[j-1]
                ah = history(minutes[a], buzz[a], trains[a], u)
                bh = history(minutes[b], buzz[b], trains[b], t)
                if not ah or not bh:
                    counts["history"] += 1
                    continue
                prev, curr, ax, marked = ah
                if any(bisect_left(buzz[b], q+offset-1000) < bisect_right(buzz[b], q+offset+1000)
                       for q in marked):
                    counts["simultaneous"] += 1
                    continue
                d, h = angle(curr, prev), angle(curr, now)
                if d*h >= 0 or min(abs(d), abs(h)) < 15 or max(abs(d), abs(h)) > 165:
                    counts["agreement_or_small"] += 1
                    continue
                features = ax + bh[2] + [math.sin(math.radians(h)), math.cos(math.radians(h)),
                                         (t-u-offset)/1000, abs(curr[2]-now[2])]
                nxt = minutes[b].get(t+M)
                if nxt is None or not all(map(math.isfinite, nxt[:2])):
                    counts[f"unscored_cue{ax[8]}"] += 1
                    continue
                counts["scored"] += 1
                out.append(Case(group, a, b, t, d, h, features, turn(now, nxt)))
        if report:
            print(tagset, dict(counts))
    return out


def forecast(cases, verbose=False):
    g = np.array([c.group for c in cases])
    x = np.array([c.features for c in cases])
    y = np.array([c.y for c in cases])
    sign = np.sign([c.d for c in cases])
    losses = []
    if len(set(g)) < 3:
        print("Insufficient groups")
        return
    if verbose:
        print("group n cue stale disagree   zero history copy align ordinary stale")
    for group in np.unique(g):
        test = g == group
        train = ~test
        std = x[train].std(0)
        z = (x-x[train].mean(0)) / np.where(std > 1e-12, std, 1)
        z[:, std <= 1e-12] = 0
        avg = y[train].mean()
        matrix = z[train].T @ z[train] + 10*np.eye(z.shape[1])
        coef = np.linalg.solve(matrix, z[train].T @ (y[train]-avg))
        p = avg + z[test] @ coef
        current, stale = x[test, 8], x[test, 9]
        step = .15*sign[test]
        estimates = np.array([np.zeros(len(p)), p, p+step*current, p-step*current,
                              p+step*x[train, 8].mean(), p+step*stale])
        loss = (np.clip(estimates, -1, 1) - y[test])**2
        losses.append(loss.mean(axis=1))
        if verbose:
            print(GROUPS[group][:3], len(p), int(current.sum()), int(stale.sum()),
                  int(sum(stale != current)), *[f"{e:.9f}" for e in losses[-1]])
            ii = np.flatnonzero(current)
            if len(ii):
                for j in sorted({ii[np.argmin(loss[1, ii]-loss[2, ii])], ii[np.argmax(loss[1, ii]-loss[2, ii])]}):
                    c = cases[np.flatnonzero(test)[j]]
                    print(" ", c.name, c.d, c.h, "S", round(c.y, 5),
                          "history, copy", np.round(np.clip(estimates[1:3, j], -1, 1), 5))
    mean = np.mean(losses, axis=0)
    print("n cue groups wins", len(g), int(x[:, 8].sum()), len(losses),
          sum(int(row[2]<row[1]) for row in losses), "MSE", *[f"{e:.9f}" for e in mean],
          "gain %", round(100*(1-mean[2]/mean[1]), 4))


def main():
    data = inputs()
    original = cases(data, report=True)
    signature = "\n".join(sorted(f"{c.name}/{c.features[8]}/{c.features[9]}" for c in original))
    print("Case and cue SHA256", sha256(signature.encode()).hexdigest())
    forecast(original, True)
    print("Omit and refit")
    for name, omit in [(tags[:3], {i}) for i, tags in enumerate(GROUPS)] + [("care", {0, 1})]:
        print(name, end=" ")
        forecast([c for c in original if c.group not in omit])
    print("No sonar", end=" ")
    forecast([c for c in original if not (c.features[10] or c.features[21])])
    print("No B buzz", end=" ")
    forecast([c for c in original if not c.features[19]])
    for seconds in [-60, -15, 15, 60]:
        print("A shift", seconds, end=" ")
        forecast(cases(data, seconds*1000))


if __name__ == "__main__":
    main()
