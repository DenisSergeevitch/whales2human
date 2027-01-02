"""Two candidate headings at one completed tag minute. Python 3.12."""
import csv
import gzip
import hashlib
import math
from bisect import bisect_left, bisect_right
from collections import Counter, namedtuple
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parents[1]
HEAD = "tagged-course/norway/headings.csv.gz"
MARK = "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
TRIOS = (("sw05_199a", "sw05_199b", "sw05_199c"), ("sw19_255b", "sw19_255c", "sw19_255d"))
MIN = 60000
Record = namedtuple("Record", "rows ends buzz rc")
Choice = namedtuple("Choice", "b t marked side closer p previous sonar rc angles")
Case = namedtuple("Case", "choice target scores")
STAGES = ["minutes", "no_history", "B_buzz", "both", "neither", "copy", "angles",
          "missing_next", "scored"]


def read(name, digest):
    assert hashlib.sha256((BASE / name).read_bytes()).hexdigest() == digest
    with gzip.open(BASE / name, "rt", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load():
    tags = sum(TRIOS, ())
    data = {t: Record({}, [], set(), []) for t in tags}
    for r in read(HEAD, "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"):
        if r["tag"] not in data:
            continue
        v = data[r["tag"]]
        start = datetime.fromisoformat(r["start_utc"]).replace(tzinfo=timezone.utc)
        end = round(start.timestamp()*1000)+MIN
        assert end not in v.ends
        v.ends.append(end)
        heading, pitch = (float(r[k] or "nan") for k in ("heading_deg", "pitch_deg"))
        if r["usable"] in {"yes", "care"} and math.isfinite(heading) and math.isfinite(pitch):
            v.rows[end] = round(10*heading), math.cos(math.radians(pitch)), r["sonar"] == "yes"
    for r in read(MARK, "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"):
        if r["ind"] not in data:
            continue
        tag = data[r["ind"]]
        s, d = (round(float(r[k])*1000) for k in ("GMTtime", "duration"))
        if d > 0:
            if r["label"] == "BUZZ":
                tag.buzz.add(s)
            elif r["label"] == "RC":
                tag.rc.append((s, s+d))
    return {k: Record(r.rows, sorted(r.ends), sorted(r.buzz), sorted(r.rc)) for k, r in data.items()}


def offset(r, shift):
    return Record({k+shift: v for k, v in r.rows.items()}, [k+shift for k in r.ends],
                  [k+shift for k in r.buzz], [(a+shift, b+shift) for a, b in r.rc])


def marks(r, left, right):
    return r.buzz[bisect_left(r.buzz, left):bisect_left(r.buzz, right)]


def regular(r, left, right):
    total = 0
    for a, b in r.rc:
        if a >= right:
            break
        if b > left:
            total += min(b, right)-max(a, left)
            left = min(b, right)
    return total


def angle(a, b):
    return (a[0]-b[0]+1800) % 3600 - 1800


def turn(a, b):
    return math.sin(math.radians(angle(b, a)/10))*a[1]*b[1]


def select(records, b, t):
    left, right = t-135000, t-15000
    other = sorted(set(records) - {b})
    hist = {}
    for k, rec in records.items():
        i = bisect_right(rec.ends, t if k == b else right)
        if not i or rec.ends[i-1] <= t-75000:
            return "no_history"
        end = rec.ends[i-1]
        h = [rec.rows.get(end-j*MIN) for j in range(4, -1, -1)]
        if None in h:
            return "no_history"
        hist[k] = h
    if marks(records[b], left, t):
        return "B_buzz"
    cues = {k: marks(records[k], left, right) for k in other}
    marked = [k for k in other if cues[k]]
    if len(marked) != 1:
        return "both" if marked else "neither"
    a, = marked
    c, = set(other)-{a}
    for start in cues[a]:
        if any(marks(records[k], start-1000, min(t, start+1001)) for k in (c, b)):
            return "copy"
    past = hist[b]
    x, y = (angle(hist[k][-1], past[-1]) for k in (a, c))
    if x*y >= 0 or any(not 150 <= abs(u) <= 1650 for u in (x, y)):
        return "angles"
    side = 1 if x > 0 else -1
    closer = side*((abs(x) < abs(y)) - (abs(x) > abs(y)))
    sonar = any(row[2] for v in hist.values() for row in v)
    rc = all(regular(records[k], left, right) >= 10000 for k in other)
    return Choice(b, t, a, side, closer, turn(*past[-2:])/2, turn(*past[:2]), sonar, rc, (x, y))


def cases(records, full=False):
    counts, rows = Counter(), []
    for b, rec in records.items():
        for t in rec.ends:
            counts["minutes"] += 1
            q = select(records, b, t)
            if isinstance(q, str):
                counts[q] += 1
                continue
            if full:
                # No future movement row or new mark at t may alter a decision.
                prefix = {k: Record({u: r for u, r in z.rows.items() if u <= t},
                                    [u for u in z.ends if u <= t],
                                    [u for u in z.buzz if u < t] + [t],
                                    [(a, min(c, t)) for a, c in z.rc if a < t])
                          for k, z in records.items()}
                assert select(prefix, b, t) == q
            if t+MIN not in rec.rows:
                counts["missing_next"] += 1
                continue
            y = turn(rec.rows[t], rec.rows[t+MIN])
            predictions = q.p, q.p+.15*q.side, q.p-.15*q.side, q.p+.15*q.closer, 0
            scores = [(y-x)**2 for x in predictions]
            assert abs((scores[2]-scores[1]) - .6*q.side*(y-q.p)) < 1e-12
            assert abs((scores[1]-scores[0]) - (.15**2-.3*q.side*(y-q.p))) < 1e-12
            counts["scored"] += 1
            rows.append(Case(q, y, scores))
    assert counts["minutes"] == sum(counts[k] for k in STAGES[1:])
    if full:
        print(" ".join(f"{k}={counts[k]}" for k in STAGES))
    return rows


def show(name, rows):
    if not rows:
        print(name, "empty")
        return
    positive = sum(q.side > 0 for q, _, _ in rows)
    values = [mean(v) for v in zip(*(r.scores for r in rows))]
    values.extend((mean(q.side*q.previous for q, _, _ in rows), mean(q.side*y for q, y, _ in rows)))
    print(name, len(rows), positive, *(f"{v:+.6f}" for v in values))
    return values


def run():
    data = load()
    print("sample N positive / P marked swapped closer straight / previous and next signed by marked side")
    totals = []
    for trio in TRIOS:
        rec = {k: data[k] for k in trio}
        rows = cases(rec, True)
        totals.append(show(trio[0], rows))
        for k in trio:
            show("B="+k, [r for r in rows if r.choice.b == k])
            show("omit="+k, [r for r in rows if r.choice.b != k])
        show("no-sonar", [r for r in rows if not r.choice.sonar])
        show("RC", [r for r in rows if r.choice.rc])
        if rows:
            q, y, scores = min(rows, key=lambda r: (r.scores[0]-r.scores[1], r.choice.b, r.choice.t))
            print("worst", q.b, datetime.fromtimestamp(q.t/1000, timezone.utc).isoformat(),
                  q.marked, q.angles, *[f"{v:+.6f}" for v in (q.p, y, scores[1]-scores[0])])
        for k in trio:
            for s in (-15000, 15000):
                show(f"{k}{s:+d}ms", cases({**rec, k: offset(rec[k], s)}))
    if all(totals):
        print("equal sets", *(f"{mean(v):+.6f}" for v in zip(*totals)))


if __name__ == "__main__":
    run()
