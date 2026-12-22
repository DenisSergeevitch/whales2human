"""T-190. Cross-date forecast of a return to fast clicks within a buzz."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import NamedTuple


# UTC seconds, attachment times adjusted by #148, later attachment, first release.
CLOCK = {"182": (61235-282, 62236, 62236, 108052),
         "186": (61431, 83333+5, 83333, 128792)}


class Mark(NamedTuple):
    id: str
    start: int
    end: int
    depth: float
    speed: float
    flag: int | None

    @property
    def duration(self):
        return (self.end-self.start)/1000


def renewal(rows, start, end):
    tail = None
    run = []
    result = None
    for x, y, hz in rows:
        if not start <= x < min(start+10000, end):
            continue
        if tail is None or abs(x-tail) > 1:
            run = []
        tail = y
        if y > min(start+10000, end) or not 0 < y-x <= 510 or not math.isfinite(hz):
            run = []
            continue
        run.append(hz > 5)
        if len(run) >= 6:
            result = 0
            if run[-4:] == [False, False, True, True] and any(
                    a and b for a, b in zip(run[:-5], run[1:-4])):
                return 1
    return result


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Expected S101B Data Sheet 1 ZIP")
    bins, marks = defaultdict(list), defaultdict(list)
    with zipfile.ZipFile(path) as archive:
        for table in ("ltab", "btab"):
            with archive.open("IsojunnoMiller_2018_"+table+".csv") as raw:
                for r in csv.DictReader(io.TextIOWrapper(raw)):
                    k = r["ind"].removeprefix("sw17_")
                    if k not in [d+s for d in CLOCK for s in "ab"]:
                        continue
                    x = round(float(r["sfromtot"])*1000)
                    y = x+round(float(r["duration"])*1000)
                    if table == "ltab":
                        rate = r["clickrate"]
                        bins[k].append((x, y, math.nan if rate == "NA" else float(rate)))
                    else:
                        off = CLOCK[k[:3]][int(k.endswith("b"))]*1000
                        marks[k].append(Mark(r[""], x+off, y+off, float(r["depth_mean"]),
                                             float(r["vspeed_mean"]), renewal(bins[k], x, y)))
    for k in marks:
        assert bins[k] == sorted(bins[k])
        marks[k].sort(key=lambda m: m.start)
    return marks


def trials(marks, k, shift, unique):
    a = marks[k[:3]+("a" if k.endswith("b") else "b")]
    b = marks[k]
    left, right = (s*1000 for s in CLOCK[k[:3]][2:])
    counts, seen, positive = Counter(), set(), Counter()

    def record(reason):
        counts[reason] += 1
        if target.flag:
            positive[reason] += 1

    for i, target in enumerate(b):
        t = target.start
        if t < left or target.end > right:
            record("outside")
            continue
        p = b[i-1]
        if not i or p.start < left or not 0 < t-p.end <= 600000:
            record("prior")
            continue
        q = max((m for m in a if m.end+shift <= t), key=lambda m: m.end, default=None)
        if not q or q.start+shift < left or not p.end < q.end+shift <= t-30000:
            record("donor")
            continue
        if None in (p.flag, q.flag, target.flag) or not all(map(
                math.isfinite, (p.depth, q.depth, p.speed))):
            record("missing")
            continue
        if unique and q.id in seen:
            continue
        seen.add(q.id)
        features = (2*p.flag, p.duration/10, q.duration/10, p.depth/100,
                    q.depth/100, p.speed, (t-p.end)/300000, (t-q.end-shift)/300000)
        record("used")
        yield target, p, q, features
    if not shift and not unique:
        print(k, len(b), counts, "positive", positive, "all labels", Counter(m.flag for m in b))


def score(marks, shift=0, unique=False):
    rows = {k: list(trials(marks, k, shift*1000, unique)) for k in sorted(marks)}
    for d in CLOCK:
        train = sum((v for k, v in rows.items() if not k.startswith(d)), [])
        totals = []
        for k in (d+"a", d+"b"):
            test = rows[k]
            if not train or not test:
                print(k, "insufficient")
                continue
            flags = [q.flag for _, _, q, _ in test]
            losses = []
            for i, (t, p, q, x) in enumerate(test):
                def distance(row):
                    return sum(abs(u-v) for u, v in zip(x, row[-1])), row[0].id
                near = sorted(train, key=distance)[:25]
                base = mean(r[0].flag for r in near)
                freq = mean(r[2].flag for r in near)
                probs = [min(1, max(0, base+.1*(flags[i-j]-freq))) for j in range(len(test))]
                error = (base-t.flag)**2
                gains = [error-(v-t.flag)**2 for v in probs]
                losses.append((error, gains[0], mean(gains[1:]) if len(test)>1 else math.nan))
                if not shift and not unique and "--rows" in sys.argv:
                    print(k, t.id, p.id, q.id, t.flag, p.flag, q.flag, base, probs[0], gains[0])
            totals.extend(losses)
            print(k, Counter((q.flag, t.flag) for t, _, q, _ in test),
                  *(round(mean(col), 7) for col in zip(*losses)))
        print(d, shift, unique, len(totals), *(round(mean(col), 7) for col in zip(*totals)))


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    score(data)
    score(data, unique=True)
    for offset in (-60, 60):
        score(data, offset)
