"""T-3348. Run on the pinned S429C file outside the checkout. See plan.md."""

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

US = 1_000_000
MIN = 60 * US
DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Suffixes in order of offsets. T-1229 / T-429 / T-996, click clocks.
CLOCK = {
    "sw02_254": ("abc", [40164, 37731, 38055]),
    "sw14_119": ("ab", [0, 1870.17]),
    "sw15_061": ("bc", [0, 3833.84]),
    "sw15_078": ("ab", [0, 1224.22]),
    "sw15_090": ("ab", [0, 1449.72]),
    "sw15_091": ("ab", [0, 2011.47]),
    "sw18_140": ("ab", [0, 2093.46]),
    "sw21_215": ("ab", [0, 13570.05]),
}
LIMITS = {  # T-1632, seconds on tag
    "119a": (697, 33363), "119b": (0, 31572), "061b": (0, 26738), "061c": (0, 21743),
    "078a": (0, 35538), "078b": (642, 18930), "090a": (0, 36851), "090b": (0, 32423),
    "091a": (0, 31504), "091b": (5373, 29500),
}


@dataclass
class Run:
    t: np.ndarray
    z: np.ndarray
    earlier: tuple


def read(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DIGEST:
            raise ValueError("Need clall.txt at the revision in plan.md")
    offsets = {prefix + s: round(v * US) for prefix, (suffixes, values) in CLOCK.items()
               for s, v in zip(suffixes, values, strict=True)}
    wanted = {f'"{tag}"'.encode(): tag for tag in offsets}
    raw, trimmed = Counter(), defaultdict(dict)
    with open(path, "rb") as f:
        next(f)
        for line in f:
            _, time, name, depth = line.split()
            tag = wanted.get(name)
            if not tag:
                continue
            raw[tag] += 1
            local = round(float(time) * US)
            lo, hi = LIMITS.get(tag[-4:], (-np.inf, np.inf))
            common = local + offsets[tag]
            if lo * US <= local <= hi * US and (tag[:8] != "sw02_254" or common >= 55200 * US):
                trimmed[tag].setdefault(common, float(depth) if depth != b"NA" else np.nan)

    tags = {}
    print("tag input kept runs")
    for tag in offsets:
        series = trimmed[tag]
        t = np.array(sorted(series))
        z = np.array([series[k] for k in t])
        splits = np.flatnonzero(np.diff(t) >= 480 * US) + 1
        runs, past = [], []
        for x, y in zip(np.split(t, splits), np.split(z, splits), strict=True):
            prior = (np.mean(past), 0) if past else (0., 1)
            runs.append(Run(x, y, prior))
            if len(runs) > 1 and len(x) >= 302:
                past.append((x[-1] - x[0]) / US)
        tags[tag] = runs
        print(tag, raw[tag], len(t), len(runs))
    return tags


def depths(run, at):
    k = run.t.searchsorted(at, side="right") - 1
    if np.any(k < 0) or np.any(at - run.t[k] > 30 * US) or not np.isfinite(run.z[k]).all():
        return None
    return run.z[k]


def history(run, r, b=False):
    """None and the first exclusion, or the model columns and ascent guard."""
    n = run.t.searchsorted(r)
    age = r - run.t[0]
    if n < 302 or not 600 * US <= age <= 3605 * US or r - run.t[n-1] > 15 * US:
        return None, "activity"
    mark = r - 20 * US
    d = depths(run, mark - MIN * np.arange(6))
    if d is None or d[0] < 200:
        return None, "pressure"
    z = run.z[:run.t.searchsorted(mark, side="right")]
    peak = np.max(z[np.isfinite(z)])
    if b and (d[0] < .8 * peak or d[2] - d[0] >= 50):
        return None, "climbing"
    logs = []
    cuts = run.t.searchsorted(r + MIN * np.arange(-4, 1))
    for i, j in zip(cuts, cuts[1:]):
        dt = np.diff(run.t[i:j])
        ordinary = dt[(dt >= 250_000) & (dt <= 2_500_000)]
        if len(ordinary) < 10:
            return None, "pace"
        logs.append(np.log(np.median(ordinary) / US))
    m = age / MIN
    x = [m, *(max(0., m-k) for k in range(10, 61, 10)), d[0], peak, d[0] / peak,
         *(d[1:] - d[0]), *run.earlier, *logs]
    return x, bool((np.diff(d) < 20).all())


def copy(a, b, t, shift, width):
    """Search all possible matching train starts, indexing by the first interval."""
    r = t - 90 * US
    aa = a.t[slice(*a.t.searchsorted([r - 4 * MIN - shift, r - shift]))] + shift
    bb = b.t[slice(*b.t.searchsorted([r - 4 * MIN - width, t]))]
    if min(len(aa), len(bb)) < 5:
        return False
    u, v = (np.lib.stride_tricks.sliding_window_view(np.diff(x), 4) for x in (aa, bb))
    valid = ((u >= 250_000) & (u <= 2_500_000)).all(axis=1)
    order = np.argsort(v[:, 0])
    first = v[order, 0]
    lo = first.searchsorted(u[:, 0] - 2000)
    hi = first.searchsorted(u[:, 0] + 2001)
    counts = (hi-lo) * valid
    # Expand the matching ranges [lo, hi) for A's candidate first intervals.
    i = np.repeat(np.arange(len(u)), counts)
    j = order[lo[i] + np.arange(len(i)) - (counts.cumsum() - counts)[i]]
    near = np.abs(bb[j] - aa[i]) <= width
    return bool((np.abs(u[i[near]] - v[j[near]]) <= 2000).all(axis=1).any())


@dataclass
class Row:
    issue: tuple
    tag_a: str
    run_a: int
    own: list
    partner: list
    recent: float
    displaced: float
    y: int
    steady: bool
    wide_copy: bool

    @property
    def block(self):
        return self.issue[0][:8].replace("sw15_091", "sw15_090")


def select(tags, shift_sign=0):
    rows, count = [], Counter()
    for prefix, (suffixes, _) in CLOCK.items():
        shift = shift_sign * (60 if prefix == "sw02_254" else 3) * US
        for bs, sender in permutations(suffixes, 2):
            btag, atag = prefix + bs, prefix + sender
            a_runs, b_runs = tags[atag], tags[btag]
            starts = np.array([run.t[0] for run in a_runs])
            for k, b in enumerate(b_runs[1:], 2):
                for minute in range(10, 61):
                    tick = b.t[0] + minute * MIN
                    if tick > b.t[-1]:
                        break
                    t = b.t[b.t.searchsorted(tick)]
                    if t > tick + 5 * US:
                        count["no_trigger"] += 1
                        continue
                    own, steady = history(b, t, b=True)
                    if own is None:
                        count["B_" + steady] += 1
                        continue
                    r = t - 90 * US - shift
                    j = starts.searchsorted(r) - 1
                    if j < 1:
                        count["A_unbracketed"] += 1
                        continue
                    a = a_runs[j]
                    other, reason = history(a, r)
                    if other is None:
                        count["A_" + reason] += 1
                        continue
                    at_cue = depths(b, t - 110 * US)
                    # Column 7 is d(0), the first depth after the seven age terms.
                    if at_cue is None or abs(other[7] - at_cue) < 25:
                        count["separation"] += 1
                        continue
                    if copy(a, b, t, shift, 2_500_000):
                        count["copy"] += 1
                        continue
                    recent = other[-2] - other[-1]
                    if b_runs[-1].t[-1] < t + 1080 * US:
                        count["short+" if recent > 0 else "short-"] += 1
                        continue
                    count["kept+" if recent > 0 else "kept-"] += 1
                    rows.append(Row((btag, k, minute), atag, j+1, own,
                                    [*other[:-4], np.mean(other[-4:])], recent,
                                    other[-4] - other[-3], int(b.t[-1] <= t + 600 * US),
                                    steady, shift_sign == 0 and copy(a, b, t, 0, 65 * US)))
    print("selection", shift_sign, sum(count.values()), *[f"{k}={v}" for k, v in sorted(count.items())])
    return rows

def fit(x, y, w, train):
    """Weighted logistic ridge. Estimate standardization on the training blocks."""
    z, weights, labels = x[train], w[train], y[train]
    if len(np.unique(labels)) != 2:
        raise ValueError("unsupported training fold")
    mean = np.average(z, axis=0, weights=weights)
    sd = np.sqrt(np.average((z-mean)**2, axis=0, weights=weights))
    design = np.column_stack([np.ones(len(x)), (x-mean) / np.maximum(sd, 1e-9)])
    z = design[train]
    coef = np.zeros(z.shape[1])
    penalty = np.diag([0.] + [.1] * (len(coef)-1))
    for _ in range(60):
        p = 1 / (1 + np.exp(-z @ coef))
        gradient = z.T @ (weights * (p-labels)) + penalty @ coef
        if np.max(np.abs(gradient)) < 1e-11:
            break
        hessian = (z.T * (weights * p * (1-p))) @ z + penalty
        coef -= np.linalg.solve(hessian, gradient)
    else:
        raise ArithmeticError("fit did not converge")
    return 1 / (1 + np.exp(-design[~train] @ coef)), coef[-1]


def gain(losses):
    return 100 * (1 - losses[..., 2] / losses[..., 1])


def weights(rows):
    """One vote per block, then issue, splitting duplicated issues over A tags."""
    copies = Counter(r.issue for r in rows)
    sizes = Counter(key[0][:8].replace("sw15_091", "sw15_090") for key in copies)
    return np.array([1 / (copies[r.issue] * sizes[r.block]) for r in rows])


def forecasts(rows, simple=False, replace=None):
    group = np.array([r.block for r in rows])
    blocks = np.unique(group)
    if len(blocks) < 2:
        raise ValueError("unsupported panel")
    y = np.array([r.y for r in rows])
    w = weights(rows)
    own = np.array([r.own for r in rows])
    rival = own if simple else np.column_stack([own, np.array([r.partner for r in rows])])
    models = [own, rival, np.column_stack([rival, [r.recent for r in rows]]),
              np.column_stack([rival, [r.displaced for r in rows]])]
    forecast, slopes = np.empty((len(y), 4)), []
    for block in blocks:
        hold = group == block
        for j, x in enumerate(models):
            if j == 2 and replace is not None:
                # Only test rows receive the changed cue. All fits and scales stay fixed.
                x = x.copy()
                x[hold, -1] = replace[hold]
            forecast[hold, j], slope = fit(x, y, w, ~hold)
            if j == 2:
                slopes.append(slope)
    return forecast, slopes


def score(label, rows, archive=None):
    group = np.array([r.block for r in rows])
    date = np.array([r.issue[0][:8] for r in rows])
    blocks = np.unique(group)
    y = np.array([r.y for r in rows])
    copies = {r.issue for r in rows}
    w = weights(rows)
    forecast, slopes = forecasts(rows)
    errors = (forecast - y[:, None])**2
    misses = (forecast >= .5) != y[:, None]

    def losses(mask):
        return np.average(errors[mask], weights=w[mask], axis=0)

    table = np.array([losses(group == g) for g in blocks])
    avg = table.mean(axis=0)
    n_runs = len({issue[:2] for issue in copies})

    def fmt(v):
        return " ".join(f"{x:.6f}" for x in v)

    print(label, len(blocks), n_runs, len(copies), len(rows), y.sum(), fmt(avg),
          f"{gain(avg):+.4f}", sum(s > 0 for s in slopes))

    if archive is None:
        return
    print("dates: pairs issues runs positive losses gain%")
    for d in CLOCK:
        mask = date == d
        keys = {r.issue for r in rows if r.issue[0].startswith(d)}
        if keys:
            v = losses(mask)
            print(d, mask.sum(), len(keys), len({k[:2] for k in keys}), y[mask].sum(),
                  fmt(v), f"{gain(v):+.4f}")
        else:
            print(d, "no issues")
    print("blocks: losses gain% recent_slope")
    for g, v, s in zip(blocks, table, slopes):
        print(g, fmt(v), f"{gain(v):+.4f} {s:+.6f}")
    draws = np.random.default_rng(20261226).integers(len(table), size=(10000, len(table)))
    print("gain interval %", fmt(np.percentile(gain(table[draws].mean(axis=1)), [2.5, 97.5])))
    print("misses", *misses.sum(axis=0))
    print("new misses / rescues", np.sum(misses[:, 2] & ~misses[:, 1]),
          np.sum(~misses[:, 2] & misses[:, 1]))
    i = int(np.argmax(errors[:, 2] - errors[:, 1]))
    r = rows[i]
    print("largest deterioration", *r.issue, r.tag_a, r.run_a, r.y, fmt(forecast[i]))
    print("distinct positive issues / B runs", len({r.issue for r in rows if r.y}),
          len({r.issue[:2] for r in rows if r.y}))
    with open(archive, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f)
        names = ["own", "rival", "recent", "displaced"]
        out.writerow(["B", "run_B", "minute", "A", "run_A", "held", "weight", "cue", "old",
                      "steady", "wide_copy", "end", *names, *("miss_" + s for s in names)])
        for r, wi, p, miss in zip(rows, w, forecast, misses, strict=True):
            out.writerow([*r.issue, r.tag_a, r.run_a, r.block, wi, r.recent, r.displaced,
                          int(r.steady), int(r.wide_copy), r.y, *p, *miss.astype(int)])


def diagnostics(rows, panels):
    """Post-score contrasts from diagnostics.md. Keep the decision fixed."""
    print("diagnostics: runs issues pairs losses_own rival recent displaced gain% misses new rescued")

    def summarize(label, cases, p):
        y = np.array([r.y for r in cases])[:, None]
        v = np.average((p - y)**2, weights=weights(cases), axis=0)
        miss = (p >= .5) != y
        print(label, len({r.issue[:2] for r in cases}), len({r.issue for r in cases}), len(cases),
              *(f"{x:.6f}" for x in v), f"{gain(v):+.4f}", *miss.sum(axis=0),
              np.sum(miss[:, 2] & ~miss[:, 1]), np.sum(~miss[:, 2] & miss[:, 1]))

    summarize("own-as-rival", rows, forecasts(rows, simple=True)[0])
    stable = [r.steady for r in rows]
    summarize("steady-no-refit", [r for r in rows if r.steady], forecasts(rows)[0][stable])

    by_clock = {name: {(r.issue, r.tag_a): r for r in panel} for name, panel in panels.items()}
    common = sorted(set.intersection(*(set(v) for v in by_clock.values())))
    nominal = [by_clock["nominal"][k] for k in common]
    before = np.array([r.recent for r in nominal])
    def split(name, p):
        y = np.array([r.y for r in nominal])[:, None]
        gulf = np.array([r.block == "sw02_254" for r in nominal])
        w = weights(nominal)
        for label, subset in [("Gulf", gulf), ("elsewhere", ~gulf)]:
            v = np.average((p[subset] - y[subset])**2, weights=w[subset], axis=0)
            print("fixed", name, label, subset.sum(), f"{v[1]:.6f} {v[2]:.6f} {gain(v):+.4f}")

    split("nominal", forecasts(nominal)[0])
    for name, by_id in by_clock.items():
        aligned = [by_id[k] for k in common]
        if any(a.y != b.y for a, b in zip(aligned, nominal)):
            raise ValueError("outcome changed with A's clock")
        summarize("common-" + name, aligned, forecasts(aligned)[0])
        if name != "nominal":
            moved = np.array([r.recent for r in aligned])
            print("changed / became positive / lost positive", np.sum(moved != before),
                  np.sum((before <= 0) & (moved > 0)), np.sum((before > 0) & (moved <= 0)))
            fixed = forecasts(nominal, replace=moved)[0]
            summarize("cue-only-" + name, nominal, fixed)
            split(name, fixed)


def test():
    # Adding an event on the boundary, or mutating everything later, leaves histories intact.
    r = 20 * MIN
    t = np.arange(0, r + 100 * US, 500_000)
    train = Run(t, np.full(len(t), 500.), (0, 1))
    truncated = Run(t[t < r], train.z[t < r], train.earlier)
    altered = Run(np.r_[truncated.t, r, r+1], np.r_[truncated.z, 0., 900.], train.earlier)
    if not (history(train, r) == history(truncated, r) == history(altered, r)
            and history(train, r)[0] is not None):
        raise AssertionError("history leak")
    if not copy(train, train, r, 0, 2_500_000):
        raise AssertionError("failed to detect copied train")
    separate = Run(t[::2], train.z[::2], train.earlier)
    if copy(train, separate, r, 0, 65 * US):
        raise AssertionError("unequal intervals called copies")


def main(path, archive):
    target = Path(archive).resolve()
    if target.is_relative_to(Path(__file__).resolve().parents[2]) or target == Path(path).resolve():
        raise ValueError("Choose a separate output outside the checkout")
    test()
    tags = read(path)
    print("panel: blocks B_runs B_issues pairs positive loss_own rival recent displaced gain% positive_slopes")
    rows = select(tags)
    score("nominal", rows, target)
    for g in sorted({r.block for r in rows}):
        score("drop-" + g, [r for r in rows if r.block != g])
    score("steady", [r for r in rows if r.steady])
    score("wide", [r for r in rows if not r.wide_copy])
    panels = {"nominal": rows}

    def keys(seq):
        return {(r.issue, r.tag_a) for r in seq}

    for sign, name in [(-1, "earlier"), (1, "later")]:
        other = select(tags, sign)
        print("lost / added / common", len(keys(rows) - keys(other)), len(keys(other) - keys(rows)),
              len(keys(rows) & keys(other)))
        score(name, other)
        panels[name] = other
    diagnostics(rows, panels)


if __name__ == "__main__":
    main(*sys.argv[1:])
