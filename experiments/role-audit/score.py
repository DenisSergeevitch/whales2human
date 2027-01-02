"""Rebuild the two fixed three-second forecasts of T-3814, directly from S19A/S04.

No dependency on a checkout of that PR. All local time units are 10^-18 s.
"""

import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
T = 10**18
B = 10**8
CUT = B * B // 200
DAYS = ("May20", "May23")
TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw115b sw134a".split()
HISTORY = [0, 1, 2, 5, 7, 8, 9, 10]


def pins(folder, name):
    files = []
    for line in (HERE / name).read_text().splitlines():
        digest, rel = line.split()
        path = folder / rel
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("unexpected input " + rel)
        files.append(path)
    return files


@dataclass(frozen=True)
class Call:
    index: int
    wearer: bool
    clicks: tuple
    sheet_row: int | None = None  # Local join to the original May worksheet only.

    @property
    def start(self):
        return self.clicks[0]


def ticks(value):
    v = Decimal(str(value)) * T
    if v != int(v):
        raise ValueError("unsupported time precision")
    return int(v)


def read(data):
    import soundfile as sf
    import xlrd

    paths = pins(data, "inputs.sha256")
    train = defaultdict(list)
    with next(p for p in paths if p.suffix == ".csv").open(encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f)):
            tag = row["Tag"].strip()
            if tag not in TAGS:
                continue
            count = int(Decimal(row["nClicks"]))
            gaps = [ticks(row[f"ICI{j}"]) for j in range(1, min(count, 41))]
            if count < 3 or min(gaps) <= 0:
                continue
            times = tuple(accumulate(gaps, initial=ticks(row["TsTo"])))
            wearer = int(row["Whale"]) == 1
            if Decimal(row["Focal"]) != wearer:
                raise ValueError("unknown training role")
            train[tag, row["REC"].strip()].append(Call(i, wearer, times))
    if set(TAGS) != {tag for tag, rec in train}:
        raise ValueError("training roster")
    clips, ends, idx = {}, {}, 0
    for path in sorted(p for p in paths if p.suffix == ".xls"):
        rec = path.stem
        sound = path.with_suffix(".flac")
        info = sf.info(sound)
        if sound not in paths or (info.samplerate, info.channels) != (60000, 1):
            raise ValueError("check recording")
        ends[rec] = info.frames * T // 60000
        ws = xlrd.open_workbook(path).sheet_by_index(0)
        if ws.cell_value(0, 1) != "Focal" or "sec" not in ws.cell_value(0, 4):
            raise ValueError("sheet header")
        clips[rec] = []
        for i in range(1, ws.nrows):
            row = ws.row_values(i)
            times = tuple(ticks(v) for v in row[4:] if isinstance(v, float))
            if (
                len(times) < 3
                or len(times) != int(row[0])
                or any(b <= a for a, b in zip(times, times[1:]))
            ):
                continue
            if row[1] not in (0, 1) or not 0 <= times[0] < times[-1] < ends[rec]:
                raise ValueError("unsupported May record")
            clips[rec].append(Call(idx, bool(row[1]), times, sheet_row=i + 1))
            idx += 1
    if len(clips) != 17 or idx != 399:
        raise ValueError("May roster")
    return train, clips, ends


def day(rec):
    if rec.startswith("sw140"):
        return DAYS[0]
    if rec.startswith("sw143"):
        return DAYS[1]
    raise ValueError("unknown clip")


