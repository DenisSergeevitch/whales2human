"""T-772. Compare first-click and systematic records in S120 without fitting offsets."""

import argparse
from collections import defaultdict
import hashlib
from pathlib import Path

import numpy as np
import openpyxl

SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
FIRST, SYS = "1st clicks", "systematic recordings"
Q = np.arange(1, 20) / 20


def load():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if hashlib.sha256(args.workbook.read_bytes()).hexdigest() != SHA:
        parser.error("Expected the pinned S120 workbook")
    data = defaultdict(list)
    book = openpyxl.load_workbook(args.workbook, read_only=True, data_only=True)
    for sheet in book:
        for year, kind, day, name, *values in sheet.iter_rows(min_row=2, values_only=True):
            assert kind in (FIRST, SYS) and day.year == year
            data[sheet.title, day.date().isoformat(), kind, name].append(
                [np.nan if v in (None, "NA") else float(v) for v in values])
    book.close()
    print("rows, groups, literal names", sum(map(len, data.values())), len(data),
          len({k[-1] for k in data}))
    return data, args.details


def unique(rows):
    """Return time, phase, cepstrum, autocorrelation in time order."""
    x = np.asarray(rows, float)
    x = x[np.isfinite(x[:, 0])]
    _, ix, counts = np.unique(x[:, 0], return_index=True, return_counts=True)
    return x[ix[counts == 1]]


def in_range(x):
    return (x[:, 1] >= 1.5) & (x[:, 1] <= 4.5)


def fmt(values):
    return " ".join(f"{v:.7f}" for v in values)


SHIFTS = (-5, -2, -1, 1, 2, 5)


def tolerant(a, b):
    """Unique both ways at 1 ms. Count ambiguous query times separately."""
    def bounds(x, y):
        lo = np.searchsorted(y, x - .00100000001)
        hi = np.searchsorted(y, x + .00100000001, side="right")
        return lo, hi - lo
    ix, deg = bounds(a, b)
    rev = bounds(b, a)[1]
    clear = (rev[ix[deg == 1]] == 1).sum()
    return clear, (deg > 0).sum() - clear


def iqr(p):
    q = np.quantile(p, [.25, .75], axis=-1)
    return q[1] - q[0]


def overlap(first, sys):
    _, ii, jj = np.intersect1d(first[:, 0], sys[:, 0], return_indices=True)
    u, v = first[ii, 1:], sys[jj, 1:]
    complete = np.isfinite(u).all(axis=1) & np.isfinite(v).all(axis=1)
    phase = np.isfinite(u[:, 0]) & np.isfinite(v[:, 0])
    print("exact phase tested/equal", phase.sum(), (phase & (u[:, 0] == v[:, 0])).sum())
    u, v = u[complete], v[complete]
    same = (u == v).all(axis=1).sum()
    roll = (u == np.roll(v, 1, axis=0)).all(axis=1).sum()
    print("triples complete/equal/rotated", len(u), same, roll)
    return jj, np.array([same, roll]) / len(u) if len(u) >= 5 else None


def summarize(label, values, details):
    print(label, "eligible dates", len(values))
    if not values:
        return
    x = np.array([np.mean(v, axis=0) for v in values.values()])
    if details:
        for date, row in zip(values, x):
            print(date, fmt(row))
    print("mean", fmt(x.mean(axis=0)))
    if len(x) > 1:
        omit = (x.sum(axis=0) - x) / (len(x) - 1)
        print("omit min", fmt(omit.min(axis=0)), "max", fmt(omit.max(axis=0)))


def followup(data):
    """Post-score diagnostics for cross-sheet and near-only matches."""
    from itertools import combinations
    stats = defaultdict(lambda: np.zeros(4, dtype=int))
    for (k, a), (m, b) in combinations(data.items(), 2):
        if k[0] == m[0] or k[1] != m[1]:
            continue
        _, i, j = np.intersect1d(a[:, 0], b[:, 0], return_indices=True)
        joint = (a[i, 1:] == b[j, 1:]).all(axis=1).sum()
        stats[k[-1].strip() == m[-1].strip()] += [1, int(len(i) > 0), len(i), joint]
        if len(i):
            print("cross hit", k[:3], m[:3], len(i), joint)
    for eq, result in stats.items():
        print("cross sheet, trimmed equal", eq, "pairs/with hits/hits/joint", result)
    for (s, d, kind, n), f in data.items():
        if (s, d, kind) != ("J", "2016-05-13", FIRST) or (s, d, SYS, n) not in data:
            continue
        y = data[s, d, SYS, n]
        if len(np.intersect1d(y[:, 0], f[:, 0])):
            continue
        diff = (f[:, None, 0] - y[None, :, 0]) * 1e6
        near = diff[abs(diff) <= 1000.00001]
        assert len(near) == tolerant(f[:, 0], y[:, 0])[0]
        print("near-only first minus systematic, microseconds", fmt(np.sort(near)))
        print("within 50, 100, 250, 500 us",
              *(int((abs(near) <= t+.00001).sum()) for t in (50, 100, 250, 500)))


