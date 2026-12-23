"""T-1168. Run on an external directory containing Remote/. No output files."""

from collections import Counter
from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt
import soundfile as sf
import xlrd


RATE = 96000
SOS = butter(4, (2000, 24000), btype="bandpass", fs=RATE, output="sos")
FREQ = np.fft.rfftfreq(192, 1 / RATE) / 1000
BAND = (FREQ >= 2) & (FREQ <= 24)
LABELS = "count span beat closing position scatter level rise centre width".split()
# S120 exact recording names (CETI23, March). No cross-file row joins.
DATES = {
    n: day
    for day, nums in [
        (1, [70]),
        (2, [86]),
        (3, [104]),
        (4, [109, 116]),
        (7, [157]),
        (10, [184, 192]),
        (13, [205, 221, 225]),
        (15, [232]),
    ]
    for n in nums
}


def blocks(names):
    """Bind file variants, neighbours within five and shared known dates."""
    labels = {}
    for name in sorted(names):
        num = int(name[7:10])
        day = (
            "220709"
            if name.startswith("CETI22")
            else ("2303%02d" % DATES[num] if num in DATES and len(name) == 10 else "?")
        )
        labels[name] = [name, day]
        for other, (block, date) in labels.items():
            if (
                name[:6] == other[:6]
                and abs(num - int(other[7:10])) <= 5
                or day != "?"
                and day == date
            ):
                old = labels[name][0]
                if old != block:
                    for data in labels.values():
                        if data[0] in (old, block):
                            data[0] = min(old, block)
    return labels


@dataclass(eq=False)
class Call:
    row: int
    start: float
    end: float
    ipi: float = None
    x: np.ndarray = None
    clipped: bool = False


def pulse(raw, t):
    # Filter each click locally. No signal from a later response is needed.
    i = round(t * RATE)
    if i < 1152 or i + 2304 > len(raw):
        return None
    y = raw[i - 1152 : i + 2304]
    w = sosfiltfilt(SOS, y.mean(axis=1))
    k = 960 + np.argmax(abs(w[960:1537]))
    env = abs(hilbert(w[k - 48 : k + 769]))
    env -= np.median(env)
    ac = np.correlate(env, env, "full")[len(env) - 1 : len(env) + 481]
    if ac[0] <= 0:
        return None
    # 192 samples at 96 kHz. Power, not log amplitude, weights the frequency bins.
    power = abs(np.fft.rfft(w[k - 48 : k + 144] * np.hanning(192)))[BAND] ** 2
    if power.sum() == 0 or w[k] == 0:
        return None
    centroid = np.average(FREQ[BAND], weights=power)
    width = np.sqrt(np.average((FREQ[BAND] - centroid) ** 2, weights=power))
    return (
        ac / ac[0],
        20 * np.log10(abs(w[k])),
        centroid,
        width,
        bool(np.max(abs(y)) >= 32767 / 32768),
    )


def measure(raw, row, times):
    c = Call(row, times[0], times[-1])
    if len(times) < 4:
        return c, "short"
    pulses = [pulse(raw, t) for t in times]
    if any(p is None for p in pulses):
        return c, "edge"
    ac, levels, centre, width, clips = zip(*pulses)
    m = np.mean(ac, axis=0)
    # 173..480 samples for 1.8..5 ms. As in T-1056, interpolate the pooled peak.
    j = max(
        (i for i in range(173, 481) if m[i - 1] <= m[i] >= m[i + 1]),
        key=m.__getitem__,
        default=None,
    )
    if j is None:
        return c, "weak"
    curve = m[j - 1] - 2 * m[j] + m[j + 1]
    ipi = (j + (0.5 * (m[j - 1] - m[j + 1]) / curve if curve else 0)) / 96
    per_click = (173 + np.argmax(np.array(ac)[:, 173:481], axis=1)) / 96
    if np.mean(abs(per_click - ipi) <= 0.05) < 0.6:
        return c, "weak"
    c.ipi, c.clipped = ipi, any(clips)
    g = np.round(np.diff(times), 12)  # suppress binary noise in equal decimal gaps
    c.x = np.array(
        [
            len(times),
            np.log(times[-1] - times[0]),
            np.log(np.median(g)),
            np.log(g[-1] / g[0]),
            np.argmax(g) / (len(g) - 1),
            np.log(g).std(),
            np.median(levels),
            levels[-1] - levels[0],
            np.median(centre),
            np.median(width),
        ]
    )
    return c, "usable"


