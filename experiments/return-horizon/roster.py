"""A chronological S19A / S04 forecast roster. Times are integer 10^-18 seconds."""

import csv
import io
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, groupby
from math import log1p
from pathlib import Path

import xlrd

ROOT = Path(__file__).resolve().parents[2]
STUDY = Path(__file__).resolve().parent
CSV = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ORDER = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw115b sw134a".split()
TEST = ORDER[3:]
BIG = ("sw061b", "sw085a")
T = 10**18
NEAR = T // 100
TOL = T // 500

PINS = "3b38b39570f013b8859c09ef14fba72fb5f8eed44ace7448c7f7cabd90f97627"
MAY = ["May20", "May23"]
SKIP = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
RECENT = [
    "joined",
    "w_age",
    "c_age",
    "w_lag",
    "w_none",
    "c_lag",
    "c_none",
    "w_15",
    "c_15",
    "w_count",
    "w_quiet",
    "w_span",
    "w_shape",
]
PREFIX = ["c_count", "c_quiet", "c_span"]
SHAPE = ["s", "diff", "interaction"]
CONTROL = ["old", "old_diff", "old_interaction"]
KEYS = RECENT + PREFIX + SHAPE + CONTROL


def ticks(value):
    scaled = Decimal(value) * T
    if not scaled.is_finite() or int(scaled) != scaled:
        raise ValueError("unsupported precision or invalid time")
    return int(scaled)


@dataclass(frozen=True)
class Call:
    i: int
    rec: str
    voice: int
    t: int
    gaps: tuple
    clicks: tuple


