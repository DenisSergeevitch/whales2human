"""Pursuit spacing on A and restricted wait on B."""
import csv
import gzip
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from math import log2
from pathlib import Path

import numpy as np

FILE = Path(__file__).resolve().parents[1] / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
GROUPS = ["199a 199b 199c", "182a 182b", "186a 186b", "241a 241b",
          "244a 245a", "255b 255c", "259a 259b"]
TAGS = {f"sw{year}_{tag}" for group, year in zip(GROUPS, ["05", "17", "17"]+["19"]*4)
        for tag in group.split()}


def read():
    assert sha256(FILE.read_bytes()).hexdigest() == "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
    items = defaultdict(list)
    invalid = 0
    with gzip.open(FILE, "rt") as f:
        for r in csv.DictReader(f):
            if r["ind"] not in TAGS:
                continue
            try:
                start, duration = (round(float(r[k])*1000) for k in ("GMTtime", "duration"))
                if duration <= 0:
                    raise ValueError
            except (ValueError, OverflowError):
                invalid += 1
                continue
            items[r["ind"][-4:], r["label"]].append((start, start+duration))
    print("Invalid or zero ms", invalid)
    tracks = {}
    for key, rows in items.items():
        runs = []
        for start, end in sorted(rows):
            if runs and runs[-1][1]>=start:
                runs[-1] = (runs[-1][0], max(runs[-1][1], end))
            else:
                runs.append((start, end))
        tracks[key] = runs
    return tracks


def effort(intervals, t):
    j = bisect_left(intervals, (t,))
    n = 0
    for i in range(j-1, -1, -1):
        a, b = intervals[i]
        if b <= t-300000:
            break
        n += min(b, t)-max(a, t-300000)
    return n/60000


@dataclass
class Issue:
    group: int
    a: str
    b: str
    time: int
    rc: int
    x: list
    compression: bool
    older: bool
    wait: float

    def stamp(self):
        return f"{self.a}/{self.b}/{self.time}/{int(self.compression)}/{int(self.older)}/{round(self.wait*1000)}"


def opportunities(tracks, shift=0, first=False, verbose=False):
    out = []
    for g, group in enumerate(GROUPS):
        tags = group.split()
        count = Counter()
        for a, b in zip(tags, tags[1:]+tags[:1]):
            a_buzz = tracks[a, "BUZZ"]
            a_rc = tracks[a, "RC"]
            b_buzz = tracks[b, "BUZZ"]
            b_rc = tracks[b, "RC"]
            starts = [e[0] for e in b_buzz]
            seen = set()
            for i, (s, e) in enumerate(a_buzz):
                count["onsets"] += 1
                t = s + shift + 3000
                if (i < 3 or e-s < 3000 or
                        min(a_buzz[0][0], a_rc[0][0])+shift > t-300000 or
                        min(b_buzz[0][0], b_rc[0][0]) > t-300000):
                    count["insufficient"] += 1
                    continue
                seq = [event[0]+shift for event in a_buzz[i-3:i+1]]
                g1, g2, g3 = gaps = [q-p for p, q in zip(seq, seq[1:])]
                if min(gaps)<5000 or max(gaps)>180000 or g2==g3:
                    count["spacing"] += 1
                    continue
                k = bisect_left(b_rc, (t,))-1
                j = bisect_left(starts, t)
                if (k < 0 or b_rc[k][0] > t-5000 or b_rc[k][1] < t or j < 3 or
                        b_buzz[j-1][1] > t-10000 or starts[j-1] < t-300000):
                    count["B history"] += 1
                    continue
                if any(bisect_left(starts, q-1000)<bisect_left(starts, q+1001) for q in seq):
                    count["possible copy"] += 1
                    continue
                if first and k in seen:
                    count["repeat"] += 1
                    continue
                seen.add(k)
                if max(b_rc[-1][1], b_buzz[-1][1]) < t+30000:
                    count["missing"] += 1
                    continue
                own = [log2(x/1000) for x in (t-b_rc[k][0], t-starts[j-1],
                                                starts[j-2]-starts[j-3], starts[j-1]-starts[j-2])]
                own += [j-bisect_left(starts, t-300000), effort(b_rc, t)]
                joint = [log2(x/1000) for x in (g1, min(g2, g3), max(g2, g3))]
                joint += [effort(a_rc, t-shift)]
                wait = min(30, (starts[j]-t)/1000) if j<len(starts) else 30
                out.append(Issue(g, a, b, t, b_rc[k][0], own+joint, g3<g2, g2<g1, wait))
                count["scored"] += 1
        if verbose:
            print(group, dict(count))
    return sorted(out, key=lambda q: (q.group, q.b, q.time))


def score(rows, verbose=False):
    g = np.array([r.group for r in rows])
    if len(set(g))<3:
        print("Too few groups")
        return
    x = np.array([r.x for r in rows])
    y = np.array([r.wait for r in rows])
    c = np.array([[r.compression, r.older] for r in rows], int)
    losses = []
    if verbose:
        print("group n compressed distinctRC starts mean wait if compressed/other",
              "MSE own joint ordered mirror older")
    for key in sorted(set(g)):
        train = np.flatnonzero(g!=key)
        test = np.flatnonzero(g==key)
        if len(train)<25:
            print("Too little training", key)
            continue
        preds = []
        for i in test:
            own, joint = [train[np.argsort(np.abs(x[train, :k]-x[i, :k]).sum(1),
                                            kind="stable")[:25]] for k in (6, 10)]
            m = y[joint].mean()
            new, old = 2*(c[i]-c[joint].mean(0))
            preds.append((y[own].mean(), m, m-new, m+new, m-old))
        forecast = np.clip(preds, 0, 30)
        errors = (forecast - y[test, None])**2
        loss = errors.mean(axis=0)
        losses.append(loss)
        if verbose:
            status = c[test, 0].astype(bool)
            target = y[test]
            print(GROUPS[key][:3], len(test), status.sum(),
                  len({(rows[i].b, rows[i].rc) for i in test}), sum(target<30),
                  *[round(target[m].mean(), 3) if m.any() else "-" for m in (status, ~status)],
                  *[f"{v:.6f}" for v in loss])
            print(" Dates", *sorted({datetime.fromtimestamp(rows[i].time/1000, timezone.utc).date()
                                     for i in test}))
            j = np.argmax(errors[:, 2]-errors[:, 1])
            print(" Largest cost", rows[test[j]].stamp(), "joint and ordered", forecast[j, 1:3])
    m = np.mean(losses, axis=0)
    print("cases groups wins", len(g), len(losses), sum(int(row[2]<row[1]) for row in losses),
          "MSE", *[f"{v:.6f}" for v in m], "gain %", round(100*(1-m[2]/m[1]), 4))


def main():
    tracks = read()
    original = opportunities(tracks, verbose=True)
    print("Decision digest", sha256("\n".join(sorted(r.stamp() for r in original)).encode()).hexdigest())
    score(original, True)
    for i, group in enumerate(GROUPS):
        print("Omit", group[:3], end=" ")
        score([r for r in original if r.group!=i])
    for shift in [-15, -5, 5, 15]:
        print("A seconds", shift, end=" ")
        score(opportunities(tracks, shift*1000))
    print("First per B search", end=" ")
    score(opportunities(tracks, first=True))


if __name__ == "__main__":
    main()
