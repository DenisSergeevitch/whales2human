"""Ending geometry, conditional timing and cross-role annotation tests. All times in seconds."""

import csv
import datetime as dt
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median

import numpy as np
import openpyxl
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
SEED = "2015-03-02"
YEARS = {
    2014: [106, 114, 119],
    2015: [61, 78, 85, 90, 91, 97, 100],
    2016: [115, 133, 134],
}
DATES = {
    f"sw{d:03}": (dt.date(y, 1, 1) + dt.timedelta(days=d - 1)).isoformat()
    for y, days in YEARS.items()
    for d in days
}


def verify(root):
    files = []
    for line in (HERE / "inputs.tsv").read_text().splitlines():
        sha, name, _ = line.split("\t")
        p = root / name
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(name)
        files.append(p)
    if len(set(files)) != 56:
        raise ValueError("incomplete input list")
    return files


@dataclass(frozen=True)
class Call:
    date: str
    i: int
    g: tuple
    rec: str = ""
    role: str = ""
    start: float = 0

    @property
    def end(self):
        return self.start + sum(self.g)

    @property
    def h(self):
        return sum(self.g[:2]) / 2

    @property
    def r(self):
        return sum(self.g[2:]) / self.h


def slow(g):
    return (
        len(g) >= 2
        and 0.25 <= min(g[:2])
        and max(g[:2]) <= 0.55
        and max(g[:2]) <= 1.2 * min(g[:2]) + 1e-12
    )


def early(g):
    return int(len(g) >= 3 and g[2] < 0.375 * sum(g[:2]) - 1e-12)


def by(items, key):
    out = defaultdict(list)
    for x in items:
        out[key(x)].append(x)
    return out


def pair(rows):
    candidates = []
    for f in rows:
        if len(f.g) != 3 or not slow(f.g):
            continue
        for v in rows:
            if len(v.g) != 4 or not slow(v.g) or f.date != v.date:
                continue
            cost = max(max(a, b) / min(a, b) for a, b in zip(f.g[:2], v.g[:2]))
            if cost <= 1.15 + 1e-12:
                candidates.append((cost, f.i, v.i, f, v))
    used = set()
    out = []
    for _, i, j, f, v in sorted(candidates):
        if i not in used and j not in used:
            out.append((f, v))
            used.update([i, j])
    return out


def turns(rows, log=None):
    if log is None:
        log = Counter()
    out = []
    for calls in by(rows, lambda z: z.rec).values():
        calls = sorted(calls, key=lambda z: z.start)
        counts = Counter(x.start for x in calls)
        for i, (a, b) in enumerate(itertools.pairwise(calls)):
            history = calls[:i]
            lag = b.start - a.end
            if a.role == b.role:
                log["same"] += 1
                continue
            if counts[a.start] > 1 or counts[b.start] > 1:
                log["tie"] += 1
                continue
            if not 0.25 - 1e-10 <= lag <= 10 + 1e-10:
                log["lag"] += 1
                continue
            if any(z.end > a.start + 1e-10 for z in history):
                log["active"] += 1
                continue
            if not (slow(a.g) and len(a.g) >= 3 and slow(b.g)):
                log["prefix"] += 1
                continue
            hist = [z for z in history if a.start - z.start <= 30 + 1e-10]
            own = [z for z in hist if z.role == b.role]
            if not own or len(own[-1].g) < 2 or counts[own[-1].start] != 1:
                log["no_history"] += 1
                continue
            H = early(own[-1].g)
            X = early(a.g)
            Y = early(b.g)
            recent = [early(z.g) for z in hist if len(z.g) >= 2]
            p = (1 + 2 * H) / 4
            q = (p + (1 + sum(recent)) / (2 + len(recent))) / 2
            out.append(
                {
                    "day": a.date,
                    "key": (a.rec, a.role, b.role),
                    "a": a.i,
                    "b": b.i,
                    "prior": own[-1].i,
                    "H": H,
                    "X": X,
                    "Y": Y,
                    "p": p,
                    "q": q,
                    "plus": 0.75 * q + 0.25 * X,
                }
            )
            log["issued"] += 1
    for seq in by(out, lambda t: t["key"]).values():
        for t, u in zip(seq, seq[1:] + seq[:1]):
            t["shift"] = 0.75 * t["q"] + 0.25 * u["X"]
    return out


