"""T-534. Frozen cutoffs on May sheet views, waveform lags and a solo tag."""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction
from itertools import accumulate, pairwise
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_range as old
import sensor_shape as may

C = D(".05")
RATE = 60000


def valid(x):
    return x.is_finite() and x > 0 and x != 65535


@dataclass
class Call:
    file: str
    row: int
    role: int | None
    marks: np.ndarray
    ipi: D | None

    @property
    def key(self):
        return self.file, self.row


def sheets(root):
    pins = {Path(f).name: h for f, h in may.manifest("inputs.sha256").items()
            if f.startswith("S04/")}
    subset = may.manifest("sensor-shape.sha256")
    pins.update(subset)
    calls, audio = {}, {}
    for f, h in sorted(pins.items()):
        p = root / "S04" / f
        if sha256(p.read_bytes()).hexdigest() != h:
            raise ValueError(f)
        if p.suffix == ".flac":
            x, rate = sf.read(p)
            if rate != RATE or x.ndim != 1:
                raise ValueError(f)
            audio[p.stem] = x
            continue
        sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
        group = calls[p.stem] = []
        for i in range(1, sheet.nrows):
            n, role, _, pulse, *times = sheet.row_values(i)
            t = np.array([round(v*RATE) for v in times if v != ""])
            if n != len(t) or not np.all(np.diff(t) > 0):
                raise ValueError((f, i + 1))
            ipi = D(str(pulse or 0))
            group.append(Call(p.stem, i+1, int(role) if role in (0, 1) else None,
                              t, ipi if valid(ipi) else None))
    return calls, audio