def read_s19a(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != S19A:
        raise ValueError("expected the S19A CSV at aab40e2")
    data = defaultdict(list)
    days = {d[2:5] for d in ORDER}
    for i, row in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        tag = row["Tag"].strip()
        if tag[2:5] not in days:
            continue
        n = int(Decimal(row["nClicks"]))
        gaps = tuple(ticks(row[f"ICI{k}"]) for k in range(1, min(41, n)))
        if n < 3 or min(gaps) <= 0:
            continue
        t = ticks(row["TsTo"])
        v = int(row["Whale"])
        if Decimal(row["Focal"]) != int(v == 1):
            raise ValueError("unexpected role")
        data[tag].append(
            Call(i, row["REC"].strip(), v, t, gaps, tuple(accumulate(gaps, initial=t)))
        )
    return data


def may_data(folder):
    manifest = ROOT / "experiments" / "after-overlap" / "inputs.sha256"
    if sha256(manifest.read_bytes()).hexdigest() != PINS:
        raise ValueError("use T-1806 inputs.sha256 at the pinned revision")
    out = defaultdict(list)
    clips = 0
    for line in manifest.read_text().splitlines():
        h, name = line.split()
        if not name.startswith("S04/"):
            continue
        rec = Path(name).stem
        if rec in SKIP:
            continue
        date = MAY[0] if rec.startswith("sw140") else MAY[1]
        blob = (folder / Path(name).name).read_bytes()
        if sha256(blob).hexdigest() != h:
            raise ValueError("wrong xls " + rec)
        ws = xlrd.open_workbook(file_contents=blob).sheet_by_index(0)
        assert ws.cell_value(0, 1) == "Focal" and "sec" in ws.cell_value(0, 4)
        clips += 1
        for i in range(1, ws.nrows):
            row = ws.row_values(i)
            click = tuple(ticks(str(v)) for v in row[4:] if isinstance(v, float))
            gaps = tuple(b - a for a, b in zip(click, click[1:]))
            if len(click) < 3 or len(click) != int(row[0]) or min(gaps) <= 0:
                continue
            if row[1] not in (0, 1):
                raise ValueError("unsupported role")
            out[date].append(Call(clips * 100000 + i, rec, 2 - int(row[1]), click[0], gaps, click))
    assert clips == 17 and set(out) == set(MAY)
    return out


def same_prefix(w, c, cut):
    a, b = ([t for t in r.clicks if t <= cut] for r in (w, c))
    if sum(min(abs(t - u) for u in b) <= TOL for t in a) >= 2:
        return True
    if len(a) != len(b) or len(a) < 3:
        return False
    return all(abs(w.gaps[k] - c.gaps[k]) <= TOL for k in range(len(a) - 1))


@dataclass(frozen=True)
class Window:
    day: str
    opener: int
    cut: int
    ready: int
    last: int
    joined: int
    prior: tuple
    end: int
    nextrow: object

    @property
    def slack(self):
        if self.nextrow is None:
            raise ValueError("no next mark")
        return self.nextrow.t - self.ready


def plan(w, prior):
    """A deterministic screen at s+1 given prefixes and previous onsets."""
    d = w.t + T
    others = [r for r in prior if r.voice != 1]
    if not any(NEAR <= w.t - r.t <= 15 * T for r in others):
        return
    if any(abs(r.t - w.t) < NEAR for r in others):
        return
    incoming = [r for r in others if r.t > w.t]
    actual = [r for r in incoming if not same_prefix(w, r, d)]
    if incoming and not actual:
        return
    # This is a stopping rule, the timestamp of the third click is not used
    # to forecast before that third click. If a new onset comes first, skip.
    h = max(d, w.clicks[2], actual[0].clicks[2] if actual else d)
    return h, int(bool(actual))


def windows(data, order=ORDER, latest_only=()):
    out = defaultdict(list)
    for day in order:
        sorted_day = sorted(data[day], key=lambda r: (r.rec, r.t, r.i))
        for _, it in groupby(sorted_day, lambda r: r.rec):
            seq = list(it)
            wearers = [r for r in seq if r.voice == 1]
            # For this pin no overlap of two one-second W decision windows.
            if day not in latest_only and not all(
                b.t - a.t > T for a, b in zip(wearers, wearers[1:])
            ):
                raise ValueError("need a policy to avoid duplicate scores")
            for w in wearers:
                d = w.t + T
                seen = tuple(b for b in seq if b.t <= d)
                if day in latest_only and any(
                    r.voice == 1 and (r.t, r.i) > (w.t, w.i) for r in seen
                ):
                    continue
                p = plan(w, seen)
                if p is None:
                    continue
                h, j = p
                end = seq[-1].t
                future = next((r for r in seq if d < r.t <= d + 15 * T), None)
                out[day].append(
                    Window(day, w.i, d, h, int(seen[-1].voice != 1), j, seen, end, future)
                )
    return out


@dataclass(frozen=True)
class Item:
    day: str
    opener: int
    joined: int
    w2: int  # -1 if uncovered without a known W response
    cover: bool
    cfirst: int  # -1 if no outcome
    x: tuple


def features(history, j, at):
    """Uses only onset roles in the history and clicks <= at."""
    w = [c for c in history if c.voice == 1]
    c = [b for b in history if b.voice != 1]

    def visible(b):
        return [z for z in b.clicks if z <= at]

    def contrast(clicks):
        left, mid, right = clicks[:3]
        return (right - 2 * mid + left) / (right - left)

    def sec(t):
        if t < 0:
            raise ValueError("future cue")
        return log1p(t / T)

    def lag(rows):
        if len(rows) == 1:
            return (0.0, 1)
        return (sec(rows[-1].t - rows[-2].t), 0)

    def detail(clicks):
        return (len(clicks), sec(at - clicks[-1]), sec(clicks[2] - clicks[0]))

    wc, cc = visible(w[-1]), visible(c[-1])
    if min(len(wc), len(cc)) < 3:
        return None
    ws, s = contrast(wc), contrast(cc)
    past = visible(c[-2]) if len(c) > 1 else []
    old = contrast(past) if len(past) >= 3 else 0.0
    age = (sec(at - w[-1].t), sec(at - c[-1].t))
    n = tuple(sum(at - b.t <= 15 * T for b in seq) for seq in (w, c))
    out = (
        j,
        *age,
        *lag(w),
        *lag(c),
        *n,
        *detail(wc),
        ws,
        *detail(cc),
        s,
        abs(s - ws),
        s * j,
        old,
        abs(old - ws),
        old * j,
    )
    assert len(out) == len(KEYS)
    return out


def examples(data, opportunity, order):
    result = []
    counts = []
    for d in order:
        records = defaultdict(list)
        for call in data[d]:
            records[call.rec].append(call)
        later = set()
        dropped = Counter()
        for item in opportunity[d]:
            at = item.ready + T // 5
            if at >= item.cut + 15 * T or (item.nextrow and item.nextrow.t <= at):
                dropped["early"] += 1
                continue
            x = features(item.prior, item.joined, at)
            if x is None:
                dropped["few"] += 1
                continue
            # Erasing all clicks beyond the decision time cannot change a feature.
            erased = tuple(
                replace(r, clicks=tuple(t for t in r.clicks if t <= at), gaps=())
                for r in item.prior
            )
            assert x == features(erased, item.joined, at)
            clip = records[item.prior[-1].rec]
            observed = item.end >= at + 2 * T
            event = any(a.voice == 1 and at < a.t <= at + 2 * T for a in clip)
            y = 1 if event else 0 if observed else -1
            z = -1
            if item.nextrow:
                z = int(item.nextrow.voice != 1)
                assert item.nextrow.i not in later
                later.add(item.nextrow.i)
            result.append(Item(d, item.opener, item.joined, y, observed, z, x))
        a = [v for v in result if v.day == d]
        counts.append(
            dict(
                day=d,
                valid=len(data[d]),
                openings=len(opportunity[d]),
                before_ready=dropped["early"],
                missing_third=dropped["few"],
                eligible=len(a),
                covered=sum(v.cover for v in a),
                w_within=sum(v.cover and v.w2 == 1 for v in a),
                known_extra=sum(not v.cover and v.w2 == 1 for v in a),
                entirely_unknown=sum(v.w2 == -1 for v in a),
                next_role=sum(v.cfirst != -1 for v in a),
            )
        )
        assert len(a) + sum(dropped.values()) == len(opportunity[d])
    return result, counts


def roster(data):
    w = windows(data, ORDER + MAY, latest_only=MAY)
    return (*examples(data, w, ORDER + MAY), w)


def inputs(folder):
    data = read_s19a(folder / CSV)
    data.update(may_data(folder / "S04"))
    return data