def scan(power, fs, t0, t1, others):
    left = t0 + 0.35 * (t1 - t0)
    right = t0 + 0.65 * (t1 - t0)
    if (
        t0 < 0.003
        or t1 + 0.003 >= len(power) / fs
        or any(
            left <= t <= right or min(abs(t - t0), abs(t - t1)) <= 0.003 for t in others
        )
    ):
        return None

    def section(a, b):
        return power[math.ceil(a * fs) : math.floor(b * fs) + 1]

    ref = mean(float(section(t - 0.003, t + 0.003).max()) for t in (t0, t1))
    x = section(left, right)
    return bool(x.max() > 0 and x.max() >= 0.06 * ref and x.max() >= 10 * np.median(x))


def thin(rows):
    kept = []
    for c in rows:
        if not any(
            c.date == v.date
            and len(c.g) == len(v.g)
            and all(abs(a - b) < 0.002 - 1e-12 for a, b in zip(c.g, v.g))
            for v in kept
        ):
            kept.append(c)
    return kept


def strict(c):
    return (
        abs(c.r - 1) <= 0.15 + 1e-12
        and 0.4 - 1e-12 <= c.g[2] / sum(c.g[2:]) <= 0.6 + 1e-12
    )


def stats(x):
    if not x:
        return (float("nan"),) * 3
    omit = [(sum(x) - v) / (len(x) - 1) for v in x] if len(x) > 1 else [float("nan")]
    return mean(x), min(omit), max(omit)


def errors(c, fit):
    d0, k, m = fit
    x, d = c.g[2:]
    h = c.h
    return [abs(d - est) for est in (h - x, x, d0, k * h, m * h - x)]


def catalogue(root):
    book = openpyxl.load_workbook(
        root / "acoustic.xlsx", read_only=True, data_only=True
    )
    data = book["FULL"].values
    head = next(data)
    log = Counter()
    pools = defaultdict(list)
    for i, row in enumerate(data, 2):
        d = dict(zip(head, row))
        y = d["Year"]
        if not isinstance(y, (int, float)) or not (
            2005 <= y <= 2012 or 2019 <= y <= 2020
        ):
            log["other_year"] += 1
            continue
        name = "fit" if y <= 2012 else "late"
        if d["NumClicks"] not in (4, 5):
            log[name + " other_length"] += 1
            continue
        try:
            day = dt.date(*[int(d[k]) for k in ("Year", "Month", "Day")]).isoformat()
            g = tuple(float(d[f"ICI{j}"]) for j in range(1, int(d["NumClicks"])))
            if not all(math.isfinite(x) and x > 0 for x in g):
                raise ValueError
        except (TypeError, ValueError):
            log[name + " missing"] += 1
            continue
        pools[name].append(Call(day, i, g))
        log[name + " usable"] += 1
    book.close()
    return pools, log


def dialogues(root):
    with (root / "dialogues.csv").open() as f:
        rows = list(csv.DictReader(f))
    totals = Counter(z["REC"][:6] for z in rows)
    tags = {
        min(tags, key=lambda k: (-totals[k], k))
        for tags in by(totals, lambda k: k[:5]).values()
    }
    keep = []
    for i, d in enumerate(rows, 2):
        if d["REC"][:6] not in tags:
            continue
        g = tuple(float(d[f"ICI{j}"]) for j in range(1, int(d["nClicks"])))
        if not all(x > 0 and math.isfinite(x) for x in g):
            raise ValueError(i)
        keep.append(
            Call(DATES[d["REC"][:5]], i, g, d["REC"], d["Whale"], float(d["TsTo"]))
        )
    return keep, sorted(tags), len(rows)


def select(rows, n):
    return [z for z in rows if len(z.g) == n - 1 and slow(z.g)]


def training(rows):
    short = [z for z in select(rows, 5) if early(z.g)]
    return (
        median(c.g[3] for c in short),
        median(c.g[3] / c.h for c in short),
        median(c.r for c in short),
    )


def fmt(vals):
    return " ".join(f"{x:.4f}" for x in vals)


