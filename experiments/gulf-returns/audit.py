"""Audit the earlier-track result of T-2560 from the published summaries."""

import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from math import isfinite, log
from pathlib import Path
from statistics import fmean, median

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "gulf-pace"
SITES = ("rest2018", "canyon2019", "slope2019")


@dataclass
class Track:
    file: str
    first: int
    last: int
    pace: dict
    sine: dict


def read(name):
    with (gzip.open if name.endswith(".gz") else open)(DATA / name, "rt") as f:
        yield from csv.DictReader(f)


def separate(a, b):
    # Sines are printed to a thousandth. Compare as integers at the boundary.
    common = sorted(a.keys() & b.keys())
    previous, count = -1, 0
    for t in common:
        if t - previous >= 60:
            previous = t
            count += 1
    diff = [a[t] - b[t] for t in common]
    return count >= 3 and (min(diff) >= 40 or max(diff) <= -40)


def load():
    hashes = (ROOT / "gulf-clock/inputs.sha256").read_text().splitlines()
    assert len(hashes) == 9
    for line in hashes:
        digest, name = line.split()
        if hashlib.sha256((DATA / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    tracks, strict, loose = {}, defaultdict(set), defaultdict(set)
    days = set()
    for site in SITES:
        for r in read(f"whales-{site}.csv"):
            tracks[site, int(r["whale"])] = Track(
                r["file"], int(r["first"]), int(r["last"]), {}, {}
            )
        for r in read(f"minutes-{site}.csv.gz"):
            w = tracks[site, int(r["whale"])]
            t = int(r["time"])
            w.sine[t] = round(1000 * float(r["sine"]))
            if float(r["interval"]) > 0.2:
                w.pace[t] = log(float(r["interval"]))
        for r in read(f"pairs-{site}.csv"):
            a, b = (site, int(r["whale"])), (site, int(r["other"]))
            twin = float(r["twin"])
            if (
                float(r["seconds"]) < 300
                or float(r["apart"]) < 0.04
                or float(r["repeats"]) > 0.2
                or twin > 0.25
            ):
                continue
            assert tracks[a].file == tracks[b].file
            loose[a].add(b)
            loose[b].add(a)
            if isfinite(twin) and separate(tracks[a].sine, tracks[b].sine):
                strict[a].add(b)
                strict[b].add(a)
    files = defaultdict(list)
    for k, w in tracks.items():
        files[k[0], w.file].append(k)
    for ids in files.values():
        days.update(
            range(
                min(tracks[k].first - 30 for k in ids) // 86400,
                max(tracks[k].last + 30 for k in ids) // 86400 + 1,
            )
        )
    runs = {}
    for d in sorted(days):
        runs[d] = runs.get(d - 1, d)
    return tracks, files, runs, strict, loose


@dataclass
class Row:
    b: tuple
    t: int
    group: int
    x: list
    earlier: dict
    y: float
    long_gap: bool

    def cue(self, drop=()):
        return fmean(v for k, v in self.earlier.items() if k not in drop)

    def nearest(self):
        return self.cue([min(self.earlier, key=lambda a: abs(self.earlier[a] - self.x[2]))])


def history(pace, sine, t, replay):
    past = [s for s in pace if s < t]
    recent = [s for s in past if s >= t - 240]
    if len(recent) < 5:
        return
    if not replay and (len(past) < 8 or max(past) - min(past) < 480):
        return
    assert max(past) + 30 <= t
    return (
        fmean(pace[s] for s in recent),
        fmean(pace[s] for s in past),
        fmean(sine[s] for s in recent) / 1000,
    )


def moments(tracks, files, runs, replay=False):
    level = {k: fmean(w.pace.values()) for k, w in tracks.items() if len(w.pace) >= 8}
    counts = Counter()
    out = []
    for b in level:
        w = tracks[b]
        same = files[b[0], w.file]
        before = [a for a in same if a in level and tracks[a].last < w.first - 60]
        day = w.first // 86400
        for t in range(w.first + 240, w.last + 1, 120):
            own = history(w.pace, w.sine, t, replay)
            if own is None:
                counts["history"] += 1
                continue
            earlier = {
                a: level[a]
                for a in before
                if t - tracks[a].last < 5400 and (replay or tracks[a].last + 390 <= t)
            }
            if len(earlier) < 2:
                counts["earlier"] += 1
                continue
            if not replay:
                prefix = {s: v for s, v in w.pace.items() if s + 30 <= t}
                assert history(prefix, w.sine, t, False) == own
                prefix[t] = 100
                assert history(prefix, w.sine, t, False) == own
            later = [v for s, v in w.pace.items() if t + 780 <= s < t + 1020]
            if w.last < t + 900 or len(later) < 4:
                counts["follow-up"] += 1
                continue
            x = [1, *own[:2], (t - w.first) / 1800]
            if not replay:
                x.extend([log(len(earlier)), own[2]])
            out.append(
                Row(
                    b,
                    t,
                    day if replay else runs[day],
                    x,
                    earlier,
                    fmean(later),
                    w.first - max(tracks[a].last for a in earlier) >= 1800,
                )
            )
    if not replay:
        print("tracks, good, files", len(tracks), len(level), len(files))
        print("grid", sum(counts.values()) + len(out), dict(counts), "covered", len(out))
    return out


def regress(rows, tracks=None):
    counts = Counter(r.b for r in rows)
    weight = np.array([1 / counts[r.b] for r in rows])
    x = np.array([r.x + [r.nearest()] for r in rows])
    y = np.array([r.y for r in rows])
    if tracks is not None:  # Parent replay only
        med = {k: median(w.pace.values()) for k, w in tracks.items() if len(w.pace) >= 8}
        avg = {s: fmean(v for k, v in med.items() if k[0] == s) for s in SITES}
        scale = np.std([v - avg[k[0]] for k, v in med.items()])
        shift = np.array([avg[r.b[0]] for r in rows])
        x[:, [1, 2, -1]] = (x[:, [1, 2, -1]] - shift[:, None]) / scale
        y = (y - shift) / scale

    def fit(mask, design):
        root = np.sqrt(weight[mask])
        coeff, _, rank, _ = np.linalg.lstsq(
            design[mask] * root[:, None], y[mask] * root, rcond=None
        )
        if rank < design.shape[1]:
            raise ValueError("rank deficient")
        return coeff

    groups = np.array([r.group for r in rows])
    if len(set(groups)) < 2:
        raise ValueError("too few runs")
    base, residual, slope = np.empty((3, len(y)))
    for g in sorted(set(groups)):
        test = groups == g
        base[test] = y[test] - x[test, :-1] @ fit(~test, x[:, :-1])
        coef = fit(~test, x)
        residual[test] = y[test] - x[test, :-1] @ coef[:-1]
        slope[test] = coef[-1]
    if tracks is not None:
        err = residual - slope * x[:, -1]
        gain = 1 - (weight @ (err**2)) / (weight @ (base**2))
        beta = fit(weight > 0, x)[-1]
        print("replay", len(rows), len(counts), len(set(groups)), f"{gain:.4%} {beta:.5f}")
        assert (len(rows), len(counts), len(set(groups))) == (540, 137, 22)
        assert f"{gain:.1%} {beta:.2f}" == "24.3% 0.59"
    return base, residual, slope


def colors(ids, graph):
    """Minimum coloring by branch and bound, trying each new color once."""
    order = sorted(ids, key=lambda a: -len(graph[a] & set(ids)))
    best = len(ids)

    def visit(i, bins):
        nonlocal best
        if len(bins) >= best:
            return
        if i == len(ids):
            best = len(bins)
            return
        a = order[i]
        for group in bins:
            if group.isdisjoint(graph[a]):
                group.add(a)
                visit(i + 1, bins)
                group.remove(a)
        visit(i + 1, bins + [{a}])

    visit(0, [])
    return best


def histories(ids, graph, drop=()):
    """Every subset that could belong to B under the separation constraints."""
    yield drop
    for i, a in enumerate(ids):
        remaining = [b for b in ids[i + 1 :] if b not in graph[a]]
        yield from histories(remaining, graph, drop + (a,))


def by_key(rows, key):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[key(r)].append(i)
    return groups


def date(day):
    return datetime.fromtimestamp(day * 86400, UTC).date().isoformat()


def panel(rows, graph, fit, tracks):
    base, residual, slope = fit
    groups = by_key(rows, lambda r: r.group)
    targets = by_key(rows, lambda r: r.b)
    dates = sorted(groups)
    print("moments, B, runs", len(rows), len(targets), len(groups))
    if len(groups) < 2:
        print("too few runs")
        return
    nearest = np.array([r.nearest() for r in rows])
    control = np.empty(len(rows))
    for day, other in zip(dates, dates[1:] + dates[:1]):

        def ordered(d):
            return sorted(groups[d], key=lambda i: (rows[i].t, rows[i].b))

        control[ordered(day)] = np.resize(nearest[ordered(other)], len(groups[day]))

    # Compare predictions with all combinations of removed tracks for each B.
    losses, links = {}, []
    for b, indices in targets.items():

        def error(values, indices=indices):
            return float(np.mean((residual[indices] - slope[indices] * values) ** 2))

        ids = sorted(set().union(*(rows[i].earlier for i in indices)))
        options = {}
        for drop in histories(ids, graph):
            options[drop] = error([rows[i].cue(drop) for i in indices])
        losses[b] = [
            np.mean(base[indices] ** 2),
            error(nearest[indices]),
            options[()],
            min(options.values()),
            max(options.values()),
            options[()],
            error(control[indices]),
        ]
        for a in ids:
            if options[a,] > options[()]:
                links.append((options[()] - options[a,], b, a))
    used = set()
    for delta, b, a in sorted(links):
        if b not in used and a not in used:
            used.update([b, a])
            losses[b][5] -= delta
            if "--details" in sys.argv or all(r.long_gap for r in rows):
                earlier, target = tracks[a], tracks[b]
                print(
                    "link",
                    b[0],
                    earlier.file,
                    a[1],
                    "to",
                    b[1],
                    "gap",
                    target.first - earlier.last,
                    "sines (thousandths)",
                    earlier.sine[earlier.last],
                    target.sine[target.first],
                    f"extra loss {-delta:.6f}",
                )
    print("disjoint links", len(used) // 2)
    print("run, B, summed losses: base nearest none best worst disjoint cycled")
    table = []
    for d in dates:
        ids = sorted({rows[i].b for i in groups[d]})
        table.append(np.sum([losses[k] for k in ids], axis=0))
        print(date(d), len(ids), *(f"{v:.6f}" for v in table[-1]))
    total = np.sum(table, axis=0)
    print("total", *(f"{v:.6f}" for v in total))
    left = total - table
    for j, name in enumerate(["nearest", "none", "best", "worst", "disjoint", "cycled"], 1):
        gain = 1 - left[:, j] / left[:, 0]
        print(name, f"{1 - total[j] / total[0]:+.2%} omit {gain.min():+.2%} to {gain.max():+.2%}")


def audit(tracks, files, runs, strict, loose):
    rows = moments(tracks, files, runs)
    print("no edges", {1: len(rows)})
    print("published", dict(sorted(Counter(colors(r.earlier, loose) for r in rows).items())))
    sizes = [colors(r.earlier, strict) for r in rows]
    print("strict", dict(sorted(Counter(sizes).items())))
    rows = [r for r, k in zip(rows, sizes) if k >= 2]
    print("scored by deployment", dict(Counter(r.b[0] for r in rows)))
    fit = regress(rows)
    print(
        "files",
        len({(r.b[0], tracks[r.b].file) for r in rows}),
        "dates",
        sorted({date(r.t // 86400) for r in rows}),
    )
    print("earlier tracks", len(set().union(*(r.earlier for r in rows))))
    if "--details" in sys.argv:
        for i, r in enumerate(rows):
            print(
                r.b,
                r.t,
                "candidates",
                [a[1] for a in r.earlier],
                "min",
                colors(r.earlier, strict),
                "base and nearest residuals",
                f"{fit[0][i]:+.6f} {fit[1][i] - fit[2][i] * r.nearest():+.6f}",
            )
    panel(rows, strict, fit, tracks)
    print("at least 30 min")
    keep = [r.long_gap for r in rows]
    panel([r for r in rows if r.long_gap], strict, [v[keep] for v in fit], tracks)


if __name__ == "__main__":
    tracks, files, runs, strict, loose = load()
    regress(moments(tracks, files, runs, replay=True), tracks)
    audit(tracks, files, runs, strict, loose)
