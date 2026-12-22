"""T02, PR #832. An empty beat on one tag and a mark on another."""

import argparse
import csv
import hashlib
import io
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path

import numpy as np

S = 10**9
MS = 10**6
# Seconds added to each local clock. Relative differences from #429.
DOM = {
    "sw14_119": dict(a=0, b=1870.17),
    "sw15_061": dict(b=0, c=3833.84),
    "sw15_078": dict(a=0, b=1224.22, c=2466.84, d=3053.39),
    "sw15_090": dict(a=0, b=1449.72),
    "sw15_091": dict(a=0, b=2011.47),
    "sw18_140": dict(a=0, b=2093.46),
}
# #119 recording origins for 199, 182, 186. #505 for 241, #429 for 215.
AWAY = {
    "sw05_199": dict(a=0, b=5848, c=13885),
    "sw17_182": dict(a=0, b=1283),
    "sw17_186": dict(a=0, b=21907),
    "sw19_241": dict(a=0, b=4230),
    "sw21_215": dict(a=0, b=13570.05),
}
CONTROL = {"sw19_248": dict(a=0, b=6586)}  # #507, S164F, same animal
ALTERNATE = {
    "sw17_182": dict(a=0, b=1001),
    "sw17_186": dict(a=0, b=21902),
    "sw19_241": dict(a=0, b=4230.11),
}


@dataclass
class Stream:
    t: np.ndarray
    depth: np.ndarray
    row: np.ndarray


def signature(filename):
    lines = Path(__file__).with_name("missed-beat.sha256").read_text().splitlines()
    return {name: sha for sha, name in (line.split() for line in lines)}[filename]


def read(path, groups):
    pin = signature("clall.txt")
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != pin:
            raise ValueError("Wrong S429C input")
    tags = {
        f'"{d}{k}"'.encode(): d + k for d, offsets in groups.items() for k in offsets
    }
    rows = defaultdict(list)
    with path.open("rb") as f:
        next(f)
        for line in f:
            loc, sec, tag, z = line.split()
            if tag in tags:
                rows[tags[tag]].append(
                    (
                        round(float(sec) * S),
                        float(z) if z != b"NA" else np.nan,
                        int(loc[1:-1]),
                    )
                )
    result = {}
    for tag in sorted(tags.values()):
        t, z, locs = zip(*rows[tag])
        t, i = np.unique(t, return_index=True)
        result[tag] = Stream(t, np.array(z)[i], np.array(locs)[i])
        print("marks", tag, len(locs), "duplicates", len(locs) - len(i))
    return result


