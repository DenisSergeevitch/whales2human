"""Independent reconstruction of #231. Write decisions to stdout and checks to stderr."""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean

import xlrd

MS = 1_000_000
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
DATE = {**DEV, "sw103a": "2016-04-12", "sw140": "2018-05-20", "sw143": "2018-05-23"}


def log(*args):
    print(*args, file=sys.stderr)


def ns(x):
    return round(Decimal(str(x)) * 10**9)


def inputs(folder):
    manifest = Path(__file__).with_name("inputs.sha256")
    retag = "S19A/retag.csv"
    dialogues = "S01/sperm-whale-dialogues.csv"
    sums = {retag: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"}
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if name == dialogues or name.startswith("S04/"):
            sums[name] = digest
    if len(sums) != 29 or dialogues not in sums:
        raise ValueError("Incomplete manifest")
    for name, digest in sums.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Bad hash: " + name)

    # Outer key is the search area for conflicting marks. Inner key is the exact excerpt.
    streams = defaultdict(lambda: defaultdict(dict))
    for name, tags in [(dialogues, DEV), (retag, {"sw103a"})]:
        with (folder / name).open(newline="", encoding="utf-8-sig") as f:
            for n, row in enumerate(csv.DictReader(f), 2):
                rec = row["REC"]
                if rec[:6] in tags:
                    gaps = (ns(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
                    clicks = list(accumulate(gaps, initial=ns(row["TsTo"])))
                    streams[rec[:6]][rec][n] = int(row["Whale"]), clicks
    for name in sorted(s for s in sums if s.startswith("S04/")):
        rec = Path(name).stem
        sheet = xlrd.open_workbook(str(folder / name)).sheet_by_index(0)
        if rec in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            log("disputed", rec, sheet.nrows - 1)
        elif any(r not in (0, 1) for r in sheet.col_values(1, 1)):
            log("unlabelled", rec, sheet.nrows - 1)
        else:
            for n in range(1, sheet.nrows):
                row = sheet.row_values(n)
                times = [ns(v) for v in row[4:] if v != ""]
                if len(times) != row[0]:
                    raise ValueError((rec, n + 1))
                streams[rec][rec][n + 1] = int(row[1]), times
    return streams


def sign(x):
    return (x > 0) - (x < 0)


@dataclass
class Decision:
    rec: str
    b: int
    k: int
    a: int
    j: int
    p: int
    g: int
    offset: int
    y: int | None
    cue: int
    fake: int
    alt: int
    clean: int | None = None
    rotated: int | None = None
    first: int | None = None


def check(rows, b, k):
    role, times = rows[b]
    u, left, right = times[k-3:k]
    p, g = left - u, right - left
    small, big = sorted((p, g))
    if small < 30*MS or big > 300*MS:
        return "B-range"
    if 5*big > 6*small:
        return "B-ratio"
    hits = [(a, j, t) for a, (_, clicks) in rows.items() if a != b
            for j, t in enumerate(clicks, 1) if left <= t <= right]
    if len(hits) != 1:
        return "multiple" if hits else "empty"
    a, j, t = hits[0]
    if min(t - left, right - t) <= 2*MS:
        return "edge"
    if rows[a][0] == role:
        return "same-role"
    if j == 1 or rows[a][1][j-2] >= left:
        return "no-prior"
    if not 30*MS <= t - rows[a][1][j-2] <= 300*MS:
        return "A-range"
    x = t - left
    y = times[k] - right if k < len(times) else None
    return Decision(rec="", b=b, k=k, a=a, j=j, p=p, g=g, offset=x, y=y,
                    cue=sign(2*x-g), fake=sign(p-g), alt=sign(2*x-p))


def examine(stream, clips, counts):
    marks = sorted((t, n) for rows in clips.values() for n, (_, clicks) in rows.items()
                   for t in clicks)
    clock = [t for t, _ in marks]

    def clear(n, times):
        for t in times:
            start, end = bisect_left(clock, t-2*MS), bisect_right(clock, t+2*MS)
            if any(other != n for _, other in marks[start:end]):
                return False
        return True

    for rec, rows in clips.items():
        cases = []
        for b, (role, times) in rows.items():
            counts["series"] += 1
            counts["clicks"] += len(times)
            for k in range(3, len(times)+1):
                counts["positions"] += 1
                d = check(rows, b, k)
                if isinstance(d, str):
                    counts[d] += 1
                    continue
                d.rec = rec
                if d.y is None:
                    counts["missing"] += 1
                    yield d, role
                else:
                    counts["scored"] += 1
                    flagged = stream in DEV and {b, d.a}.intersection({2100, 2152})
                    d.clean = int(not flagged and clear(b, times[k-3:k+1])
                                  and clear(d.a, rows[d.a][1][d.j-2:d.j]))
                    cases.append(d)
                break
            else:
                counts["abstain"] += 1
        seen = set()
        cases.sort(key=lambda d: (rows[d.b][1][d.k-1], d.b))
        for i, d in enumerate(cases):
            if len(cases) > 1:
                d.rotated = cases[i-1].cue
            d.first = int(d.a not in seen)
            seen.add(d.a)
            yield d, rows[d.b][0]


def score(cases, shift=0):
    # Doubled absolute errors keep half-nanosecond means exact.
    errors = defaultdict(list)
    wins = Counter()
    for d in cases:
        g, y = d.g + shift, d.y - shift
        cue = sign(2*d.offset-g)
        base = d.p + g
        pred = dict(history=base, update=base+10*MS*cue, repeat=2*g,
                    reverse=base-10*MS*cue, fake=base+10*MS*sign(d.p-g),
                    alt=base+10*MS*d.alt)
        if d.rotated is not None and not shift:
            pred["rotation"] = base + 10*MS*d.rotated
        for key, value in pred.items():
            errors[key].append(abs(value-2*y))
        gain = errors["history"][-1] - errors["update"][-1]
        errors["gain"].append(gain)
        wins[sign(gain)] += 1
        wins["updates"] += cue != 0
        wins["flips"] += cue != d.cue
    result = {k: mean(v)/(2*MS) for k, v in errors.items() if len(v) == len(cases)}
    return result, [len(cases), wins["updates"], wins["flips"], wins[1], wins[0], wins[-1]]


def report(name, groups, shift=0):
    scores, totals = [], []
    for date, cases in sorted(groups.items()):
        e, counts = score(cases, shift)
        log(name, date, counts, e)
        if cases and date in DEV.values():
            scores.append(e)
            totals.append(counts)
    if scores:
        avg = {k: mean(row[k] for row in scores) for k in set.intersection(*map(set, scores))}
        log(name, "development", list(map(sum, zip(*totals))), dict(sorted(avg.items())))
        if len(scores) > 1:
            leave = [mean(v["gain"] for v in scores if v is not row) for row in scores]
            log(name, "delete-one", min(leave), max(leave))


def main(folder):
    counts = defaultdict(Counter)
    panels = {key: {day: [] for day in DATE.values()}
              for key in ("all", "wearer", "50ms", "k3", "clean", "first", "rotation")}
    decisions = []
    for stream, clips in inputs(folder).items():
        day = DATE[stream[:5] if "_Coda_" in stream else stream]
        counts[day]["excerpts"] += len(clips)
        for d, role in examine(stream, clips, counts[day]):
            decisions.append(d)
            if d.y is None:
                continue
            for key, keep in dict(all=True, wearer=role == 1, k3=d.k == 3, clean=d.clean,
                                  first=d.first, rotation=d.rotated is not None).items():
                if keep:
                    panels[key][day].append(d)
            if d.g - d.offset >= 50*MS:
                panels["50ms"][day].append(d)
            for limit in (50, 100):
                counts[day][f"next<{limit}ms"] += d.g - d.offset + d.y < limit*MS
    for d in sorted(decisions, key=lambda v: (v.rec, v.b)):
        print(*("NA" if v is None else v for v in vars(d).values()), sep="\t")
    for day, c in sorted(counts.items()):
        freq = Counter((d.rec, d.a) for d in panels["all"][day])
        c["sharing"] = sum(n for n in freq.values() if n > 1)
        log(day, dict(c))
    log("Panel counts [scored, updates, sign changes, wins, holds, losses], errors in ms")
    for key, groups in panels.items():
        report(key, groups)
    for shift in (-2, 2):
        report(f"shift{shift:+d}", panels["all"], shift*MS)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