def copied(w, c, d):
    a, b = ([t for t in r.clicks if t <= d] for r in (w, c))
    if sum(any(abs(t - u) <= T // 500 for u in b) for t in a) >= 2:
        return True
    return len(a) == len(b) >= 3 and all(
        abs((s - t) - (v - u)) <= T // 500 for t, s, u, v in zip(a, a[1:], b, b[1:])
    )


def features(ws, cs, u):
    def secs(x):
        return math.log1p(x / T)

    def lag(seq):
        if len(seq) == 1:
            return (0.0, 1)
        return (secs(seq[-1].start - seq[-2].start), 0)

    def count(seq):
        return sum(u - r.start <= 15 * T for r in seq)

    z = [t for t in ws[-1].clicks if t <= u]
    contrast = (z[2] - 2 * z[1] + z[0]) / (z[2] - z[0])
    return (
        secs(u - z[0]),
        *lag(ws),
        *lag(cs),
        count(ws),
        count(cs),
        len(z),
        secs(u - z[-1]),
        secs(z[2] - z[0]),
        contrast,
    )


def windows(rows, flipped=(), counts=None):
    """Yield forecasts before applying either of the retrospective coverage screens."""
    events = sorted(rows, key=lambda r: (r.start, r.index))
    ws = [r for r in events if r.wearer != (r.index in flipped)]
    cs = [r for r in events if r.wearer == (r.index in flipped)]
    count = Counter() if counts is None else counts
    count["rows"] += len(events)
    count["W"] += len(ws)
    for j, w in enumerate(ws):
        s = w.start
        d = s + T
        if j + 1 < len(ws) and ws[j + 1].start <= d:
            count["later_W"] += 1
            continue
        prior = [r for r in cs if r.start <= d]
        if not any(T // 100 <= s - r.start <= 15 * T for r in prior):
            count["no_recent_C"] += 1
            continue
        if any(abs(r.start - s) < T // 100 for r in prior):
            count["near_tie"] += 1
            continue
        incoming = [r for r in prior if r.start > s]
        first = next((r for r in incoming if not copied(w, r, d)), None)
        if incoming and first is None:
            count["copies"] += 1
            continue
        u = max(d, w.clicks[2], first.clicks[2] if first else d) + T // 5
        if u >= d + 15 * T or any(d < r.start <= u for r in events):
            count["too_late"] += 1
            continue
        if prior[-1].clicks[2] > u:
            count["few_clicks"] += 1
            continue
        x = features(ws[: j + 1], prior, u)
        y = int(j + 1 < len(ws) and ws[j + 1].start <= u + 3 * T)
        count["issued"] += 1
        yield w.index, u, x, y, events[-1].start >= u + 3 * T


def training(train, skip=None):
    rows = []
    counts = Counter()
    for tag in TAGS:
        if tag == skip:
            continue
        for t, rec in sorted(train):
            if tag == t:
                rows.extend(
                    (y, *x) for _, _, x, y, ok in windows(train[t, rec], counts=counts) if ok
                )
    table = np.array(rows, dtype=float)
    counts.update(covered=len(rows), positive=int(table[:, 0].sum()))
    return table, dict(counts)


def fit(table, columns):
    y = table[:, 0]
    x = table[:, 1:][:, columns]
    mu = x.mean(axis=0)
    sd = x.std(axis=0)
    sd[sd <= 1e-10] = np.inf
    a = np.column_stack([np.ones(len(y)), np.clip((x - mu) / sd, -4, 4)])
    ridge = np.diag([0.0] + [10.0] * len(columns))
    coef = np.zeros(a.shape[1])
    if y.min() == y.max():
        p = (y.sum() + 0.5) / (len(y) + 1)
        coef[0] = math.log(p / (1 - p))
    else:
        for _ in range(100):
            p = 1 / (1 + np.exp(-a @ coef))
            g = a.T @ (p - y) + ridge @ coef
            coef -= np.linalg.solve((a.T * (p * (1 - p))) @ a + ridge, g)
            if np.max(np.abs(g)) < 1e-10:
                break
        else:
            raise ArithmeticError("Newton fit did not converge")
    return columns, mu, sd, coef


def models(table):
    return fit(table, HISTORY), fit(table, list(range(11)))


def predict(fits, rows):
    out = []
    for cols, mu, sd, b in fits:
        z = np.clip((np.array(rows)[:, cols] - mu) / sd, -4, 4)
        out.append(np.rint(B / (1 + np.exp(-(b[0] + z @ b[1:])))).astype(np.int64))
    return np.column_stack(out)