def report(name, rows, fit, details=True):
    date_rows = by(rows, lambda c: c.date)
    deltas = []
    ratios = []
    ma = []
    ps = []
    total_err = []
    fours = select(rows, 4)
    fives = select(rows, 5)
    print(
        "\n",
        name,
        "retained rows",
        len(rows),
        "dates",
        len(date_rows),
        "slow 4/5",
        len(fours),
        len(fives),
        "4 close",
        sum(abs(c.r - 1) <= 0.15 + 1e-12 for c in fours),
        "5 nearer/central/strict",
        sum(c.r < 1.5 - 1e-12 for c in fives),
        sum(0.4 - 1e-12 <= c.g[2] / sum(c.g[2:]) <= 0.6 + 1e-12 for c in fives),
        sum(map(strict, fives)),
    )
    if details:
        print(
            "day n4 n5 strict pairs close nEarly MAE_ms: beat repeat fixed prop endpoint"
        )
    for day, calls in sorted(date_rows.items()):
        four = select(calls, 4)
        five = select(calls, 5)
        hits = sum(map(strict, five))
        if five:
            ratios.append(hits / len(five))
        matches = pair(four + five)
        ds = [v.r - f.r for f, v in matches]
        deltas.extend(ds)
        close = sum(abs(a) <= 0.15 + 1e-12 for a in ds)
        if ds:
            ps.append(close / len(ds))
        err = [errors(c, fit) for c in five if early(c.g)]
        total_err.extend(err)
        if err:
            ma.append(np.mean(err, axis=0) * 1000)
        if details:
            print(
                day,
                len(four),
                len(five),
                hits,
                len(ds),
                close,
                len(err),
                fmt(ma[-1]) if err else "-",
            )
    print(
        "strict dates",
        len(ratios),
        "mean/LOO",
        fmt(stats(ratios)),
        "pairs",
        len(deltas),
        "close",
        sum(abs(v) <= 0.15 + 1e-12 for v in deltas),
        "dates",
        len(ps),
        "mean/LOO",
        fmt(stats(ps)),
    )
    print(
        "medians r4 r5 r5-r4",
        fmt(
            [
                median(x) if x else float("nan")
                for x in ([c.r for c in fours], [c.r for c in fives], deltas)
            ]
        ),
    )
    if ma:
        print(
            "early",
            len(total_err),
            "dates",
            len(ma),
            "MAE ms equal-date",
            fmt(np.mean(ma, axis=0)),
            "pooled",
            fmt(np.mean(total_err, axis=0) * 1000),
        )
        for j, k in enumerate(["raw", "repeat", "fixed", "prop"]):
            print("gain vs", k, fmt(stats([r[j] - r[4] for r in ma])))


def dialogue_report(rows):
    log = Counter()
    cases = turns(rows, log)
    loss = []
    print(
        "\nrole test:",
        len(rows),
        "rows",
        len({x.rec for x in rows}),
        "excerpts",
        sorted(log.items()),
    )
    print("day n X Y discord follow-A Brier: own shared plus rotate")
    for day, events in sorted(by(cases, lambda t: t["day"]).items()):
        dif = [t for t in events if t["X"] != t["H"]]
        loss.append(
            [
                mean((t[k] - t["Y"]) ** 2 for t in events)
                for k in ("p", "q", "plus", "shift")
            ]
        )
        print(
            day,
            len(events),
            sum(t["X"] for t in events),
            sum(t["Y"] for t in events),
            len(dif),
            sum(t["Y"] == t["X"] for t in dif),
            fmt(loss[-1]),
        )
    print(
        "roles",
        sorted(Counter(t["key"][1:] for t in cases).items()),
        "HXY",
        sorted(Counter((t["H"], t["X"], t["Y"]) for t in cases).items()),
        "rotated changes",
        sum(t["plus"] != t["shift"] for t in cases),
    )
    if loss:
        print(
            "equal-date Brier",
            fmt(np.mean(loss, axis=0)),
            "gain vs shared",
            fmt(stats([v[1] - v[2] for v in loss])),
        )
    return cases