def main():
    raw, details = load()
    data = {key: unique(rows) for key, rows in raw.items()}
    pairs = sorted((s, d, n) for s, d, k, n in data if k == FIRST and (s, d, SYS, n) in data)
    print("pairs", len(pairs), "shift order", SHIFTS)
    h1, h2, h3, h4 = (defaultdict(list) for _ in range(4))
    marks = {}
    for i, (s, d, name) in enumerate(pairs, 1):
        a, b = (s, d, FIRST, name), (s, d, SYS, name)
        first, sys = data[a], data[b]
        print("pair", i, s, d, "raw, used", len(raw[a]), len(raw[b]), len(first), len(sys))
        t, r = first[:, 0], sys[:, 0]
        idx, result = overlap(first, sys)
        mask = marks[b] = np.zeros(len(r), dtype=bool)
        mask[idx] = True
        shifts = [np.isin(t + step, r).sum() for step in SHIFTS]
        print("hits/shifted/tolerant+ambiguous", len(idx), *shifts, *tolerant(t, r))
        h1[d].append(np.array([len(idx), max(shifts), len(idx)-max(shifts),
                               tolerant(t, r)[0], *shifts]) / len(t))
        if result is not None:
            h2[d].append([*result, result[0]-result[1]])
        other = [x[:, 0] for (u, day, k, n), x in data.items()
                 if (u, day, k) == (s, d, SYS) and n != name]
        print("other files/opportunities/exact/tolerant/ambiguous", len(other),
              len(t)*len(other), sum(np.isin(t, o).sum() for o in other),
              *np.array([tolerant(t, o) for o in other], dtype=int).reshape(-1, 2).sum(axis=0))
        ok = in_range(sys)
        p, hit = sys[ok, 1], mask[ok]
        print("hit, rest in range", hit.sum(), (~hit).sum())
        if min(hit.sum(), (~hit).sum()) >= 10:
            # Rotate each selected set across every non-identity offset.
            j = np.arange(1, len(p))[:, None]
            def shifted(z):
                return iqr(p[(np.flatnonzero(z) + j) % len(p)])
            null = shifted(~hit) - shifted(hit)
            diff = iqr(p[~hit])-iqr(p[hit])
            result = [iqr(p[hit]), iqr(p[~hit]), diff, null.mean(), diff-null.mean()]
            h3[d].append(result)
            print("spread", fmt(result), "shifts >= actual", (null >= diff).sum(), len(null))

    for s, d in sorted({(u, day) for u, day, _ in pairs}):
        ref, base, drop, shift = [], [], [], []
        for key, x in data.items():
            u, day, kind, name = key
            if (u, day) != (s, d):
                continue
            ok = in_range(x)
            p = x[ok, 1]
            if kind == FIRST:
                ref.extend(p)
                continue
            hit = marks.get(key, np.zeros(len(x), dtype=bool))[ok]
            base.extend(p)
            drop.extend(p[~hit])
            shift.extend(p[~np.roll(hit, len(hit)//2)])
        assert len(drop) == len(shift)
        print("profile", s, d, "ref, all, kept", len(ref), len(base), len(drop))
        if min(len(ref), len(drop)) >= 20 and len(base) > len(drop):
            q = np.quantile(ref, Q)
            before, after, half = [abs(np.quantile(x, Q)-q).mean() for x in (base, drop, shift)]
            h4[d].append([before, after, half, after-half, after-before])
    summarize("H1 exact max-shift lead tolerant then six shifts", h1, details)
    summarize("H2 exact rotated lead", h2, details)
    summarize("H3 hit other reduction rotated lead", h3, details)
    summarize("H4 all removed halfway lead increase", h4, details)

    # Diagnostic outside the seven literal pairs. No normalization in H1-H4.
    for (s, d, k, name), x in data.items():
        for (u, day, kind, n), y in data.items():
            if (s != u and d == day and k == SYS and name != name.rstrip()
                    and name.rstrip() == n):
                print("different sheet, trimmed name", d, s, u, kind, len(x), len(y),
                      len(np.intersect1d(x[:, 0], y[:, 0])), *tolerant(y[:, 0], x[:, 0]))
                overlap(y, x)
    followup(data)


if __name__ == "__main__":
    main()
