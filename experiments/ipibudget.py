"""T-773. Equal-effort schedules on S120 pulse estimates. No fitted parameters."""

from itertools import permutations
from decimal import Decimal
import argparse
from collections import Counter, defaultdict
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
    parser.add_argument("--review", action="store_true",
                        help="run the post hoc spacing comparison only")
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
    return data, args.details, args.review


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


PAIR = np.triu_indices(8, 1)
TRIPLE = np.array(list(permutations(range(8), 3))).T


def returns(a, b, c):
    # Decimal arithmetic preserves both inclusive cutoffs without rounding IPIs.
    return ((abs(a - b) >= Decimal(".30")) & (abs(b - c) >= Decimal(".30")) & (abs(a - c) <= Decimal(".05"))).mean()


def disagreement(x, col):
    # Decimal based on each stored TOA avoids breaking exact ties by subtraction.
    t = [Decimal(str(v)) for v in x[:, 0]]
    idx = [i for i in range(1, len(x)) if np.isfinite(x[i, col]) and x[i, col] > 0]
    idx.sort(key=lambda i: t[i] - t[i - 1])
    n = len(idx) // 4
    if n < 16:
        return [np.nan] * 2, len(idx)
    delta = abs(x[idx, 1] - x[idx, col])
    return [delta[:n].mean(), delta[-n:].mean()], len(idx)


def metrics(x):
    p = x[:, 1]
    groups = p.reshape(16, 8)
    run = np.abs(np.diff(groups, axis=1)).mean()
    null = np.abs(groups[:, PAIR[0]] - groups[:, PAIR[1]]).mean()
    h = np.array([Decimal(str(v)) for v in p]).reshape(16, 8)
    aba = returns(h[:, :-2], h[:, 1:-1], h[:, 2:])
    other = returns(*(h[:, ix] for ix in TRIPLE))
    auto, n = disagreement(x, 3)
    ceps, m = disagreement(x, 2)
    target = np.quantile(p, Q)

    def error(samples):
        assert samples.shape == (8, 16)
        return abs(np.quantile(samples, Q, axis=1) - target[:, None]).mean()

    block = error(p.reshape(8, 16))
    grid = error(p.reshape(16, 8).T)
    pairs = error(p.reshape(8, 8, 2).transpose(1, 0, 2).reshape(8, 16))
    return np.array([run, null, aba, other, *auto, *ceps, grid, block, pairs]), n, m


def margins(x):
    a, b, c, d, e, f, g, h, i, j, k = x.T
    return np.stack((b-a, c-d, e-f, g-h, 1-i/j, k-i), axis=-1)


def panel(rows, last, details):
    dates = defaultdict(list)
    counts = Counter()
    spans = []
    for day, x in rows:
        counts["eligible files"] += 1
        y = x[-128:] if last else x[:128]
        vals, na, nc = metrics(y)
        counts.update({"auto gaps": na, "ceps gaps": nc,
                       "auto files": int(na >= 64), "ceps files": int(nc >= 64)})
        dates[day].append(vals)
        spans.append(y[-1, 0] - y[0, 0])
        if details:
            print("file", day, len(dates[day]), len(x), na, nc, fmt(vals))
    if not dates:
        return
    # Missing estimates apply only to their own H3 contrast.
    days = sorted(dates)
    v = np.vstack([np.ma.masked_invalid(dates[d]).mean(axis=0).filled(np.nan)
                   for d in days])
    print(dict(counts), "span seconds (min, median, max)", fmt(np.quantile(spans, [0, .5, 1])))
    print("dates", len(v), "by column", np.isfinite(v).sum(axis=0))
    if details:
        for day, row in zip(days, v):
            print("date", day, len(dates[day]), fmt(row), "gains", fmt(margins(row)))
    print("means", fmt(np.nanmean(v, axis=0)))
    print("H1 H2 H3 cepstrum H4-relative H4-pairs")
    print("gain", fmt(margins(np.nanmean(v, axis=0))))
    wins = margins(v)
    print("win dates", (wins > 0).sum(axis=0))
    if len(days) < 2:
        return
    omit = margins(np.array([np.nanmean(np.delete(v, i, axis=0), axis=0)
                             for i in range(len(days))]))
    print("omit min", fmt(omit.min(axis=0)), "max", fmt(omit.max(axis=0)))
    print("worst", *(days[i] for i in np.nanargmin(wins, axis=0)), fmt(np.nanmin(wins, axis=0)))
    rng = np.random.default_rng(773)
    b = rng.integers(len(days), size=(10000, len(days)))
    boot = margins(np.nanmean(v[b], axis=1))
    for q in (.025, .975):
        print("bootstrap", q, fmt(np.nanquantile(boot, q, axis=0)))