def main(root):
    files = verify(root)
    print("Verified", len(files))
    pools, log = catalogue(root)
    print("FULL", sorted(log.items()))
    rows, tags, n = dialogues(root)
    print("S01", n, "->", len(rows), tags)

    def dedup(calls):
        return [
            c for group in by(calls, lambda z: z.date).values() for c in thin(group)
        ]

    train = dedup(pools["fit"])
    late = dedup(pools["late"])
    fit = training(train)
    print("d0 k m", fit)
    test = [c for c in rows if c.date != SEED]
    seed = [c for c in rows if c.date == SEED]
    for name, panel in [("fit", train), ("late", late), ("S01", test), ("seed", seed)]:
        report(name, panel, fit)
    raw = training(pools["fit"])
    print("raw d0 k m", raw)
    for name, panel in [
        ("raw train", pools["fit"]),
        ("raw late", pools["late"]),
        ("raw fit on S01 test", test),
    ]:
        report(name, panel, raw, False)
    dialogue_report(test)
    dialogue_report(seed)
    audio(files)
    print("\nWithin-date substitution: late then S01")
    for panel in (late, test):
        tempo_report(panel, fit[1])
    for panel in (test, seed):
        print("\nFine sample", len(panel))
        for guard in (0.25, 1):
            fine_report(panel, fit[1], guard)


def sense(power, fs, records, i, j, k):
    others = [t for u, times in enumerate(records) if u != i for t in times]
    return scan(power, fs, records[i][j], records[i][k], others)


def audio(files):
    results = defaultdict(Counter)
    count = Counter()
    for p in sorted(files):
        if p.suffix != ".xls":
            continue
        sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
        records = []
        x, fs = sf.read(p.with_suffix(".flac"))
        if x.ndim != 1 or fs != 60000:
            raise ValueError(p.name)
        for j in range(1, sheet.nrows):
            v = sheet.row_values(j)
            ts = tuple(sorted(float(z) for z in v[4:] if z != ""))
            if len(ts) != v[0] or not 0 <= min(ts) < max(ts) < len(x) / fs:
                raise ValueError((p.name, j))
            records.append(ts)
        filt = butter(4, (3000, 18000), btype="bandpass", fs=fs, output="sos")
        z = sosfiltfilt(filt, x)
        width = round(0.0003 * fs)
        power = np.convolve(z * z, np.ones(width) / width, "same")
        day = "2018-05-20" if p.name.startswith("sw140") else "2018-05-23"
        count[day] += len(records)
        for i, t in enumerate(records):
            if len(t) not in {4, 5}:
                continue
            opening = slow(np.diff(t))
            span = t[-1] - t[2]
            for kind, use in [
                ("slow", opening),
                ("diagnostic", 0.2 - 1e-12 <= span <= 0.6 + 1e-12),
            ]:
                if not use:
                    continue
                for label, j, k in [
                    ("hidden" if len(t) == 5 else "four", 2, -1),
                    ("sham", 1, 2),
                ]:
                    flag = sense(power, fs, records, i, j, k)
                    results[day, kind, label][flag] += 1
    print("\nMay annotations", sorted(count.items()), "scan: hits usable excluded")
    for day in sorted(count):
        for kind in ("slow", "diagnostic"):
            for label in ("hidden", "sham", "four"):
                r = results[day, kind, label]
                print(day, kind, label, r[True], r[True] + r[False], r[None])
    return results


def qualifying(z):
    return len(z.g) == 4 and slow(z.g) and early(z.g)


def fine(rows, k, guard=0.25, log=None):
    if log is None:
        log = Counter()
    index = {z.i: z for z in rows}
    out = []

    def resid(c):
        return c.g[3] - k * c.h

    for t in turns(rows):
        a, b, u = [index[t[key]] for key in ("a", "b", "prior")]
        if b.start - a.end < guard - 1e-10 or not qualifying(a) or not early(b.g):
            log["skip"] += 1
            continue
        z = k * b.h
        c = b.g[2]
        hist = [
            r
            for r in rows
            if r.rec == a.rec
            and a.start - 30 - 1e-10 <= r.start < a.start
            and r.end <= a.start + 1e-10
            and qualifying(r)
        ]
        own = z + mean([0, c - z] + [resid(v) for v in hist if v.role == b.role])
        q = z + mean([0, c - z] + [resid(v) for v in hist])
        offset = 0.75 * q + 0.25 * z
        est = (z, c, own, q, offset + 0.25 * resid(a))
        log["issued"] += 1
        if len(b.g) < 4:
            log["unobserved"] += 1
            continue
        d = b.g[3]
        prior = u.g[3] if qualifying(u) else None
        out.append(
            {
                "day": a.date,
                "key": t["key"],
                "t": a.start,
                "x": resid(a),
                "offset": offset,
                "est": est,
                "d": d,
                "prior": prior,
                "a": a.i,
                "b": b.i,
            }
        )
    return sorted(out, key=lambda v: v["t"])


