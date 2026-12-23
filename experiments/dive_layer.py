"""T-331. Does the depth of A's feeding clicks improve B's dive forecast?"""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rdata

EARLY = (("sw05_199a", "sw05_199b"), ("sw17_182a", "sw17_182b"), ("sw17_186a", "sw17_186b"))
LATE = (("sw19_241a", "sw19_241b"), ("sw19_244a", "sw19_245a"),
        ("sw19_255b", "sw19_255c"), ("sw19_259a", "sw19_259b"))
FILES = (
    ("Manuscript_mtab_etab.Rd", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    ("Supplementary_data.Rdata", "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
)
MINUTE = 60_000
DRAWS = 9999


@dataclass
class Tag:
    name: str
    row: np.ndarray
    time: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    mark: np.ndarray
    pressure_ok: np.ndarray
    complete: np.ndarray


def read_tags(directory, late):
    name, expected = FILES[late]
    path = directory / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Check release and checksum of {name}")
    raw = rdata.read_rda(path)
    table = raw["mtab"]
    table["row"] = np.arange(1, len(table) + 1)  # 1-based position, not R row name
    table["base"] = raw["fitBool_baseline"] if late else table.Session == "Baseline"
    tag, t, fluke, buzz = (("ind", "datetime", "fluken", "BUZZ_pres") if late else
                           ("Tag_ID", "Start_UTC", "fl_rate", "nBUZZ"))
    pairs = LATE if late else EARLY
    print(name, "mtab rows", len(table))
    tags = {}
    for pair in pairs:
        for key in pair:
            g = table[table[tag] == key].sort_values(t)
            tm = np.rint(g[t].to_numpy() * 1000).astype(np.int64)
            if not len(g) or not np.all(np.diff(tm) == MINUTE):
                raise ValueError(f"Unexpected time grid for {key}")
            d, f, u = g[["depth_first", fluke, buzz]].to_numpy(dtype=float, na_value=np.nan).T
            valid = np.isfinite(u) & (u >= 0)
            valid[valid] = u[valid] == np.floor(u[valid])
            if late:
                valid &= u <= 1
            ok = g.base.to_numpy(dtype=bool, na_value=False) & np.isfinite(d)
            tags[key] = Tag(key, g.row.to_numpy(), tm, d, f, u > 0, ok, ok & valid & np.isfinite(f))
    return tags


def history(tag, end):
    # At the boundary, only its first depth and the study mask are needed.
    return end >= 30 and tag.pressure_ok[end] and tag.complete[end-30:end].all()


def crossing(d, j):
    if not d[j] >= 30:
        return None
    for s in range(j - 1, max(-1, j - 6), -1):
        if not d[s] < 30:  # includes a previous crossing or unknown pressure
            break
        if d[s] <= 10:
            return s
    return None


def recipient(b, j, s):
    d = b.depth[j-30:j]
    return [b.depth[j], b.depth[j] - d[-1], j - s, (d <= 10).sum(),
            d.max(), d.mean(), b.strokes[j-30:j].mean(), b.strokes[j-1],
            b.mark[j-30:j].sum()]


def donor(a, i):
    """Keep ordered start/end depths within each motion class."""
    start = a.depth[i-30:i]
    end = a.depth[i-29:i+1]
    delta = end - start
    flags = a.mark[i-30:i]
    features = [start.mean(), start.max(), a.depth[i], a.strokes[i-30:i].mean()]
    strata = []
    for motion in (delta <= -20, abs(delta) < 20, delta >= 20):
        take = motion & (start >= 30)
        z = np.stack((start[take], end[take]), axis=1)
        f = flags[take]
        features.extend((len(f), f.sum()))
        strata.append((z - z.mean(axis=0) if len(f) else z, f))
    return features, strata


def contrasts(strata, offsets):
    """Return start/midpoint/end contrasts and the rotated midpoints."""
    count = sum(f.sum() for z, f in strata)
    ends = np.zeros(2)
    rotated = np.zeros(DRAWS)
    for (z, f), u in zip(strata, offsets):
        if f.all() or not f.any():
            continue
        ends += z[f].sum(axis=0)
        mid = z.mean(axis=1)
        totals = np.array([mid[np.roll(f, k)].sum() for k in range(len(f))])
        rotated += totals[(u * len(f)).astype(int)]
    return np.array([ends[0], ends.mean(), ends[1]]) / count, rotated / count


@dataclass
class Dive:
    a: str
    b: str
    a_first: int
    a_end: int
    shallow: int
    issue: int
    peak: int
    lag: float
    disjoint: bool
    y: float
    own: list
    context: list
    contrast: np.ndarray
    rotated: np.ndarray


def direction(a, b, offsets):
    excluded = Counter()
    rows = []
    previous = kept = -30
    overlaps = 0
    used = set()
    for j, t in enumerate(b.time):
        s = crossing(b.depth, j)
        if s is None:
            excluded["no_crossing"] += 1
            continue
        if not history(b, j):
            excluded["B_history"] += 1
            continue
        i = np.searchsorted(a.time, b.time[s] - MINUTE, side="right") - 1
        if i < 0 or b.time[s] - a.time[i] >= 2 * MINUTE or not history(a, i):
            excluded["A_history"] += 1
            continue
        assert MINUTE <= b.time[s] - a.time[i] < 2 * MINUTE
        extra, strata = donor(a, i)
        if not any(f.any() and not f.all() for z, f in strata):
            excluded["no_mix"] += 1
            continue
        if j + 15 >= len(b.time) or not b.pressure_ok[j+1:j+16].all():
            excluded["follow_up"] += 1
            continue
        own = recipient(b, j, s)
        x, moved = contrasts(strata, offsets)
        # Scoring only. A return ends the target even if a new dive follows.
        depths = b.depth[j:j+16]
        back = np.flatnonzero(depths <= 10)
        peak = j + np.argmax(depths[:back[0]+1] if len(back) else depths)
        separate = i - kept >= 30
        if separate:
            kept = i
        overlaps += int(i - previous < 30)
        previous = i
        used.update(k for k in range(i - 30, i) if a.depth[k] >= 30 and a.mark[k])
        rows.append(Dive(a.name, b.name, a.row[i-30], a.row[i], b.row[s], b.row[j], b.row[peak],
                         (b.time[s] - a.time[i]) / 1000, separate, b.depth[peak],
                         own, own + extra, x, moved))
    assert sum(excluded.values()) + len(rows) == len(b.time)
    print("gate", a.name, b.name, "B rows", len(b.time), dict(excluded), "kept", len(rows),
          "overlap", overlaps, "unique marked A bins", len(used))
    return rows


def groups(directory, late):
    tags = read_tags(directory, late)
    rng = np.random.default_rng(741)
    result = {}
    for pair in LATE if late else EARLY:
        rows = []
        for a, b in (pair, pair[::-1]):
            rows.extend(direction(tags[a], tags[b], rng.random((3, DRAWS))))
        if rows:
            result[pair[0][5:8]] = rows
    return result


def ridge(train, test, field):
    x = np.array([getattr(d, field) for d in train], float)
    y = np.array([d.y for d in train])
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    z = (x - center) / sd
    betas = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return (np.array([getattr(d, field) for d in test]) - center) / sd @ betas + y.mean()


def fmt(values):
    return " ".join(f"{v:.6f}" for v in values)


def wins(gain):
    return int(sum(gain > 0)), int(sum(gain == 0)), int(sum(gain < 0))


def score(train, rows, details):
    repeat = np.array([d.own[4] for d in rows])
    own = ridge(train, rows, "own")
    context = ridge(train, rows, "context")
    x = np.stack([d.contrast for d in rows])
    y = np.array([d.y for d in rows])
    forecasts = np.column_stack((repeat, own, context, context[:, None] + x[:, [1, 0, 2]] / 4))
    error = forecasts - y[:, None]
    loss = error ** 2
    gain = loss[:, 2] - loss[:, 3]
    disjoint = np.array([d.disjoint for d in rows])
    for a in sorted(set(d.a for d in rows)):
        sel = np.array([d.a == a for d in rows])
        print("donor", a, "n", sel.sum(), "win/tie/loss", *wins(gain[sel]),
              "MSE", fmt(loss[sel].mean(axis=0)))
    if details:
        for d, pred, err, g in zip(rows, forecasts, error, gain):
            print("case", d.a, d.b, d.a_first, d.a_end, d.shallow, d.issue, d.peak,
                  d.lag, int(d.disjoint), fmt([d.contrast[1], d.y]), fmt(pred[:4]),
                  fmt(err[:4]), f"{g:.6f}")
    # Best single positive weight, using the test outcomes only as a bound.
    cross = (x[:, 1] * (y - context)).mean()
    power = (x[:, 1] ** 2).mean()
    rotated = np.mean([(e + d.rotated / 4) ** 2 for e, d in zip(error[:, 2], rows)], axis=0)
    return loss, loss[disjoint], [cross, power], rotated, context


def timing_check(tests, scores):
    """Diagnostic after development: keep each donor's distribution of x."""
    rng = np.random.default_rng(1331)
    experiments, rotations = [], []
    for key, rows in tests.items():
        # Positive signed error means a forecast that is too deep.
        context = scores[key][4]
        e = context - np.array([d.y for d in rows])
        q = np.array([d.contrast[1] for d in rows]) / 4
        constant = q.copy()
        shifted = np.zeros((2, DRAWS))
        for a in sorted(set(d.a for d in rows)):
            take = np.array([d.a == a for d in rows])
            constant[take] = q[take].mean()
            # One shift per direction per draw, including zero. Retain all
            # departures in order, even those with overlapping histories.
            n = take.sum()
            grid = np.stack([np.roll(q[take], k) for k in range(n)])
            draws = rng.integers(n, size=DRAWS)
            for i, sign in enumerate((1, -1)):
                shifted[i] += ((e[take] + sign * grid) ** 2).sum(axis=1)[draws]
        mse = np.mean(np.stack((e + q, e - q, e + constant, e - constant)) ** 2, axis=1)
        experiments.append(mse)
        rotations.append(shifted / len(rows))
        print("diagnostic", key, "positive x", sum(q > 0), "peak at issue/horizon",
              sum(r.peak == r.issue for r in rows), sum(r.peak == r.issue + 15 for r in rows),
              "plus minus constant+ constant-", fmt(mse))
    avg = np.mean(experiments, axis=0)
    null = np.mean(rotations, axis=0)
    print("diagnostic overall", fmt(avg), "shifted means", fmt(null.mean(axis=1)),
          "as good or better (+/-)", *(null <= avg[:2, None] + 1e-8).sum(axis=1))


def run(directory, transfer, details):
    early = groups(directory, False)
    tests = groups(directory, True) if transfer else early
    print("Transfer" if transfer else "Development", "MSE order: prior own context midpoint start end")
    scores = {}
    for key, rows in tests.items():
        train = [r for k, group in early.items() if k != key for r in group]
        print("experiment", key, "training", len(train), "tested", len(rows))
        scores[key] = score(train, rows, details)
        print("experiment MSE", fmt(scores[key][0].mean(axis=0)))
    losses, distinct, moments, moved, _ = zip(*scores.values())
    by_group = np.stack([v.mean(axis=0) for v in losses])
    avg = by_group.mean(axis=0)
    pooled = np.vstack(losses)
    save = by_group[:, 2] - by_group[:, 3]
    print("overall", len(pooled), "win/tie/loss", *wins(pooled[:, 2] - pooled[:, 3]),
          "MSE", fmt(avg), "saved %", fmt([100 * (1 - avg[3] / avg[2])]))
    print("disjoint", sum(map(len, distinct)), "MSE",
          fmt(np.mean([v.mean(axis=0) for v in distinct], axis=0)))
    for k, key in enumerate(tests):
        if len(tests) > 1:
            print("omit", key, "saved", fmt([np.delete(save, k).mean()]))
    drop = []
    for k, v in enumerate(losses):
        for j in range(len(v)):
            other = np.delete(save, k)
            if len(v) > 1:
                other = np.append(other, np.delete(v[:, 2] - v[:, 3], j).mean())
            if len(other):
                drop.append(other.mean())
    if drop:
        print("omit one forecast, saved range", fmt([min(drop), max(drop)]))
    cross, power = np.mean(moments, axis=0)
    weight = max(0, cross / power) if power else 0
    print("hindsight weight and best % reduction", fmt([weight, 100 * weight * cross / avg[2]]))
    shifted = np.mean(moved, axis=0)
    better = int((shifted <= avg[3] + 1e-8).sum())
    print("rotated MSE", fmt([shifted.mean()]), "as good or better", better, "/", DRAWS,
          "tail", (better + 1) / (DRAWS + 1))
    timing_check(tests, scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--transfer", action="store_true", help="fit on all early pairs and score 2019")
    args = parser.parse_args()
    run(args.directory, args.transfer, args.details)