def inputs(root):
    paths = {}
    for line in Path(__file__).with_name("paired-opening.sha256").read_text().splitlines():
        digest, name = line.split()
        if not name.startswith("Remote/"):
            continue
        with (root / name).open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Wrong release of " + name)
        paths.setdefault(Path(name).stem, {})[Path(name).suffix] = root / name
    assert len(paths) == 33 and all(set(p) == {".xls", ".WAV"} for p in paths.values())
    return paths


def read(paths):
    sheet = xlrd.open_workbook(paths[".xls"]).sheet_by_index(0)
    info = sf.info(paths[".WAV"])
    assert info.samplerate == RATE and info.subtype == "PCM_16"
    raw, _ = sf.read(paths[".WAV"], always_2d=True)
    counts = Counter()
    rows = []
    for i in range(sheet.nrows):
        times = [float(x) for x in sheet.row_values(i) if x != ""]
        assert times and all(b > a for a, b in zip(times, times[1:]))
        c, status = measure(raw, i + 1, times)
        counts[status] += 1
        rows.append(c)
    return info, counts, sorted(rows, key=lambda c: (c.start, c.row))


def near(a, b):
    return b.ipi is not None and abs(a.ipi - b.ipi) <= 0.05


def choose(a, rows, duration):
    """Exposure gate. Access only completed histories. No target, fitted label or future centre."""
    if a.end + 0.1 + 15 > duration:
        return "headroom", None
    pool = sorted(
        (c for c in rows if c.ipi is not None and 0.1 <= a.start - c.end <= 60),
        key=lambda c: (-c.end, c.row),
    )
    b = next((c for c in pool if abs(c.ipi - a.ipi) >= 0.20), None)
    if b is None:
        return "noB", None
    a0 = next((c for c in pool if near(a, c)), None)
    if a0 is None:
        return "noA0", None
    b0 = next((c for c in pool if near(b, c) and b.start - c.end >= 0.1), None)
    if b0 is None:
        return "noB0", None
    return "issued", (a0, a, b0, b)


def forecasts(h):
    a0, a, b0, b = (c.x for c in h)
    step = (a - a0) / 2
    own = (b - b0) / 2
    return np.array([b + step, b, b + own, b - own, b0 + step, b0])


def issue(rows, duration):
    verdicts = Counter()
    pending = []
    for a in sorted(rows, key=lambda c: (c.end, c.row)):
        if a.ipi is None:
            continue
        past = [c for c in rows if c.end < a.start]
        status, h = choose(a, past, duration)
        assert (status, h) == choose(a, rows, duration)
        # Also replace every subsequent annotation by a different competing mark.
        # Future audio cannot enter a feature window, which ends well before decision.
        changed = [
            Call(c.row, a.end + 1, a.end + 2, a.ipi + 0.4, -a.x) if c.start > a.end + 0.1 else c
            for c in rows
        ]
        assert (status, h) == choose(a, changed, duration)
        verdicts[status] += 1
        if h:
            pending.append((h, forecasts(h)))
    return verdicts, pending


def certain(h, y, rows, duration):
    """Sufficient order screen. Relative time can move 0.1 s with two 50 ms errors."""
    a0, a, b0, b = h
    if (
        duration - a.end < 15.15
        or not 0.2 < y.start - a.end < 15
        or b.start - b0.end <= 0.2
        or y.start - b.end <= 0.1
    ):
        return False
    # Check all competitors' membership and their ranking against the selected reference.
    for c in rows:
        if c.ipi is None:
            continue
        if c is not a:
            distance = a.start - c.end
            if 0 <= distance <= 60.1:
                if near(a, c):
                    pick = a0
                elif abs(c.ipi - a.ipi) >= 0.2:
                    if c is not b and c.end >= b.end - 0.1:
                        return False
                    if not near(b, c) or c is b or b.start - c.end < 0:
                        continue
                    pick = b0
                else:
                    pick = b0 if near(b, c) and b.start - c.end >= 0 else None
                if pick and c is not pick and c.end >= pick.end - 0.1:
                    return False
        if c not in (y, b) and near(b, c) and b.end - 0.1 <= c.start <= y.start + 0.1:
            return False
    return all(0.2 < a.start - c.end < 59.9 for c in (a0, b, b0))