def rotate(keys, x, offset, y, days):
    # Return one-step row errors and equal-day MAEs for independent group shifts.
    n = Counter(days)
    weights = np.array([1 / (len(n) * n[d]) for d in days])
    rng = np.random.default_rng(20261222)
    x, offset, y = map(np.asarray, (x, offset, y))
    alt = np.empty(len(x))
    moved = 0
    draws = np.zeros(1999)
    for _, idx in sorted(by(range(len(x)), keys.__getitem__).items()):
        v = x[idx]
        freq = len(v)
        nextv = np.roll(v, -1)
        moved += int(np.sum(v != nextv))
        alt[idx] = np.abs(y[idx] - (offset[idx] + nextv))
        table = np.array(
            [
                np.sum(weights[idx] * np.abs(y[idx] - (offset[idx] + np.roll(v, -j))))
                for j in range(freq)
            ]
        )
        draws += table[rng.integers(0, freq, size=1999)]
    return moved, alt, draws


def rotated_report(keys, x, offset, y, days):
    moved, alt, draws = rotate(keys, x, offset, y, days)
    original = np.abs(np.array(y) - (np.array(offset) + np.array(x)))
    day_ma = (
        np.array(
            [
                [np.mean(original[idx]), np.mean(alt[idx])]
                for idx in by(range(len(days)), days.__getitem__).values()
            ]
        )
        * 1000
    )
    gain = day_ma[:, 1] - day_ma[:, 0]
    obs, rot = np.mean(day_ma, axis=0)
    print(
        "changed",
        moved,
        "actual/one-step/draw mean ms",
        fmt([obs, rot, draws.mean() * 1000]),
        "wins losses ties",
        sum(gain > 1e-9),
        sum(gain < -1e-9),
        sum(abs(gain) <= 1e-9),
        "gain/LOO",
        fmt(stats(list(gain))),
        "tail",
        (1 + sum(draws * 1000 <= obs + 1e-9)) / 2000,
    )


def fine_report(rows, k, guard):
    log = Counter()
    r = fine(rows, k, guard, log)
    print(
        "fine",
        guard,
        sorted(log.items()),
        "scored",
        len(r),
        "MAE ms: prop repeat own shared plus; changes and signs right",
    )
    if not r:
        return
    ma = []
    dirs = []
    for day, ev in sorted(by(r, lambda t: t["day"]).items()):
        ma.append(
            np.mean([[abs(p - t["d"]) * 1000 for p in t["est"]] for t in ev], axis=0)
        )
        diff = [t for t in ev if t["prior"] is not None and t["prior"] != t["d"]]
        signs = [
            sum((t["d"] - t["prior"]) * (t["est"][j] - t["prior"]) > 0 for t in diff)
            for j in range(5)
        ]
        dirs.append([len(diff), *signs])
        print(day, len(ev), fmt(ma[-1]), dirs[-1])
    print(
        "equal-date",
        fmt(np.mean(ma, axis=0)),
        "changes and correct",
        np.sum(dirs, axis=0),
        "dates with changes",
        sum(d[0] > 0 for d in dirs),
        "gain shared/LOO",
        fmt(stats([x[3] - x[4] for x in ma])),
    )
    rotated_report(
        [v["key"] for v in r],
        [0.25 * v["x"] for v in r],
        [v["offset"] for v in r],
        [v["d"] for v in r],
        [v["day"] for v in r],
    )


def tempo_report(rows, k):
    r = sorted(filter(qualifying, rows), key=lambda c: c.i)
    days = [c.date for c in r]
    rotated_report(days, [k * c.h for c in r], [0] * len(r), [c.g[3] for c in r], days)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