def rhythm(t):
    g = np.lib.stride_tricks.sliding_window_view(np.diff(t), 5)
    p = np.partition(g, 2)[:, 2]
    ok = (
        (g >= S // 4) & (g <= S * 3 // 2) & (5 * abs(g - p[:, None]) <= p[:, None])
    ).all(axis=1)
    return np.r_[np.zeros(5, dtype=np.int64), np.where(ok, p, 0)]


def shared(a, b, t):
    """Return the past-only flag through the last B mark and a retrospective ±30 s flag."""
    ia, ib = np.searchsorted(a, [t - 30 * S, t + 30 * S + 1])
    ja, jb = np.searchsorted(b, [t - 30 * S, t + 30 * S + 1])
    a, b = a[ia:ib], b[ja:jb]
    if min(len(a), len(b)) < 5:
        return False, False
    ga, gb = (np.lib.stride_tricks.sliding_window_view(np.diff(x), 4) for x in (a, b))
    # A match needs to start within 5 s and agree on each of four intervals.
    lo = a[:-4].searchsorted(b[:-4] - 5 * S)
    hi = a[:-4].searchsorted(b[:-4] + 5 * S, side="right")
    n = hi - lo
    y = np.repeat(np.arange(len(n)), n)
    x = np.repeat(lo + n - n.cumsum(), n) + np.arange(len(y))
    for k in range(4):
        ok = abs(ga[x, k] - gb[y, k]) <= 2 * MS
        x, y = x[ok], y[ok]
    return bool(np.any((a[x + 4] <= t) & (b[y + 4] <= t))), bool(len(y))


def flank(a, b, i):
    """Select from two disjoint outer pieces, with the A interior hidden."""

    def edges(k, side):
        inds = np.arange(4) * side
        ref = np.diff(b[k + inds])
        if not np.all((abs(ref) >= S // 5) & (abs(ref) <= 2 * S)):
            return []
        lo, hi = a.searchsorted([b[k] - 5 * S, b[k] + 5 * S + 1])
        j = np.arange(max(lo, -min(inds)), min(hi, len(a) - max(inds)))
        gaps = np.diff(a[j[:, None] + inds])
        good = (
            (abs(gaps - ref) <= 2 * MS) & (abs(gaps) >= S // 5) & (abs(gaps) <= 2 * S)
        ).all(1)
        return j[good]

    return [
        (left, right)
        for left in edges(i, -1)
        for right in edges(i + 1, 1)
        if left < right and abs((a[right] - a[left]) - (b[i + 1] - b[i])) <= 5 * MS
    ]


def reveal(a, left, right, p):
    if right == left + 1:
        return "empty"
    if right > left + 2:
        return "many"
    x, w = a[left + 1] - a[left], a[right] - a[left]
    for mul, name in [(2, "center"), (1, "early"), (3, "late")]:
        if 5 * abs(4 * x - mul * w) <= 4 * p:
            return name
    return "other"


def inspect_gap(a, b, period):
    """No A activity condition. Count every eligible double gap including misses."""
    t = a.t
    cand = np.flatnonzero(
        (period[:-1] > 0) & (5 * abs(np.diff(b.t) - 2 * period[:-1]) <= period[:-1])
    )
    results = {}
    for shift in (0, -120, 120):
        stats = Counter()
        hits = []
        u = t + S * shift
        for i in cand:
            if i + 4 >= len(b.t):
                stats["edge"] += 1
                continue
            pairs = flank(u, b.t, i)
            if len(pairs) != 1:
                stats["ambiguous" if pairs else "unlinked"] += 1
                continue
            left, right = pairs[0]
            label = reveal(u, left, right, period[i])
            stats[label] += 1
            hits.append((int(b.row[i]), int(a.row[left]), int(a.row[right]), label))
        results[shift] = (stats, hits)
    return results


def active(t, end):
    boundaries = t.searchsorted(end[:, None] - np.arange(31) * S, "right")
    return (np.diff(boundaries) < 0).sum(axis=1)


def previous(t, p):
    # Prefix at i includes the interval ending at i, never the interval starting at i.
    gap = np.diff(t)
    done = (p[:-1] > 0) & (5 * gap > 8 * p[:-1])
    double = done & (5 * abs(gap - 2 * p[:-1]) <= p[:-1])
    return np.r_[
        np.log(1 / 5), np.log((1 + double.cumsum()) / (5 + (done & ~double).cumsum()))
    ]


def features(t, z, i, p, end):
    g = np.diff(t[i[:, None] + np.arange(-5, 1)]) / p[:, None]
    count = t.searchsorted(end, "right") - t.searchsorted(end - 30 * S)
    speed = (z[i] - z[i - 5]) * S / (t[i] - t[i - 5])
    return np.column_stack((p / S, g, g.std(1), count, z[i], speed))


@dataclass
class Cases:
    key: np.ndarray
    y: np.ndarray
    x: np.ndarray
    mask: np.ndarray


def select(a, b, pa, pb):
    stats = Counter()
    i = np.arange(len(b.t))

    def keep(name, test):
        nonlocal i
        stats[name] = int((~test).sum())
        i = i[test]

    keep("history", pb > 0)
    keep("terminal", i < len(b.t) - 1)
    keep("early", 5 * (b.t[i + 1] - b.t[i]) > 8 * pb[i])
    keep("depthB", np.isfinite(b.depth[i] + b.depth[i - 5]))
    j = a.t.searchsorted(b.t[i], "right") - 1
    keep("priorA", (j >= 5) & (pa[j] > 0) & (2 * (b.t[i] - a.t[j]) <= 3 * pa[j]))
    j = a.t.searchsorted(b.t[i], "right") - 1
    keep("depthA", np.isfinite(a.depth[j] + a.depth[j - 5]))
    # History and copy screen stop at the last B mark, not the later issue.
    # Issue is last B + 1.6 P. Require coverage to issue minus 100 ms
    # (ceiling for the coverage endpoint, floor for observable marks).
    keep("edgeA", a.t[-1] >= b.t[i] + (8 * pb[i] + 4) // 5 - 100 * MS)
    anchor, p = b.t[i], pb[i]
    j = a.t.searchsorted(anchor, "right") - 1
    cutoff = anchor + (8 * p) // 5 - 100 * MS
    # The latest possible predictive input is the right edge of the cue.
    # Even for P = 250 ms it is available by the inclusive cutoff.
    if np.any((a.t[j] > anchor) | (anchor + (6 * p) // 5 > cutoff)):
        raise ValueError("A history or cue exceeds its information boundary")
    q = pa[j]
    age = anchor - a.t[j]

    def hit(center):
        lo = anchor + (center * p - p + 4) // 5
        hi = anchor + (center * p + p) // 5
        return a.t.searchsorted(hi, "right") > a.t.searchsorted(lo)

    # Does continuing A's pace predict any A event inside the B band?
    first = (5 * age + 4 * p + 5 * q - 1) // (5 * q)
    proj = 5 * (first * q - age) <= 6 * p
    x = np.column_stack(
        (
            features(b.t, b.depth, i, p, anchor),
            features(a.t, a.depth, j, q, anchor),
            abs(a.depth[j] - b.depth[i]),
            age / q,
            proj,
            hit(-5),
            hit(5),
            a.t.searchsorted(anchor - 10 * S + 6 * p // 5, "right")
            > a.t.searchsorted(anchor - 10 * S + (4 * p + 4) // 5),
            active(b.t, anchor),
            active(a.t, anchor),
            previous(b.t, pb)[i],
            previous(a.t, pa)[j],
        )
    )
    y = 5 * abs(b.t[i + 1] - anchor - 2 * p) <= p
    flags = np.array([shared(a.t, b.t, u) for u in anchor], bool).reshape(-1, 2)
    stats["prior_shared"] = int(flags[:, 0].sum())
    stats["kept"] = len(anchor) - stats["prior_shared"]
    assert sum(stats.values()) == len(b.t)
    return stats, Cases(b.row[i], y, x, flags)


def weights(keys):
    _, idx, count = np.unique(keys, return_inverse=True, return_counts=True)
    return 1 / count[idx]


def logit(x, y, w, v):
    """Training-only scaling, independent intercept, Newton iterations."""
    y = y.astype(float)
    center = np.average(x, weights=w, axis=0)
    sd = np.sqrt(np.average((x - center) ** 2, weights=w, axis=0))

    def design(x):
        return np.column_stack(
            (np.ones(len(x)), (x - center) / np.where(sd > 1e-10, sd, 1))
        )

    z = design(x)
    beta = np.zeros(z.shape[1])
    reg = np.r_[0.0, np.full(x.shape[1], 10.0)]
    for _ in range(80):
        p = 1 / (1 + np.exp(-(z @ beta)))
        grad = z.T @ (w * (p - y)) + reg * beta
        hess = z.T @ ((w * p * (1 - p))[:, None] * z) + np.diag(reg)
        delta = np.linalg.solve(hess, grad)
        beta -= delta
        if np.max(abs(delta)) < 1e-10:
            return design(v) @ beta, beta[-1]
    raise ArithmeticError("logistic fit did not converge")


def combine(parts):
    return Cases(
        *(
            np.concatenate([getattr(c, name) for c in parts])
            for name in ("key", "y", "x", "mask")
        )
    )


# x has B history 0:10, A history 10:20, relative depth and phase
# 20:24, current and stale cues 24:26, occupied bins 26:28, log odds
# from earlier delays on B then A 28:30. The five fits share rows.
MODELS = [[], list(range(10)), list(range(24)), [*range(24), 25], list(range(25))]


def score(train, test, screen, version):
    """0 raw, 1 occupied, 2 occupied with past B odds, 3 simple controls."""

    def evaluate(c):
        m = ~c.mask[:, screen] if screen is not None else np.ones(len(c.key), bool)
        x = c.x[m]
        if version:
            x[:, [7, 17]] = x[:, [26, 27]]
        return c.key[m], c.y[m].astype(float), x

    k, y, x = evaluate(train)
    key, actual, v = evaluate(test)
    w = weights(k)
    coeff = []
    predictions = []
    specs = (
        MODELS
        if version != 3
        else [None, [28], [*range(10), 29], [*range(8), 28], [*range(10), 28]]
    )
    for cols in specs:
        if cols is None:
            predictions.append(v[:, 28])
            continue
        if version == 2 and cols:
            cols = [28] + cols
        logits, beta = logit(x[:, cols], y, w, v[:, cols])
        predictions.append(logits)
        coeff.append(beta)
    raw = np.array(predictions).T
    loss = np.logaddexp(0, raw) - actual[:, None] * raw
    hits = v[:, 24] > 0
    summary = [
        len(key),
        len(set(key)),
        len(set(key[actual > 0])),
        len(set(key[hits])),
        len(set(key[~hits])),
        len(set(key[hits & (actual > 0)])),
    ]
    if not len(key):
        return summary, np.full(len(MODELS), np.nan), coeff[-1], np.empty((0, 9))
    detail = np.column_stack((key, actual, v[:, 24:26], raw))
    return summary, np.average(loss, axis=0, weights=weights(key)), coeff[-1], detail


def report(groups, screen, name, save=None, version=0):
    print(
        "model",
        name,
        "directed targets double hit nohit hit_double | constant B both stale cue | standardized cue slope"
        if version != 3
        else "direct fitted partner_history no_motion full_B | standardized B history slope",
    )
    scores = defaultdict(list)
    for d, case in groups.items():
        train = combine([groups[day] for day in DOM if day != d])
        nums, loss, slope, detail = score(train, case, screen, version)
        print(d, *nums, *(f"{x:.8f}" for x in loss), f"{slope:.7f}")
        if save is not None:
            np.savetxt(save / f"{d}-{name}.txt", detail, fmt="%.15g")
        if nums[0]:
            panel = "develop" if d in DOM else ("control" if d in CONTROL else "away")
            scores[panel].append(loss)
    for panel, values in scores.items():
        losses = np.array(values)
        print(name, panel, "mean", *(f"{x:.8f}" for x in losses.mean(0)))
        if len(values) > 1 and version != 3:
            gain = losses[:, 2] - losses[:, -1]
            loo = (gain.sum() - gain) / (len(values) - 1)
            tail = sum(
                np.dot(gain, s) >= gain.sum() - 1e-13
                for s in product((-1, 1), repeat=len(gain))
            )
            print(
                "gain %.8f wins %d range %.8f %.8f tail %d/%d"
                % (gain.mean(), sum(gain > 0), min(loo), max(loo), tail, 2 ** len(gain))
            )


def make(data, groups, travel=0, save=None, inspect=True):
    periods = {k: rhythm(v.t) for k, v in data.items()}
    samples = {}
    for d, origins in groups.items():
        parts = []
        totals = Counter()
        flanks = defaultdict(Counter)
        labels = defaultdict(list)
        pair_details = []
        unique_links = set()
        for left, right in combinations(origins, 2):
            for x, y in [(left, right), (right, left)]:
                a, b = data[d + x], data[d + y]
                offset = round((origins[x] - origins[y] + travel) * S)
                a = Stream(a.t + offset, a.depth, a.row)
                count, c = select(a, b, periods[d + x], periods[d + y])
                parts.append(c)
                totals.update(count)
                if inspect:
                    finds = inspect_gap(a, b, periods[d + y])
                    for shift, (stats, hits) in finds.items():
                        flanks[shift].update(stats)
                        for key, before, after, code in hits:
                            pair_details.append(
                                f"{key} {x}{y} {shift} {before} {after} {code}"
                            )
                            if not shift:
                                labels[key].append(code)
                                unique_links.add(
                                    tuple(sorted((key, before)))
                                    if code == "empty"
                                    else (key, before, code)
                                )
        samples[d] = combine(parts)
        print(d, dict(totals))
        if inspect:
            print(
                "flanks",
                d,
                *(f"{s} {dict(v)}" for s, v in flanks.items()),
                "targets",
                len(labels),
                "all_center",
                sum(set(q) == {"center"} for q in labels.values()),
                "unique",
                len(unique_links),
                "multiple",
                sum(len(q) > 1 for q in labels.values()),
            )
            if save is not None:
                (save / f"{d}-links.txt").write_text(
                    "".join(x + "\n" for x in pair_details)
                )
                c = samples[d]
                np.savetxt(
                    save / f"{d}-all.txt",
                    np.column_stack((c.key, c.y, c.mask, c.x)),
                    fmt="%.15g",
                )
    return samples


def check_depth(data, path):
    pin = signature("buzz.zip")
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError("Wrong S101B input")

    def error(tag, shift):
        v = data[tag]
        lo, hi = v.t.searchsorted([start + shift, end + shift])
        if hi <= lo:
            return np.nan
        return abs(v.depth[lo:hi].mean() - depth)

    rows = defaultdict(list)
    swap = defaultdict(list)
    with zipfile.ZipFile(path) as f, f.open("IsojunnoMiller_2018_btab.csv") as fh:
        for row in csv.DictReader(io.TextIOWrapper(fh, newline="")):
            tag = row["ind"]
            if tag not in data or tag[:4] not in ("sw17", "sw05"):
                continue
            start = round(S * float(row["sfromtot"]))
            end = start + round(S * float(row["duration"]))
            depth = float(row["depth_mean"].replace("NA", "nan"))
            errors = [error(tag, shift * S) for shift in (0, -60, 60)]
            rows[tag].append(errors)
            for k, offset in AWAY[tag[:-1]].items():
                if k != tag[-1]:
                    move = AWAY[tag[:-1]][tag[-1]] - offset
                    swap[tag].append([errors[0], error(tag[:-1] + k, move * S)])
    for items, name in [(rows, "depth"), (swap, "swap")]:
        for tag in sorted(items):
            m = np.array(items[tag])
            ok = m[np.isfinite(m).all(axis=1)]
            print(
                name,
                tag,
                len(m),
                len(ok),
                *(np.round(np.median(ok, axis=0), 4) if len(ok) else []),
            )


def outside(path):
    pin = signature("ListOfTagsUsed.txt")
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError("Wrong S429C tag list")
    dates = {}
    with path.open() as f:
        rows = csv.reader(f, delimiter=" ")
        next(rows)
        for _, tag, area, *_ in sorted(rows, key=lambda r: r[1]):
            if area in ("GoM", "Delaware", "Kaikoura", "Mediterranean"):
                dates.setdefault(tag[:8], (tag, area))
    return dict(dates.values())


def validate(samples, data, areas, save):
    """Freeze the B-only fits from the paired development sample."""
    c = combine([samples[d] for d in DOM])
    m = ~c.mask[:, 0]
    x = c.x[m][:, [*range(10), 26, 28]]
    w = weights(c.key[m])
    spec = [
        [],
        list(range(10)),
        [*range(7), 10, 8, 9],
        [*range(7), 10, 8, 9, 11],
        None,
        [*range(7), 10],
        [*range(7), 10, 11],
    ]
    results = defaultdict(list)
    print(
        "single region tag marks stable overdue depth_excluded scored doubles | constant raw occupied previous direct rhythm rhythm+previous"
    )
    for tag, area in areas.items():
        b = data[tag]
        p = rhythm(b.t)
        delay = (p[:-1] > 0) & (np.diff(b.t) * 5 > 8 * p[:-1])
        i = np.flatnonzero(delay)
        i = i[np.isfinite(b.depth[i] + b.depth[i - 5])]
        y = (5 * abs(b.t[i + 1] - b.t[i] - 2 * p[i]) <= p[i]).astype(float)
        v = np.column_stack(
            (
                features(b.t, b.depth, i, p[i], b.t[i]),
                active(b.t, b.t[i]),
                previous(b.t, p)[i],
            )
        )
        pred = np.array(
            [
                v[:, 11]
                if cols is None
                else logit(x[:, cols], c.y[m], w, v[:, cols])[0]
                for cols in spec
            ]
        ).T
        err = np.logaddexp(0, pred) - y[:, None] * pred
        early = np.r_[0, delay.cumsum()][i] < 20
        if save is not None:
            np.savetxt(
                save / f"{tag}-single.txt",
                np.column_stack((b.row[i], y, early, pred)),
                fmt="%.15g",
            )
        print(
            "single",
            area,
            tag,
            len(b.t),
            sum(p > 0),
            sum(delay),
            sum(delay) - len(i),
            len(i),
            int(sum(y)),
            *(f"{e:.8f}" for e in err.mean(0)) if len(i) else [],
        )
        for name, subset in (
            ("all", err),
            ("early", err[early]),
            ("late", err[~early]),
        ):
            if len(subset):
                results[name, area].append((len(subset), subset.mean(0)))
    for name in ("all", "early", "late"):
        regions = []
        for area in sorted(set(areas.values())):
            r = results[name, area]
            if not r:
                continue
            n, dev = zip(*r)
            loss = np.array(dev)
            print(
                "area",
                name,
                area,
                len(n),
                sum(n),
                "wins",
                sum(loss[:, -1] < loss[:, -2]),
                *(f"{e:.8f}" for e in loss.mean(0)),
            )
            regions.append(loss.mean(0))
        if len(regions) > 1:
            val = np.array(regions)
            gain = val[:, -2] - val[:, -1]
            print(
                "global",
                name,
                *(f"{e:.8f}" for e in val.mean(0)),
                "gain",
                round(gain.mean(), 8),
                "omit",
                np.round((gain.sum() - gain) / (len(gain) - 1), 8),
            )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    p.add_argument("--list", type=Path)
    p.add_argument("--buzz", type=Path)
    p.add_argument("--development", action="store_true")
    p.add_argument(
        "--details", type=Path, help="private directory outside the repository"
    )
    args = p.parse_args()
    groups = DOM if args.development else DOM | AWAY | CONTROL
    if args.details:
        if args.details.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
            p.error("Use a private folder outside the repository for row outputs")
        args.details.mkdir(parents=True, exist_ok=True)
    areas = outside(args.list) if args.list and not args.development else {}
    data = read(args.path, groups | {tag[:8]: tag[8:] for tag in areas})
    samples = make(data, groups, save=args.details)
    report(samples, 0, "primary", args.details)
    report(samples, None, "inclusive")
    report(samples, 1, "strict")
    report(samples, 0, "occupied", args.details, 1)
    report(samples, 0, "previous", args.details, 2)
    report(samples, 0, "controls", args.details, 3)
    if not args.development:
        if areas:
            validate(samples, data, areas, args.details)
        if args.buzz:
            check_depth(data, args.buzz)
        report(samples | make(data, ALTERNATE, inspect=False), 0, "alternate")
        report(make(data, groups, travel=1, inspect=False), 0, "delay")


if __name__ == "__main__":
    main()
