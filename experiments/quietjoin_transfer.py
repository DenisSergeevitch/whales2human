"""T-789. Conditional pooled click gaps in S19A. Standard library only."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
from itertools import accumulate, pairwise, product
from pathlib import Path
from random import Random
from statistics import fmean, median, quantiles

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEC = 10_000_000  # integer units of 0.1 microsecond
MS = SEC // 1000
WIDTH = 2 * SEC


@dataclass
class Call:
    row: int
    day: str
    tag: str
    rec: str
    start: int
    end: int
    steps: tuple
    role: int
    identity: int
    pulse: float | None


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S19A checksum")
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag, rec = r["Tag"], r["REC"]
            dd, mm, yyyy = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            day = date(int(yyyy), int(mm), int(dd))
            assert day == date(day.year, 1, 1) + timedelta(days=int(tag[2:5])-1)
            start = round(float(r["TsTo"]) * SEC)
            end = start + round(float(r["Duration"]) * SEC)
            n = int(r["nClicks"])
            steps = tuple(round(float(r[f"ICI{k}"] or 0)*SEC) for k in range(1, min(n, 41)))
            if not (3 <= n <= 41 and min(steps) > 0):
                steps = ()
            else:
                assert abs(start + sum(steps) - end) <= 10
                end = start + sum(steps)
            pulse = [float(r[f"IPI{k}"] or 0) for k in range(1, min(n, 40) + 1)]
            good = [x for x in pulse if 1 <= x <= 10]
            idn = int(r["IDN"])
            role = 0
            if r["Whale"] == "1" and r["Focal"] == "1.0" and idn > 0:
                role = 1
            if r["Whale"] == "2" and r["Focal"] == "0.0" and idn == 0:
                role = 2
            tags[tag].append(Call(i, day.isoformat(), tag, rec, start, end, steps, role,
                                  idn, median(good) if len(good) >= 3 else None))
    print("rows, tags, dates", sum(map(len, tags.values())), len(tags),
          len(set(v[0].day for v in tags.values())))
    return tags


def links(primary, other):
    """Compare onset clocks only to screen the two-tag subset. Never pool clocks."""
    near, conflict = [], set()
    for a, b in product(primary, other):
        if not a.steps or len(a.steps) != len(b.steps):
            continue
        distance = max(abs(s-t) for s, t in zip(a.steps, b.steps))
        if distance < 2*MS and a.role == b.role == 1:
            conflict.add(a.row)
        if distance < MS and len(a.steps) >= 3:
            near.append((a, b, b.start - a.start))
    bins = Counter(round(d/SEC) for a, b, d in near)
    if not bins or max(bins.values()) < 5:
        return conflict, {}
    offset = bins.most_common(1)[0][0] * SEC
    hits = [(a, b) for a, b, d in near if abs(d - offset) <= SEC*1.5]
    counts = Counter(c.row for hit in hits for c in hit)
    opposite = {a.row: b for a, b in hits
                if counts[a.row] == counts[b.row] == 1 and {a.role, b.role} == {1, 2}}
    return conflict, opposite


def options(values):
    gaps = tuple(b-a for a, b in pairwise(values))
    return [tuple(accumulate(gaps[k:] + gaps[:k], initial=values[0])) for k in range(len(gaps))]


def longest(a, b):
    return max(y-x for x, y in pairwise(sorted(a + b)))


def reverse(a):
    return [a, tuple(a[0] + a[-1] - v for v in reversed(a))]


def prepare(tags):
    bad, copies = set(), []
    recordings = defaultdict(list)
    counts = Counter()
    for day in sorted({v[0].day for v in tags.values()}):
        names = sorted(tag for tag, v in tags.items() if v[0].day == day)

        def valid(tag):
            return sum(bool(c.steps) and c.role == 1 and "_" in c.rec for c in tags[tag])

        name = max(names, key=valid)
        print("chosen", day, name, valid(name), "of", len(tags[name]))
        for other in names:
            if other == name:
                continue
            conflicts, hits = links(tags[name], tags[other])
            bad.update(conflicts)
            copies.append(hits)
        starts = Counter((c.rec, c.start) for c in tags[name])
        for c in tags[name]:
            if "_" not in c.rec:
                counts["short_REC"] += 1
                continue
            if starts[c.rec, c.start] > 1:
                counts["duplicate_start"] += 1
                bad.add(c.row)
            if not c.steps:
                counts["invalid_steps"] += 1
            recordings[c.rec].append(c)
    print("recordings", len(recordings), "rows", sum(map(len, recordings.values())),
          "flags", dict(counts), "duplicate/conflict union", len(bad))
    return recordings, bad, copies


@dataclass
class Window:
    day: str
    rec: str
    left: int
    rows: tuple
    sizes: tuple
    overlap: bool
    ipi: bool
    twin: str
    null: list
    rev: float


def grid(recordings, bad, copies, phase=0, jitter=None):
    windows = []
    counts = Counter()
    for rec, calls in recordings.items():
        bins, veto, ends = defaultdict(lambda: defaultdict(list)), set(), []
        for c in calls:
            start = c.start + (jitter.randint(-500, 500) if jitter else 0)
            if not c.steps or c.row in bad:
                # No candidate if an invalid or disputed entry can touch the window.
                veto.update(range((start-phase)//WIDTH, (start+c.end-c.start-phase)//WIDTH+1))
            if c.steps:
                ends.extend([start, start+c.end-c.start])
                for t in accumulate(c.steps, initial=start):
                    bins[(t-phase)//WIDTH][c.row].append(t)
        if not ends:
            continue
        lookup = {c.row: c for c in calls}
        for k in range((min(ends)-phase+WIDTH-1)//WIDTH, (max(ends)-phase)//WIDTH):
            counts["total"] += 1
            if k in veto:
                counts["veto"] += 1
                continue
            marks = bins.get(k, {})
            if len(marks) != 2:
                counts["other_count"] += 1
                continue
            a, b = sorted((lookup[i] for i in marks), key=lambda c: c.role)
            if (a.role, b.role) != (1, 2):
                counts["other_roles"] += 1
                continue
            x, y = (tuple(marks[c.row]) for c in (a, b))
            if min(len(x), len(y)) < 3:
                counts["too_few"] += 1
                continue
            paired = []
            for view in copies:
                if a.row in view and b.row in view:
                    p, q = view[a.row], view[b.row]
                    if q.identity != a.identity and p.rec == q.rec:
                        paired.append(f"{p.row}/{q.row}")
            pool = [longest(u, v) for u, v in product(options(x), options(y))]
            rev = fmean(longest(u, v) for u, v in product(reverse(x), reverse(y)))
            overlap = max(x[0], y[0]) < min(x[-1], y[-1])
            ipi = None not in (a.pulse, b.pulse) and abs(a.pulse - b.pulse) >= .1-1e-12
            windows.append(Window(a.day, rec, k*WIDTH + phase, (a.row, b.row), (len(x), len(y)),
                                  overlap, ipi, ",".join(paired), pool, rev))
    return windows, counts


def by_date(windows):
    group = defaultdict(list)
    for w in windows:
        group[w.day].append(w)
    return group


def averages(group):
    return [fmean(fmean(get(w) for w in seq) for seq in group.values())/MS
            for get in (lambda w: w.null[0], lambda w: fmean(w.null), lambda w: w.rev)]


def report(label, windows):
    group = by_date(windows)
    if not group:
        print(label, 0)
        return
    obs, exp, rev = averages(group)
    print(label, len(windows), "windows", len(group), "dates, observed expected reversed ms",
          *[round(v, 6) for v in (obs, exp, rev)], "reduction %", round(100*(1-obs/exp), 6))


def interval(seq):
    q = quantiles(seq, n=40, method="inclusive")
    return round(q[0], 6), round(q[-1], 6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    args = parser.parse_args()
    inputs = prepare(read(args.csv))
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("phase date rec left focal other n m overlap ipi paired rotations obs_ms exp_ms rev_ms".split())
        for i in range(8):
            windows, counts = grid(*inputs, phase=i*SEC//4)
            report(f"origin {i/4}", windows)
            for w in windows:
                out.writerow([i/4, w.day, w.rec, w.left/SEC, *w.rows, *w.sizes,
                              int(w.overlap), int(w.ipi), w.twin, len(w.null),
                              w.null[0]/MS, fmean(w.null)/MS, w.rev/MS])
            if i == 0:
                primary = windows
                print(dict(counts))
    print("wins ties losses", Counter((w.null[0] < fmean(w.null)) - (w.null[0] > fmean(w.null))
                                     for w in primary))
    print("marks", sum(sum(w.sizes) for w in primary), "codas", len({i for w in primary for i in w.rows}),
          "records", len({w.rec for w in primary}), "rotations", sum(len(w.null) for w in primary))
    group = by_date(primary)
    for day, seq in group.items():
        report(day, seq)
        report("omit "+day, [w for w in primary if w.day != day])
    for attr in ("overlap", "ipi", "twin"):
        report(attr, [w for w in primary if getattr(w, attr)])
    rng = Random(36789)
    obs, exp, rev = averages(group)
    draws = [fmean(fmean(rng.choice(w.null) for w in seq) for seq in group.values())/MS
             for _ in range(9999)]
    print("joint draws <= observed of 9999", sum(v <= obs + 1e-10 for v in draws))
    deltas = [averages({d: seq}) for d, seq in group.items()]
    boot = [fmean(b-a for a, b, _ in rng.choices(deltas, k=len(deltas))) for _ in range(9999)]
    print("date bootstrap gain ms 95%", interval(boot))
    gains, sizes = [], []
    for _ in range(199):
        win, _ = grid(*inputs, jitter=rng)
        a, b, _ = averages(by_date(win))
        gains.append(b-a)
        sizes.append(len(win))
    print("jitter gain ms 95%", interval(gains), "windows", min(sizes), max(sizes))


if __name__ == "__main__":
    main()