def score(rows, duration, counts, pending):
    seen, used = set(), set()
    for h, predictions in pending:
        a0, a, b0, b = h
        y = next((c for c in rows if c.start > b.end and near(b, c)), None)
        if y is None or y.start > a.end + 0.1 + 15:
            counts["missing"] += 1
        elif y.start <= a.end + 0.1:
            counts["early"] += 1
        elif y in seen:
            counts["repeat"] += 1
        else:
            seen.add(y)
            counts["scored"] += 1
            calls = h + (y,)
            unique = used.isdisjoint(calls)
            if unique:
                used.update(calls)
            clear = y.start - a.end > 0.5 and all(
                near(a, c) or near(b, c) for c in rows if b.end < c.start < y.start
            )
            flags = dict(
                clear=clear,
                distinct=unique,
                clock=certain(h, y, rows, duration),
                unclipped=not any(c.clipped for c in calls),
            )
            errors = abs(predictions - np.array([y.x] * 4 + [b.x] * 2))
            delta = a.x - a0.x
            slope = np.where(b.x == y.x, abs(delta), delta * np.sign(b.x - y.x))
            yield tuple(c.row for c in calls), slope, flags, errors


def mean_error(sample, grouping=0):
    groups = sorted(set(t[grouping] for t in sample))
    return np.mean(
        [np.mean([t[-1] for t in sample if t[grouping] == g], axis=0) for g in groups], axis=0
    )


def reduction(e, k=1, j=0):
    return 100 * (1 - e[j] / np.where(e[k] > 1e-9, e[k], np.nan))


def report(sample):
    blocks_seen = sorted({t[0] for t in sample})
    print("nan indicates a zero baseline error")
    print("% error reduction vs hold by block (in feature order)")
    for block in blocks_seen:
        items = [x for x in sample if x[0] == block]
        e = mean_error(items)
        print(block, len(items), " ".join(f"{n:+.2f}" for n in reduction(e)))
    print("Sensitivity. Positive percentages favour using A over persistence.")
    checks = {}
    for key in ("clear", "distinct", "clock", "unclipped"):
        items = [t for t in sample if t[-2][key]]
        checks[key] = reduction(mean_error(items)) if items else np.full(10, np.nan)
        print(key, len(items), np.round(checks[key], 2))
    year = reduction(mean_error(sample, 1))
    print("year", len(sample), np.round(year, 2))
    e = mean_error(sample)
    comparison = np.stack([reduction(e, k) for k in range(1, 4)])
    back = reduction(e, 5, 4)
    delete = (
        np.array([reduction(mean_error([t for t in sample if t[0] != g])) for g in blocks_seen])
        if len(blocks_seen) > 1
        else np.full((1, 10), np.nan)
    )
    d = np.stack([t[-1][1] - t[-1][0] for t in sample])
    print(
        "feature | wins losses ties | MAE signal hold own reverse back backHold |"
        " gains vs hold own reverse backwards minDelete maxDelete | verdict"
    )
    for j, label in enumerate(LABELS):
        wl = [sum(d[:, j] > 1e-9), sum(d[:, j] < -1e-9), sum(abs(d[:, j]) <= 1e-9)]
        gains = [*comparison[:, j], back[j], delete[:, j].min(), delete[:, j].max()]
        lead = (
            len(blocks_seen) >= 3
            and all(comparison[:, j] >= 10)
            and comparison[0, j] > back[j]
            and delete[:, j].min() > 0
            and year[j] > 0
            and checks["distinct"][j] > 0
            and checks["clear"][j] > 0
        )
        verdict = "lead" if lead else "failed" if e[0, j] >= e[1, j] - 1e-9 else "unresolved"
        print(label, *wl, *(f"{v:.6f}" for v in e[:, j]), *(f"{v:.2f}" for v in gains), verdict)
    print("Miss ledger. Rows A0 A B0 B target. + beats hold, - loses, = ties, in feature order.")
    for i, (_, _, name, ids, _, flags, _) in enumerate(sample):
        marks = "".join("+" if v > 1e-9 else "-" if v < -1e-9 else "=" for v in d[i])
        print(name, *ids, marks, *(k for k, v in flags.items() if v))


