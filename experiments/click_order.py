"""T02. Compare local intervals of the same two clicks at two receivers."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate, combinations, pairwise, product
from math import inf, sqrt
from pathlib import Path
from statistics import median

import xlrd

# Common exact unit for 1e-7 s dialogue ticks and 60 kHz worksheet samples.
SEC = 30_000_000
MS, SAMPLE = SEC // 1000, SEC // 60_000
DATES = dict(
    zip(
        "106 114 119 061 078 085 090".split(),
        "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split(),
    )
)
MAY = "20180520"
ERROR = (0.25, 1, 2, 5)


@dataclass(frozen=True)
class Series:
    rec: str
    row: int
    role: int
    times: tuple

    def prefix(self, may):
        return self.times if may else self.times[:5]


def inputs(root, manifest):
    for line in Path(__file__).with_name(manifest).read_text().splitlines():
        sha, name = line.split()
        if name != "S01/sperm-whale-dialogues.csv" and manifest == "inputs.sha256":
            continue
        yield root / name, sha


def verify(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Wrong release of {path.name}")


def ticks(x):
    return round(Decimal(x) * SEC)


def load(root):
    table = defaultdict(lambda: defaultdict(list))
    ((path, sha),) = inputs(root, "inputs.sha256")
    verify(path, sha)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag[:3] in DATES:
                gaps = [ticks(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
                t = tuple(accumulate(gaps, initial=ticks(r["TsTo"])))
                table[DATES[tag[:3]]][tag].append(Series(r["REC"], row, int(r["Whale"]), t))
    for path, sha in inputs(root / "S04", "sensor-shape.sha256"):
        if path.suffix != ".xls":
            continue
        verify(path, sha)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            t = tuple(round(v * 60_000) * SAMPLE for v in r[4:] if v != "")
            if len(t) == r[0] and all(a < b for a, b in pairwise(t)) and r[1] in (0, 1):
                tag = path.stem[:6]
                table[MAY][tag].append(Series(path.stem, i + 1, int(r[1]), t))
    return table


def eligible(c, may):
    t = c.times
    if may:
        return len(t) >= 4
    return len(t) >= 5 and t[4] - t[0] <= 2 * SEC and all(b - a >= 15 * MS for a, b in pairwise(t[:5]))


def same(a, b, may, omit=None, reverse=False):
    x, y = a.prefix(may), b.prefix(may)
    if len(x) != len(y):
        return False
    keep = [k for k in range(len(x)) if k != omit]
    tol = (2 if may else 1) * MS
    if reverse:
        y = tuple(-t for t in reversed(y))
    return all(abs((x[j] - x[i]) - (y[j] - y[i])) <= (j - i) * tol for i, j in pairwise(keep))


def offset(a, b, k=0):
    return b.times[k] - a.times[k]


def clock_bin(a, b, k=0):
    return (offset(a, b, k) + SEC // 2) // SEC


def unique(links):
    left = Counter(a for a, _ in links)
    right = Counter(b for _, b in links)
    return [(a, b) for a, b in links if left[a] == right[b] == 1]


def candidates(left, right, may):
    raw = [(a, b) for a, b in product(left, right) if same(a, b, may)]
    reverse = [(a, b) for a, b in product(left, right) if same(a, b, may, reverse=True)]
    return raw, reverse


def select(raw, reverse, may, show=True):
    def report(*args):
        if show:
            print(*args)

    if not may:
        modes = Counter(clock_bin(a, b) for a, b in raw)
        top = modes.most_common(2)
        if not top or top[0][1] < 5 or (len(top) == 2 and top[0][1] == top[1][1]):
            report("unanchored", len(raw), "reverse candidates", len(reverse))
            return [], None
        k = top[0][0]
        links = unique([(a, b) for a, b in raw if clock_bin(a, b) == k])
        report(
            "links",
            len(raw),
            modes[k],
            len(links),
            "reversed",
            sum(clock_bin(a, b) == k for a, b in reverse),
            "±1s",
            modes[k - 1],
            modes[k + 1],
        )
        return links, k
    windows = defaultdict(list)
    for a, b in unique(raw):
        windows[a.rec, b.rec].append((a, b))
    links = []
    controls = Counter()
    for key, pairs in windows.items():
        if len(pairs) < 4:
            continue
        diff = [offset(*pair) for pair in pairs]
        for i, pair in enumerate(pairs):
            residual = diff[i] - median(diff[:i] + diff[i + 1 :])
            for shift in (-1, 0, 1):
                controls[shift] += abs(residual + shift * SEC) <= 15 * MS
            if abs(residual) <= 15 * MS:
                links.append(pair)
        for a, b in reverse:
            if (a.rec, b.rec) == key and abs(offset(a, b) - median(diff)) <= 15 * MS:
                controls["reversed"] += 1
    report(
        "links",
        len(raw),
        len(unique(raw)),
        len(links),
        "reversed",
        controls["reversed"],
        "±1s",
        controls[-1],
        controls[1],
    )
    return links, None


def omit_ok(link, pos, left, right, anchor, may):
    a, b = link

    def possible(x, y):
        return (may or clock_bin(x, y, int(pos == 0)) == anchor) and same(x, y, may, omit=pos)

    return [x for x in left if possible(x, b)] == [a] and [y for y in right if possible(a, y)] == [b]


def clean(link, k, views):
    for c, calls in zip(link, views):
        if any(
            abs(t - c.times[k]) <= 2 * MS
            for other in calls
            if other.rec == c.rec and other != c
            for t in other.times
        ):
            return False
    return True


def speed(x, y, error_ms=1):
    """Smallest common speed cap consistent with a necessary direct-path bound."""
    tolerance = 2 * error_ms * MS
    if min(x, y) < -tolerance and max(x, y) > tolerance:
        return inf
    longer = (max(abs(x), abs(y)) - tolerance) / 1.001
    shorter = (min(abs(x), abs(y)) + tolerance) / 0.999
    if longer <= shorter:
        return 0.0
    q = sqrt(longer / shorter)
    return 1400 * (q - 1) / (q + 1)


def deltas(a, b, i, j):
    return tuple(v.times[j] - u.times[i] for u, v in zip(a, b))


def label(a, b):
    return "/".join(f"{c.row}:{c.role}" for c in [a[0], b[0], a[1], b[1]])


def close(a, b):
    return all(c.rec == d.rec for c, d in zip(a, b)) and max(map(abs, deltas(a, b, 0, 0))) <= 1.5 * SEC


def compare(a, b, views, left, right, anchor, may):
    na, nb = [min(5, len(p[0].times)) for p in (a, b)]
    checks = {
        (p, k): (clean(p, k, views), omit_ok(p, k, left, right, anchor, may))
        for p, n in [(a, na), (b, nb)]
        for k in range(n)
    }
    delta = {(i, j): deltas(a, b, i, j) for i, j in product(range(na), range(nb))}
    valid = {ij for ij in delta if all(checks[a, ij[0]] + checks[b, ij[1]])}
    return checks, delta, valid


def inject(a, b, views, left, right, raw, may, shift):
    """One B on tag two moves. Gaps, hence the raw candidate graph, are invariant."""
    moved = replace(b[1], times=tuple(t + shift * MS for t in b[1].times))

    def swap(c):
        return moved if c == b[1] else c

    links, anchor = select([(x, swap(y)) for x, y in raw], [], may, show=False)
    other = (b[0], moved)
    if a not in links or other not in links or not close(a, other):
        return Counter(tried=1)
    modified = (views[0], [swap(c) for c in views[1]])
    _, delta, valid = compare(a, other, modified, left, [swap(c) for c in right], anchor, may)
    flips = {ij for ij, d in delta.items() if speed(*d) == inf}
    return Counter(
        tried=1,
        kept=1,
        any=bool(flips),
        safe=bool(flips & valid),
        entry=any(j == 0 for i, j in flips & valid),
    )


def critical_error(x, y):
    """Per-mark allowance in ms that reduces the same-order bound to 15 m/s."""
    if x * y <= 0:
        raise ValueError("Only for same-order arrivals")
    ratio = ((1400 + 15) / (1400 - 15)) ** 2 * 1.001 / 0.999
    small, large = sorted((abs(x), abs(y)))
    return max(0.0, (large - ratio * small) / (2 * MS * (1 + ratio)))


def measure(day, tags, views, details, stress, entry):
    may = day == MAY
    left, right = [[c for c in group if eligible(c, may)] for group in views]
    print("matching", day, *tags, len(left), len(right), end=" ")
    raw, reverse = candidates(left, right, may)
    links, anchor = select(raw, reverse, may)
    pairs = []
    for a, b in combinations(sorted(links, key=lambda p: (p[0].times[0], p[0].row)), 2):
        if close(a, b):
            pairs.append((a, b))
    used = [p for pair in pairs for p in pair]
    print(
        "support",
        day,
        *tags,
        "links close reused unique recordings",
        len(links),
        len(pairs),
        len(used) - len(set(used)),
        len(set(used)),
        len({(a[0].rec, a[1].rec) for a, b in pairs}),
    )
    within = [deltas(a, a, i, i + 1) for a in links for i in range(min(5, len(a[0].times)) - 1)]
    print(
        "within intervals / above 15",
        len(within),
        sum(speed(*d) > 15 for d in within),
        "at .25 ms",
        sum(speed(*d, 0.25) > 15 for d in within),
    )
    totals = {e: Counter() for e in ERROR}
    for a, b in pairs:
        na = min(5, len(a[0].times))
        checks, delta, valid = compare(a, b, views, left, right, anchor, may)
        for i in range(na):
            late = max(delta[i, 0]) < -2 * MS
            passes = (i, 0) in valid
            entry[i + 1].update(n=1, late_both=late, clear=passes, clear_late=passes and late)
        for shift, counts in stress.items():
            counts.update(inject(a, b, views, left, right, raw, may, shift))
        for e, total in totals.items():
            scores = {ij: speed(*d, e) for ij, d in delta.items()}
            rev = {ij for ij, v in scores.items() if v == inf}
            first = {ij for ij in rev if ij[1] == 0}
            high = {ij for ij, v in scores.items() if v > 15}
            one = sum(delta[i, 0][0] >= -2 * e * MS for i in range(na))
            both = sum(min(delta[i, 0]) >= -2 * e * MS for i in range(na))
            total.update(
                n=1,
                positions=len(delta),
                clear=len(valid),
                flips=len(rev),
                starts=int((0, 0) in rev),
                entry=bool(first),
                any=bool(rev),
                safe_entry=bool(first & valid),
                safe=bool(rev & valid),
                high=bool(high),
                safe_high=bool(high & valid),
                one=one,
                both=both,
                changed=one > both,
            )
        if details:
            for (i, j), (x, y) in delta.items():
                if x * y < 0:
                    print("raw sign change", day, label(a, b), i + 1, j + 1, x / MS, y / MS)
                if x * y > 0 and speed(x, y, 0.25) > 15:
                    print(
                        "tight bound",
                        day,
                        label(a, b),
                        i + 1,
                        j + 1,
                        speed(x, y, 0.25),
                        "critical ms",
                        critical_error(x, y),
                    )
            print("pair", day, a[0].rec, a[1].rec, label(a, b), "tested", len(delta), len(valid))
            for (i, j), (x, y) in delta.items():
                mask = "".join(str(int(v)) for v in checks[a, i] + checks[b, j])
                print(
                    "test",
                    day,
                    a[0].rec,
                    a[1].rec,
                    label(a, b),
                    i + 1,
                    j + 1,
                    x,
                    y,
                    mask,
                    f"{speed(x, y):.3f}",
                )
    return totals, set(used)


def run(table, details, test_shifts=False):
    shifts = (-50, -20, -10, -5, 5, 10, 20, 50) if test_shifts else ()
    entry = defaultdict(Counter)
    stress = {ms: Counter() for ms in shifts}
    results = {}
    may_used = set()
    for day, groups in sorted(table.items()):
        print(
            "input",
            day,
            "series marked clicks",
            sum(map(len, groups.values())),
            sum(len(c.times) for rows in groups.values() for c in rows),
        )
        results[day] = {e: Counter() for e in ERROR}
        for tags in combinations(sorted(groups), 2):
            rows, used = measure(day, tags, [groups[tag] for tag in tags], details, stress, entry)
            if day == MAY:
                may_used.update(used)
            for e in ERROR:
                results[day][e].update(rows[e])
    for day, items in results.items():
        print("date", day, dict(items[1]))
    for error in ERROR:
        total = Counter()
        for block in results.values():
            total.update(block[error])
        print("error", error, dict(total))
        if error == 1:
            for d, block in results.items():
                print("omit", d, *(total[k] - block[1][k] for k in ("n", "safe", "safe_high")))
    for k, counts in sorted(entry.items()):
        print("position vs B start", k, dict(counts))
    for ms, counts in stress.items():
        print("shift ms", ms, dict(counts))
    return may_used


def audio(root, used):
    """Check local energy at all annotated times and 30 ms later in the same recording."""
    import subprocess

    import numpy as np
    from scipy.signal import butter, sosfiltfilt

    sos = butter(4, (3000, 20000), btype="bandpass", fs=60000, output="sos")
    hashes = dict(inputs(root / "S04", "sensor-shape.sha256"))
    by_file = defaultdict(list)
    for link in used:
        for c in link:
            by_file[c.rec].append(c)
    for rec, rows in sorted(by_file.items()):
        path = root / "S04" / (rec + ".flac")
        verify(path, hashes[path])
        data = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-i",
                str(path),
                "-map",
                "0:a:0",
                "-f",
                "f64le",
                "-acodec",
                "pcm_f64le",
                "-",
            ]
        )
        samples = np.abs(sosfiltfilt(sos, np.frombuffer(data, dtype="<f8")))

        def ratio(t):
            if t < 1200 or t + 1200 >= len(samples):
                raise ValueError("No full background window")
            background = np.r_[samples[t - 1200 : t - 299], samples[t + 300 : t + 1201]]
            return np.max(samples[t - 60 : t + 61]) / np.median(background)

        for c in sorted(rows, key=lambda c: c.row):
            for shift in (0, 30):
                ratios = [ratio(t // SAMPLE + shift * 60) for t in c.times]
                print(
                    "audio",
                    rec,
                    c.row,
                    "shift ms",
                    shift,
                    "hits",
                    sum(r >= 8 for r in ratios),
                    "/",
                    len(ratios),
                    "min median max",
                    *(round(float(x), 2) for x in (min(ratios), median(ratios), max(ratios))),
                )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", action="store_true")
    p.add_argument("--audio", action="store_true")
    p.add_argument("--stress", action="store_true")
    args = p.parse_args()
    used = run(load(args.root), args.details, args.stress)
    if args.audio:
        audio(args.root, used)
