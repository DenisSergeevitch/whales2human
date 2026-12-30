"""Rebuild the two tag lists. Keep observations and matches in memory."""

import csv
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import hashlib
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
TAGS = ("sw19_241a", "sw19_241b")
MARKS = (168025, 91942)
OFFSET = 4230
ORIGIN = 30765.4
MIDNIGHT = 1567036800
SHIFT = (-120, -60, 0, 60, 120)
TICKS = 10**13


@dataclass(frozen=True)
class Start:
    key: int
    a: Fraction
    b: Fraction
    gap: Fraction
    za: Fraction | None = None
    zb: Fraction | None = None

    @property
    def delay(self):
        return self.b - self.a


@dataclass(frozen=True)
class Minute:
    key: int
    sender: int
    block: int
    difference: int
    before: int
    baseline: bool
    surfaced: bool


@dataclass
class Series:
    times: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    base: np.ndarray
    surface: np.ndarray
    row: np.ndarray


def require(ok, message):
    if not ok:
        raise ValueError(message)


def raw_marks(root):
    for entry in (HERE.parent / "pressure-time.sha256").read_text().splitlines():
        pin, name = entry.split()
        with (root / name).open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == pin, name)
    rows = {f'"{tag}"'.encode(): [] for tag in TAGS}
    with (root / "S429C/clall.txt").open("rb") as stream:
        require(next(stream).split() == [b'"sss"', b'"tag"', b'"z"'], "schema")
        for line in stream:
            if b"sw19_241" not in line:
                continue
            _, t, tag, z = line.split()
            if tag in rows:
                rows[tag].append((t, z))
    pairs = []
    for items, expected in zip(rows.values(), MARKS, strict=True):
        require(len(items) == expected, "original tag count")
        unique = {}
        for t, z in items:
            ticks = Decimal(t.decode("ascii")) * TICKS
            require(ticks.is_finite() and ticks == int(ticks), "precision")
            unique.setdefault(int(ticks), (float(t), z))
        seq = sorted(unique.items())
        exact = [i for i, _ in seq]
        times = np.array([e[0] for _, e in seq])
        depths = [e[1] for _, e in seq]
        require(np.isfinite(times).all() and (np.diff(times) > 0).all(), "ordering")
        require(np.isfinite(np.array(depths, dtype=float)).all(), "nonfinite depth")
        pairs.append((times, exact, depths))
    return pairs


def minute_data(root):
    import rdata

    obj = rdata.read_rda(root / "S160W/Supplementary_data.Rdata")
    tab = obj["mtab"]
    require(tab.datetime.dtype.kind == "f", "expected UTC seconds")
    out = []
    for tag, length in zip(TAGS, (1406, 1254), strict=True):
        sel = np.flatnonzero((tab.ind == tag).to_numpy())
        ids = sel[np.argsort(tab.datetime.to_numpy()[sel])]
        sub = tab.iloc[ids]
        time = sub.datetime.to_numpy() - MIDNIGHT
        depth = sub.depth_first.to_numpy()
        strokes = sub.fluken.to_numpy(dtype=float)
        require(len(time) == length and np.all(np.diff(time) == 60), "minute grid")
        require(np.isfinite(strokes).all() and np.isfinite(depth).all(), "minute fields")
        require(np.all(strokes == np.round(strokes)), "count unit")
        out.append(
            Series(
                time,
                depth,
                strokes.astype(int),
                np.ravel(obj["fitBool_baseline"]).astype(bool)[ids],
                (sub.state == "Surface").to_numpy(),
                ids + 1,
            )
        )
    return out