def disjoint(rows, details, audit=False):
    """Post-score check. Each of the five schedules sees the same pool."""
    rng = np.random.default_rng(77301)
    print("draw seed", 77301 if not audit else 920371)
    days = defaultdict(list)
    ix = np.arange(96)
    schedules = [ix.reshape(16, 6).T, ix.reshape(6, 16),
                 ix.reshape(8, 6, 2).transpose(1, 0, 2).reshape(6, 16)]
    for day, x, *draw in rows:
        if audit:
            perm, offsets = draw
        else:
            perm = rng.random((128, 128)).argsort(axis=1)
        target = np.quantile(x[perm[:, :32], 1], Q, axis=1)
        order = np.sort(perm[:, 32:], axis=1)
        pool = x[order, 1]
        if not audit:
            uniform = rng.random(pool.shape).argsort(axis=1)[:, :16]
        else:
            uniform = np.stack([np.searchsorted(a, b) for a, b in zip(order, perm[:, 32:48])])
        if not audit:
            offsets = rng.integers(6, size=(128, 16))
        stratified = offsets + np.arange(16) * 6
        draws = [pool[:, s] for s in schedules]
        draws.extend(np.take_along_axis(pool, s, axis=1)[:, None, :]
                     for s in (uniform, stratified))
        errors = [abs(np.quantile(y, Q, axis=2)-target[:, :, None]).mean() for y in draws]
        days[day].append(errors)
    daily = np.array([np.mean(y, axis=0) for y in days.values()])
    if details:
        for day, errs in zip(days, daily):
            print("disjoint date", day, fmt(errs))
    delta = daily[:, 1:] - daily[:, :1]
    print("disjoint grid block pairs uniform stratified", fmt(daily.mean(axis=0)))
    print("alternative minus grid", fmt(delta.mean(axis=0)), "grid wins", (delta > 0).sum(axis=0))
    omit = (delta.sum(axis=0)-delta) / (len(days)-1)
    print("disjoint omit min", fmt(omit.min(axis=0)), "max", fmt(omit.max(axis=0)))


def paired_reference(rows, details):
    """Review by @artkruglov. Score each grid and block on their shared complement."""
    ix = np.arange(128)
    grids = ix.reshape(16, 8).T
    blocks = ix.reshape(8, 16)
    refs = np.array([[np.setdiff1d(ix, np.union1d(g, b)) for b in blocks] for g in grids])
    assert refs.shape == (8, 8, 98)
    days = defaultdict(list)
    for day, x in rows:
        phase = x[:128, 1]
        target = np.quantile(phase[refs], Q, axis=-1)  # quantile, grid, block
        g = np.quantile(phase[grids], Q, axis=-1)[:, :, None]
        b = np.quantile(phase[blocks], Q, axis=-1)[:, None, :]
        days[day].append([abs(g - target).mean(), abs(b - target).mean()])
    dates = sorted(days)
    scores = np.array([np.mean(days[d], axis=0) for d in dates])
    if details:
        for d, pair in zip(dates, scores):
            print("reference98 date", d, fmt(pair))
    grid, block = scores.mean(axis=0)
    gains = scores[:, 1] - scores[:, 0]
    worst = gains.argmin()
    print("reference98 files dates", len(rows), len(dates),
          "grid block reduction", fmt([grid, block, 1 - grid/block]),
          "grid wins", (gains > 0).sum())
    print("reference98 worst", dates[worst], fmt(scores[worst]))
    if len(dates) > 1:
        left = scores.sum(axis=0) - scores
        reductions = 1 - left[:, 0]/left[:, 1]
        print("reference98 omit range", fmt([reductions.min(), reductions.max()]))