def april(root):
    path = old.checked(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] != "sw103a":
                continue
            gaps = (D(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            ticks = np.array([v*RATE for v in accumulate(gaps, initial=D(r["TsTo"]))])
            ipis = [D(r[f"IPI{k}"] or "0") for k in range(1, 41)]
            v = list(filter(valid, ipis))
            role = D(r["Focal"] or "-1")
            yield Call(r["REC"], i, int(role) if role in (0, 1) else None,
                       ticks, median(v) if len(v) >= 3 else None)


def neighbors(seq):
    starts = Counter(c.marks[0] for c in seq)
    for a, b in pairwise(sorted(seq, key=lambda c: c.marks[0])):
        if (a.file == b.file and starts[a.marks[0]] == starts[b.marks[0]] == 1):
            yield a, b


def clean(c, seq):
    return all(np.min(abs(c.marks[:, None] - b.marks)) > 120 for b in seq if b.key != c.key)


def timed(pair):
    return all(b.marks[0] - a.marks[0] <= 8*RATE for a, b in pair)


def links(calls):
    next_call = {a.key: b for seq in calls.values() for a, b in neighbors(seq)}
    for _, kept in may.links(calls, True):
        keys = {(a.key, b.key) for a, b, _ in kept}
        for a, b, _ in kept:
            x, y = next_call.get(a.key), next_call.get(b.key)
            if x and y and (x.key, y.key) in keys:
                yield ((a, x), (b, y))


def decisions(delta, count):
    x = delta[0]
    if len(delta) == 1:
        return abs(x) > C, abs(x) > 2*C, count, False
    y = delta[1]
    def joint(cut):
        return min(x, y) > cut or max(x, y) < -cut
    return joint(C), abs(x) > C, abs(y) > C, joint(2*C), count, False


def summary(name, rows):
    totals = []
    for label in ("S", "R"):
        subset = [flags for s, flags in rows if s == label]
        totals.append([len(subset), *map(sum, zip(*subset))])
    (s, *hits), (r, *false) = totals
    j = [Fraction(a, s)-Fraction(b, r) for a, b in zip(hits, false)] if s and r else []
    print(name, "S/R", *totals, "J", *[round(float(x), 6) for x in j] or ["NA"])
    return j


def score(name, pairs, lag=None, unit=1):
    rows, used, groups = [], {}, []
    for pair in pairs:
        views = [c for ab in pair for c in ab]
        labels = "".join("?" if None in (a.role, b.role) else "RS"[a.role != b.role]
                         for a, b in pair)
        where = " ".join(f"{c.file}:{c.row}" for c in views)
        stamps = [round(float(b.marks[0]-a.marks[0])/RATE, 6) for a, b in pair]
        if any(a.marks[-1] >= b.marks[0] for a, b in pair):
            print(name, where, stamps, "overlap")
            continue
        if "?" in labels or len(set(labels)) != 1:
            print(name, where, stamps, labels, "unresolved")
            continue
        vals = {c.key: lag.get(c.key) if lag is not None else c.ipi for c in views}
        if None in vals.values():
            print(name, where, stamps, "missing")
            continue
        # Keep integer or half-integer sample lags exact through subtraction.
        d = [(vals[b.key]-vals[a.key])/unit for a, b in pair]
        f = decisions(d, len(pair[0][0].marks) != len(pair[0][1].marks))
        print(name, where, stamps, labels, *d, "".join(str(int(x)) for x in f),
              "error" if f[0] != (labels[0] == "S") else "ok")
        rows.append((labels[0], f))
        groups.append(pair[0][0].file)
        used.update((c.key, c) for c in views)
    print(name, "distinct views, clicks", len(used), sum(len(c.marks) for c in used.values()))
    summary(name, rows)
    if name in ("May20", "May23", "Apr12"):
        for g in sorted(set(groups)):
            summary(name+" omit "+g, [x for x, k in zip(rows, groups) if k != g])


def moment(x, t, counts):
    if t < 720 or t+720 > len(x):
        counts["incomplete"] += 1
        return None, False
    w = x[t-240:t+720]
    clip = max(abs(w)) >= .999
    counts["clipped"] += int(clip)
    if max(abs(x[t-120:t+121])) < 3*np.sqrt(np.mean(x[t-720:t-240]**2)):
        counts["weak"] += 1
        return None, clip
    y = w-w.mean()
    ac = abs(np.correlate(y, y, "full")[len(y)-1:])
    v = ac[120:361]
    top = int(np.argmax(v))
    if top in (0, 240) or np.sum(v == v[top]) != 1:
        counts["edge/tie"] += 1
    elif v[top] < .15*ac[0]:
        counts["low"] += 1
    else:
        counts["accepted"] += 1
        return D(120 + top), clip
    return None, clip


def waveform(calls, audio, paired):
    counts, lags, clips = Counter(), {}, set()
    for file, x in audio.items():
        for c in calls[file]:
            m = [moment(x, t, counts) for t in c.marks]
            usable = [v for v, _ in m if v is not None]
            if any(clip for _, clip in m):
                clips.add(c.key)
            if len(usable) >= 3:
                lags[c.key] = median(usable)
    print("audio", counts, "usable views", len(lags), "clipped views", len(clips))
    score("wave", paired, lags, 60)
    score("no-clip", [p for p in paired if not any(c.key in clips for ab in p for c in ab)], lags, 60)
    return lags, clips


def replay(root, path):
    """Context only. Parse the pinned --details output from #497, without executing it."""
    by_day = {}
    raw = {r["row"]: r["n"] for r in old.read(root)}
    pairs = [line.split() for line in path.read_text().splitlines() if line.startswith("pair ")]
    if len(pairs) != 179:
        raise ValueError("Expected all 179 pair lines from #497")
    for fields in pairs:
        _, day, a, b, c, d, _, _, label, x, y = fields[:11]
        if day == "2015-03-31" or label not in ("SS", "RR") or x == "NA":
            continue
        flags = decisions([D(x), D(y)], raw[int(a)] != raw[int(c)])
        print("replay", day, a, b, c, d, label, *map(int, flags))
        by_day.setdefault(day, []).append((label[0], flags))
    scores = [summary(day, rows) for day, rows in sorted(by_day.items())]
    summary("pooled", [row for rows in by_day.values() for row in rows])
    print("equal J", *[round(float(mean(v)), 6) for v in zip(*filter(bool, scores))])


def run(root):
    calls, audio = sheets(root)
    for tag in ("sw140a", "sw140b", "sw143a"):
        seq = [c for f in calls if f.startswith(tag) for c in calls[f]]
        print(tag, "views, clicks, labeled", len(seq), sum(len(c.marks) for c in seq),
              sum(c.role is not None for c in seq))
    edges = list(links(calls))
    paired = [p for p in edges if timed(p)]
    print("adjacent and within 8s", len(edges), len(paired))
    print("order joint05 A05 B05 joint10 count repeat")
    score("May20", paired)
    score("single-credit", [p for p in paired if all(a.role != b.role for a, b in zip(*p))])
    score("clean", [p for p in paired if all(clean(c, calls[c.file]) for ab in p for c in ab)])
    score("floor", [p for p in paired if all(c.ipi and c.ipi >= 2 for ab in p for c in ab)])
    lags, clips = waveform(calls, audio, paired)
    print("exploratory coverage checks")
    longer = [p for p in edges if not timed(p)]
    seven = [p for p in links({k: calls[k] for k in audio}) if timed(p)]
    for name, sample in (("long", longer), ("seven", seven)):
        score(name, sample)
        score(name+"-wave", sample, lags, 60)
        clear = [p for p in sample if not any(c.key in clips for ab in p for c in ab)]
        score(name+"-wave-clean", clear, lags, 60)
    print("order single05 single10 count repeat")
    late = [v for k, v in calls.items() if k.startswith("sw143a")]
    for name, seqs in (("May23", late), ("Apr12", [list(april(root))])):
        all_rows = [c for seq in seqs for c in seq]
        pairs = [(p,) for seq in seqs for p in neighbors(seq)]
        short = [p for p in pairs if timed(p)]
        print(name, "rows, clicks, adjacent, within 8s", len(all_rows),
              sum(len(c.marks) for c in all_rows), len(pairs), len(short))
        score(name, short)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--old", type=Path, help="optional #497 --details log")
    args = parser.parse_args()
    run(args.root)
    if args.old:
        replay(args.root, args.old)