def view_check(paths):
    """Follow-up timing matches across recordings. No change to the sample."""
    from scipy.signal import correlate
    from itertools import combinations

    by_count = {}
    for name, files in paths.items():
        s = xlrd.open_workbook(files[".xls"]).sheet_by_index(0)
        for i in range(s.nrows):
            a = [float(x) for x in s.row_values(i) if x != ""]
            if len(a) >= 4:
                by_count.setdefault(len(a), []).append((name, i + 1, a[0], np.diff(a)))

    def segment(name, t, side):
        lo = round(t * RATE) - 3840 - side
        size = 7680 + 2 * side
        if lo < 0:
            return None
        w, _ = sf.read(paths[name][".WAV"], start=lo, frames=size, always_2d=True)
        return w.mean(axis=1) if len(w) == size else None

    def peak(x, y):
        if x is None or y is None:
            return np.nan
        x = x - x.mean()
        squares = np.cumsum(np.r_[0.0, y * y])
        sums = np.cumsum(np.r_[0.0, y])
        v = squares[len(x) :] - squares[: -len(x)]
        v -= (sums[len(x) :] - sums[: -len(x)]) ** 2 / len(x)
        r = correlate(y, x, mode="valid", method="fft")
        return max(abs(r) / np.sqrt(np.maximum(v * (x @ x), 1e-30)))

    tested = close = 0
    for group in by_count.values():
        for (n, i, t, g), (m, j, u, h) in combinations(group, 2):
            if n == m:
                continue
            tested += 1
            if max(abs(g - h)) < 0.002:
                close += 1
                x = segment(n, t, 0)
                print(
                    "view",
                    n,
                    i,
                    m,
                    j,
                    peak(x, segment(m, u, 480)),
                    peak(x, segment(m, u + 0.15, 480)),
                )
    print("equal-count pairs across files", tested, "near gap matches", close)


def slopes(sample):
    def average(items):
        return np.mean(
            [
                np.mean([t[-3] for t in items if t[0] == b], axis=0)
                for b in sorted(set(t[0] for t in items))
            ],
            axis=0,
        )

    print("Post hoc right slope at zero. Nonnegative rules out a gain for any positive weight.")
    print("all", np.round(average(sample), 6))
    if len({t[0] for t in sample}) > 1:
        for block in sorted({t[0] for t in sample}):
            sub = [t for t in sample if t[0] != block]
            print(
                "omit",
                block,
                "slope",
                np.round(average(sub), 6),
                "gain vs hold",
                np.round(reduction(mean_error(sub)), 2),
            )


def main(root):
    paths = inputs(root)
    group = blocks(paths)
    totals = Counter()
    sample = []
    print("file date block channels seconds rows usable issued scored")
    for name in sorted(paths):
        info, counts, rows = read(paths[name])
        decisions, pending = issue(rows, info.duration)
        counts.update(decisions)
        block, day = group[name]
        for ids, slope, flags, errors in score(rows, info.duration, counts, pending):
            sample.append((block, name[:6], name, ids, slope, flags, errors))
        totals.update(counts)
        print(
            name,
            day,
            block,
            info.channels,
            round(info.duration, 3),
            len(rows),
            counts["usable"],
            counts["issued"],
            counts["scored"],
        )
    print("totals", dict(totals))
    if sample:
        report(sample)
        slopes(sample)
    view_check(paths)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