def candidates(x, y, unit=1):
    """Generate five-mark seeds on both clocks, including all competitors."""
    a, b = np.diff(x), np.diff(y)
    valid = np.ones(len(x) - 4, dtype=bool)
    for i in range(4):
        valid &= a[i : i + len(valid)] > (unit // 5 if unit > 1 else 0.2)
    starts = np.flatnonzero(valid)
    lo = np.searchsorted(y[:-4], x[starts] - 3 * unit)
    hi = np.searchsorted(y[:-4], x[starts] + 3 * unit)
    lengths = hi - lo
    ii = np.repeat(starts, lengths)
    jj = np.repeat(lo - np.cumsum(lengths) + lengths, lengths) + np.arange(len(ii))
    for k in range(4):
        ok = abs(a[ii + k] - b[jj + k]) < (unit // 500 if unit > 1 else 0.002)
        ii, jj = ii[ok], jj[ok]
    return list(zip(map(int, ii), map(int, jj)))


def chain(x, y, seeds, unit=1, cut=None):
    """Only admit seeds whose fifth mark has arrived on both nominal axes."""
    pairs = set()
    for i, j in seeds:
        if cut is None or max(x[i + 4], y[j + 4]) <= cut:
            pairs.update((i + k, j + k) for k in range(5))
    runs = []
    tol = unit // 50 if unit > 1 else 0.02
    for i, j in sorted(pairs):
        lag = y[j] - x[i]
        for run in reversed(runs):
            p, q = run[-1]
            if x[i] - x[p] <= 60 * unit and abs(lag - (y[q] - x[p])) < tol:
                run.append((i, j))
                break
        else:
            runs.append([(i, j)])
    return [r for r in runs if len(r) >= 12]


def vote(x, y, pair, edge):
    def score(t, at):
        if edge == "start":
            first, prior = at, at - 1
        else:
            first, prior = at - 3, at + 1
        if prior < 0 or prior >= len(t) or first < 0 or first + 3 >= len(t):
            return np.nan
        inside = np.median(np.diff(t[first : first + 4]))
        return abs(np.log(abs(t[prior] - t[at]) / inside))

    a, b = (score(t, i) for t, i in zip((x, y), pair))
    if a < 0.1 and b > 0.2:
        return 1
    if b < 0.1 and a > 0.2:
        return -1
    return 0


def both_names(x, y, runs):
    first = [vote(x, y, r[0], "start") for r in runs]
    last = [vote(x, y, r[-1], "end") for r in runs]
    both = [int(np.sign(a + b)) for a, b in zip(first, last, strict=True)]
    return first, both


def historical(x, y, runs, both):
    table = []
    for r, name in zip(runs, both, strict=True):
        if name:
            i, j = np.array(r).T
            table.append((np.median(x[i]), np.median(y[j] - x[i]), name))
    t, d, v = np.array(table).T
    centre = (t.min() + t.max()) / 2
    scores = [
        int((v * np.sign(d - o - p * (t - centre)) > 0).sum())
        for o in np.arange(-1, 1.001, 0.02)
        for p in np.arange(-50, 51, 5) * 1e-6
    ]
    return {
        "named": len(v),
        "best": max(scores),
        "maximizers": scores.count(max(scores)),
        "zero": int((v * d > 0).sum()),
        "blocks": 1 + int(np.sum(np.diff(t) > 600)),
    }


def starts(raw, runs):
    (_, ta, za), (_, tb, zb) = raw
    out = []
    for n, r in enumerate(runs, 1):
        i, j = r[0]
        za0, zb0 = Fraction(za[i].decode()), Fraction(zb[j].decode())
        out.append(
            Start(
                n, Fraction(ta[i], TICKS), Fraction(tb[j], TICKS) + OFFSET, abs(za0 - zb0), za0, zb0
            )
        )
    return out


def templates(raw):
    x, y = raw[0][0], raw[1][0] + OFFSET
    controls = {}
    for shift in SHIFT:
        b = y + shift if shift else y
        seeds = candidates(x, b)
        runs = chain(x, b, seeds)
        controls[str(shift)] = [len(seeds), len(runs)]
        if shift == 0:
            keep = seeds, runs
    seeds, runs = keep
    times = [np.array(u[1], dtype=np.int64) for u in raw]
    times[1] += OFFSET * TICKS
    exact_seeds = candidates(*times, unit=TICKS)
    exact_runs = chain(*times, exact_seeds, unit=TICKS)
    first, both = both_names(x, y, runs)
    past = historical(x, y, runs, both)
    require(
        (len(runs), sum(map(bool, first)), past["named"], past["best"]) == (50, 30, 45, 45),
        "reference selection changed",
    )
    check = {
        "raw_counts": list(MARKS),
        "distinct": [len(x), len(y)],
        "seeds_and_stretches": controls,
        "first_votes": sum(map(bool, first)),
        "original": past,
        "decimal_seeds": len(exact_seeds),
        "decimal_runs": len(exact_runs),
        "identical_decimal": runs == exact_runs,
        "seed_symmetric_difference": len(set(exact_seeds) ^ set(seeds)),
    }
    return x, y, seeds, runs, first, both, starts(raw, runs), check


def forecast(x, y, seeds, runs, first, series):
    """Fixed list for the role audit. Stroke fields are read only after selection."""
    candidates_by_time = []
    pre = {}
    for key, (r, name) in enumerate(zip(runs, first, strict=True), 1):
        if not name:
            continue
        recipient = int(name == 1)
        own, other = series[recipient], series[1 - recipient]
        i, j = r[0]
        end_a, end_b = r[11]
        at = int(own.times.searchsorted(ORIGIN + max(x[end_a], y[end_b]) + 10))
        before = int(own.times.searchsorted(ORIGIN + min(x[i], y[j]))) - 2
        if at < 3 or at >= len(own.times) or before < 3:
            continue
        issue = own.times[at]
        k = int(other.times.searchsorted(issue, side="right")) - 1
        if k < 3 or issue - other.times[k] >= 60:
            continue
        eligible = chain(x, y, seeds, cut=issue - ORIGIN)
        require(any(p[:12] == r[:12] for p in eligible), "parent prefix")
        candidates_by_time.append((issue, key, recipient, at, before, k))
    used, minutes = set(), []
    block, previous = 0, -np.inf
    # Keep the whole set of starts on the truncated lists, not their ending votes.
    for issue, key, recipient, at, before, k in sorted(candidates_by_time):
        if int(issue // 60) in used:
            continue
        used.add(int(issue // 60))
        own, other = series[recipient], series[1 - recipient]
        cut = issue - ORIGIN - 5
        p = chain(x, y, seeds, cut=cut)
        i, j = runs[key - 1][0]
        prefix = [q[:12] for q in p if q[0][0] < i and q[0][1] < j]
        target = runs[key - 1][:12]
        now = vote(x[x <= cut], y[y <= cut], target[0], "start")
        seen = any(q[:12] == target for q in p) and now == first[key - 1]
        pre[key] = (seen, prefix, cut)
        if issue - previous > 600:
            block += 1
        previous = issue

        def delta(h):
            return int(own.strokes[h] - np.median(own.strokes[h - 3 : h]))

        base = own.base[at - 3 : at + 1].all() and other.base[k - 3 : k + 1].all()
        minutes.append(
            Minute(
                key,
                first[key - 1],
                block,
                delta(at),
                delta(before),
                bool(base),
                bool(own.surface[at - 3 : at + 1].any()),
            )
        )
    require(len(minutes) == 26, "parent minute denominator")
    return minutes, pre


def parent_audit(runs, minutes):
    with (HERE.parent / "shared-effort/selection.csv").open() as f:
        sel = list(csv.DictReader(f))
    with (HERE.parent / "shared-effort/cases.csv").open() as f:
        rows = list(csv.DictReader(f))
    require([len(r) for r in runs] == [int(e["pairs"]) for e in sel], "stretch sizes")
    require({m.key for m in minutes} == {int(x["run"]) for x in sel if x["gate"] == "kept"}, "kept")
    for r, m in zip(rows, minutes, strict=True):
        require(
            (m.key, m.sender, m.block, m.difference, m.baseline)
            == (
                int(r["run"]),
                1 if r["A"] == "a" else -1,
                int(r["block"]),
                float(r["change"]),
                bool(int(r["baseline"])),
            ),
            "parent role or movement",
        )