def review_spacing(pool, details):
    """Post hoc precision check after review. Batch variation measures simulation error."""
    held = np.random.default_rng(77312288)
    full = np.random.default_rng(77312289)
    batches, size = 24, 512

    def profile(y):
        z = np.sort(y, axis=-1)
        h = Q * (z.shape[-1] - 1)
        i = h.astype(int)
        return z[..., i] + (h - i) * (z[..., i+1] - z[..., i])

    def errors(g, s, ref):
        return (np.abs(g - ref[..., None, :]).mean(), np.abs(s - ref).mean())

    for panel in ("early", "late"):
        by_date = defaultdict(list)
        for day, rows in pool[SYS, panel]:
            p = rows[:128, 1]
            target = profile(p)
            native = profile(p.reshape(16, 8).T)
            reps = []
            for _ in range(batches):
                perm = held.random((size, 128)).argsort(axis=1)
                ref = profile(p[perm[:, :32]])
                other = p[np.sort(perm[:, 32:], axis=1)]
                grid = profile(other.reshape(size, 16, 6).transpose(0, 2, 1))
                idx = 6*np.arange(16) + held.integers(6, size=(size, 16))
                strat = profile(np.take_along_axis(other, idx, axis=1))
                idx8 = 8*np.arange(16) + full.integers(8, size=(size, 16))
                reps.append([errors(grid, strat, ref), errors(grid, strat, target),
                             errors(native, profile(p[idx8]), target)])
            by_date[day].append(reps)

        # Files within day, then days. Keep paired runs aligned across all files.
        days = sorted(by_date)
        a = np.stack([np.mean(by_date[d], axis=0) for d in days])
        m = len(days)
        b = np.random.default_rng(773).integers(m, size=(10000, m))
        print("review", panel, len(pool[SYS, panel]), m, "splits per file", batches*size)
        for i, label in enumerate(("held32", "full128-step6", "full128-step8")):
            grid, strat = a[:, :, i].mean(axis=(0, 1))
            diff = a[:, :, i, 1] - a[:, :, i, 0]
            se = diff.mean(axis=0).std(ddof=1) / np.sqrt(batches)
            daily = diff.mean(axis=1)
            omit = (daily.sum()-daily)/(m-1)
            ci = np.quantile(daily[b].mean(axis=1), [.025, .975])
            print(label, "grid strat gain relative MCSE", fmt(
                [grid, strat, strat-grid, 1-grid/strat, se]),
                "wins", (daily > 0).sum(), "omit range", fmt([omit.min(), omit.max()]),
                "date limits", fmt(ci))
            if details:
                for day, gain in zip(days, daily):
                    print(label, "date", day, "gain", f"{gain:.7f}")


def main():
    data, details, review = load()
    names = Counter(k[-1] for k in data)
    for trim in (False, True):
        print("drop trailing spaces for name exclusion", trim)
        pool = defaultdict(list)
        counts = defaultdict(Counter)
        audit = np.random.default_rng(920371)
        by_name = defaultdict(list)
        if trim:
            names = Counter(k[-1].rstrip() for k in data)
        for (_, day, kind, name), rows in sorted(data.items()):
            if trim and kind == FIRST:
                continue
            key = kind, "early" if day[:4] in ("2015", "2016") else "late"
            count = counts[key]
            count.update(files=1, rows=len(rows))
            if names[name.rstrip() if trim else name] > 1:
                count.update(reused=1, reused_rows=len(rows))
                continue
            x = unique(rows)
            count.update(nonunique_or_invalid=len(rows)-len(x))
            y = x[in_range(x)]
            count.update(out_of_range=len(x)-len(y))
            if len(y) < 128:
                count.update(too_short=1, short_rows=len(y))
                continue
            count.update(eligible_rows=len(y), disjoint_ends=int(len(y) >= 256))
            pool[key].append((day, y))
            by_name[key].append((name, day, y))
        if review:
            review_spacing(pool, details)
            return
        draws = defaultdict(list)
        if not trim:
            # The independent check advanced its generator in global name order.
            files = [(name, k, d, x) for k in by_name if k[0] == SYS
                     for name, d, x in by_name[k]]
            for _, k, d, x in sorted(files):
                perm = audit.random((128, 128)).argsort(axis=1)
                draws[k].append((d, x, perm, audit.integers(6, size=(128, 16))))
        print("run random ABA random auto-short long ceps-short long grid block pairs")
        for key, rows in sorted(pool.items()):
            print(*key, dict(counts[key]))
            panel(rows, False, details)
            if key[0] == SYS and not trim:
                print(*key, "last")
                panel(rows, True, details)
                disjoint(rows, details)
                disjoint(draws[key], details, audit=True)
                paired_reference(rows, details)


if __name__ == "__main__":
    main()
