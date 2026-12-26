"""T-3149. Partition T-2679's error savings without moving its grid."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import runpy

import numpy as np

PARENT = Path(__file__).resolve().parents[1] / "s429c-paired-pause-synchrony/score.py"
if sha256(PARENT.read_bytes()).hexdigest() != "ac1718ad75e974208d3cc6a54da312d61bf7ab2b933a292435f8ba310f78d867":
    raise ValueError("Expected the T-2679 scorer from 6cd265af")
old = SimpleNamespace(**runpy.run_path(str(PARENT)))
EPS = 1e-10
LAGS = ("prior", "same", "future")


@dataclass
class Row:
    direction: str
    base: list | tuple
    target: float
    cues: list
    # The remaining fields are for the fixed-grid audit only.
    original_target: float | None = None
    original_cues: list | None = None
    original_history: float | None = None
    pair_bin: tuple | None = None
    new_b: bool = False
    new_a: bool = False
    started: float = 0.0

    def unchanged(self):
        after = (self.base[0], self.target, *self.cues)
        before = (self.original_history, self.original_target, *self.original_cues)
        return all(abs(u-v) <= EPS for u, v in zip(after, before))


def ordinary(raw):
    t, z = raw
    keep = old.usual_mask(t)
    return t[keep], z[keep]


def history(series, boundary):
    """Ordinary marks before t-0.2 have both adjacency decisions by t."""
    t, z = series
    start, stop = boundary - 30, boundary - 0.2
    i, j = np.searchsorted(t, [start, stop])
    if j - i < 4:
        return None
    gaps = np.diff(t[i:j])
    regular = gaps[(gaps > 0.2) & (gaps <= 2.5)]
    depth = z[i:j].mean()
    if len(regular) < 3 or depth < 100:
        return None
    edges = np.append(t[max(0, i - 1):j], stop)
    duration = edges[1:] - np.maximum(edges[:-1], start)
    pause = duration[np.diff(edges) > 2.5].sum() / 30
    rate = (z[j - 1] - z[i]) / max(1, t[j - 1] - t[i])
    return pause, np.median(np.log(regular)), depth / 1000, rate


def check_cutoff(raw, full, boundary, expected):
    # Include the raw neighbour before the last ordinary mark preceding
    # the window, so trimming the left side can't create a spurious gap.
    t, z = raw
    i = full[0].searchsorted(boundary - 30)
    left = max(0, t.searchsorted(full[0][max(0, i - 1)]) - 1)
    right = t.searchsorted(boundary)
    x, y = t[left:right], z[left:right]
    for u, v in ((x, y), (np.append(x, boundary), np.append(y, 0.0))):
        if history(ordinary((u, v)), boundary) != expected:
            raise AssertionError("A future edit changed the decision")


def underway(t, cuts):
    """Post hoc only. Does a long gap already straddle each boundary?"""
    j = np.searchsorted(t, cuts)
    return (t[j] > cuts) & (cuts - t[j-1] > 2.5)


def prefix_rows(pair, raw, streams, flags, counts):
    start = max(t[0] for t, _ in raw)
    n = int((min(t[-1] for t, _ in raw) - start) // 30)
    marks = np.sort(np.concatenate([s[0][m] for s, m in zip(streams, flags)]))
    bins = [old.compute_bins(*s, start, n) for s in streams]
    for k in range(n):
        cut = start + 30 * (k + 1)
        hist = [history(s, cut) for s in streams]
        for r, s, h in zip(raw, streams, hist):
            check_cutoff(r, s, cut, h)
        if None in hist:
            counts["ineligible"] += 2
            continue
        reason = "scored"
        if any(t[0] > cut or t[-1] < cut + 60 for t, _ in streams):
            reason = "followup"
        elif marks.searchsorted(cut - 60) != marks.searchsorted(cut + 90):
            reason = "shared"
        for a, b in ((0, 1), (1, 0)):
            counts[("positive_" if hist[a][0] > 0 else "zero_") + reason] += 1
            if reason == "scored":
                cues = [hist[a][0], bins[a][k + 1]["pause"], bins[a][k + 2]["pause"]]
                yield Row(pair[a] + "->" + pair[b], hist[b], bins[b][k + 1]["pause"], cues)


def new_fraction(times, cut):
    # Only gaps whose left endpoint falls inside the forecast window.
    lo, hi = np.searchsorted(times, [cut, cut + 30])
    return sum(min(e, cut + 30) - s
               for s, e in zip(times[lo:hi], times[lo+1:hi+1]) if e - s > 2.5) / 30


def records(tags):
    rows, prospective = [], []
    excluded, issue = Counter(), Counter()
    print("pair  raw_unique  ordinary  removed  full_bins  eligible_directions")
    for pair, offset in sorted(old.EXACT.items()):
        one, two = pair
        t, z = tags[two]
        raw = [tags[one], (t + offset, z)]
        streams = [ordinary(r) for r in raw]
        flags = [old.shared_mask(streams[i][0], streams[1-i][0]) for i in (0, 1)]
        kept = [(x[~f], y[~f]) for (x, y), f in zip(streams, flags)]
        start = max(x[0] for x, _ in kept)
        n = int((min(x[-1] for x, _ in kept) - start) // 30)
        if n < 4 or min(len(x) for x, _ in kept) < 10:
            raise ValueError("Unexpected unsupported pair")
        after = [old.compute_bins(*s, start, n) for s in kept]
        before = [old.compute_bins(*s, start, n) for s in streams]
        cuts = start + 30 * np.arange(1, n - 1)
        new = [underway(u[0], cuts) & ~underway(v[0], cuts)
               for u, v in zip(kept, streams)]
        initial = len(rows)
        for a, b in ((0, 1), (1, 0)):
            for k in range(n - 2):
                x, y, target = after[a][k], after[b][k], after[b][k+1]
                if min(x["depth_m"], y["depth_m"], target["depth_m"]) < 100:
                    excluded["depth"] += 1
                elif not (after[a][k+1]["has_near"] and target["has_near"]):
                    excluded["activity"] += 1
                elif y["n_reg"] < 3:
                    excluded["pace"] += 1
                else:
                    base = [y[key] for key in ("pause", "pace", "depth_km", "vz")]
                    cues = [[r["pause"] for r in arm[a][k:k+3]] for arm in (after, before)]
                    rows.append(Row(pair[a] + "->" + pair[b], base, target["pause"], cues[0],
                                    before[b][k+1]["pause"], cues[1], before[b][k]["pause"],
                                    (pair, k), new[b][k], new[a][k],
                                    new_fraction(kept[b][0], cuts[k])))
        print(one, two, *[f"{len(u[0])}/{len(v[0])}" for u, v in (raw, streams)],
              f"{flags[0].sum()}/{flags[1].sum()}", n, len(rows) - initial)
        prospective.extend(prefix_rows(pair, raw, streams, flags, issue))
    print("Parent exclusions after reserving two bins per direction", dict(excluded))
    print("Prefix decisions checked with future removed and mark at cutoff", dict(issue))
    return rows, prospective


def losses(date, base, y, cue):
    err = np.empty((len(y), 2))
    for d in np.unique(date):
        test = date == d
        for col, x in enumerate((base, np.column_stack((base, cue)))):
            pred = old.fit_ridge_predict(x[~test], y[~test], x[test])[0]
            err[test, col] = (y[test] - pred) ** 2
    return err


def gains(date, err):
    parts = np.array([err[date == d].sum(0) for d in np.unique(date)])
    if np.any(parts[:, 0] == 0):
        raise ValueError("Undefined relative gain")
    return 100 * (1 - parts[:, 1] / parts[:, 0])


def partition(direction, date, err, cell, examples):
    delta = err[:, 0] - err[:, 1]
    dates = np.unique(date)
    weight = np.empty(len(date))
    for d in dates:
        group = date == d
        weight[group] = 100 / (err[group, 0].sum() * len(dates))
    print("  changed     n   win loss tie    points")
    parts = []
    for c, label in enumerate(("neither", "A", "B", "both")):
        mask = cell == c
        win = np.flatnonzero(mask & (delta > 1e-12))
        loss = np.flatnonzero(mask & (delta < -1e-12))
        parts.append(weight[mask] @ delta[mask])
        print(f"  {label:8} {mask.sum():5} {len(win):5} {len(loss):5}",
              mask.sum()-len(win)-len(loss), f"{parts[-1]:+.6f}")
        if examples and c == 3:
            for indices in (win, loss):
                if len(indices):
                    i = indices[0]
                    print("  example", direction[i], (direction[:i+1] == direction[i]).sum(),
                          "squared errors", *[f"{v:.7f}" for v in err[i]])
            for label, subset in (("joint", mask),
                                  ("joint B new", mask & [r.new_b for r in examples]),
                                  ("joint both new", mask & [r.new_b and r.new_a for r in examples])):
                unique = {examples[i].pair_bin for i in np.flatnonzero(subset)}
                print("  post hoc", label, "rows", subset.sum(), "pair bins", len(unique),
                      "points", f"{weight[subset] @ delta[subset]:+.6f}")
    assert abs(sum(parts) - gains(date, err).mean()) < 1e-9
    return parts[-1]


def compare(label, rows, *, restore_a=False, restore_b=False, stress=False):
    direction = np.array([r.direction for r in rows])
    base = np.array([r.base for r in rows])
    y = np.array([r.original_target if restore_b else r.target for r in rows])
    cues = np.array([r.original_cues if restore_a else r.cues for r in rows])
    date = np.array([name[:8] for name in direction])
    dates = np.unique(date)
    if len(dates) != 8:
        raise ValueError("Missing deployment date")
    print(f"\n{label} n={len(y)}")
    errors = [losses(date, base, y, cue) for cue in cues.T]
    avg = [gains(date, e).mean() for e in errors]
    both = None
    if label == "parent":
        assert len(y) == 8235 and np.allclose(avg, [.309, 1, .954], atol=.0005, rtol=0)
    for j, (lag, err) in enumerate(zip(LAGS, errors)):
        mse = np.mean([err[date == d].mean(0) for d in dates], axis=0)
        print(f"{lag:7} date MSE {mse[0]:.7f} -> {mse[1]:.7f}  gain {avg[j]:+.6f}%")
        if label == "parent":
            cell = np.array([int(r.cues[j] - r.original_cues[j] > EPS)
                             + 2 * int(r.target - r.original_target > EPS)
                             for r in rows])
            joint = partition(direction, date, err, cell, rows if j == 0 else None)
            if j == 0:
                both = joint
    if stress:
        print("date     n  prior_gain  same_gain future_gain  refit_prior_without_date")
        for i, d in enumerate(dates):
            keep = date != d
            refit = losses(date[keep], base[keep], y[keep], cues[keep, 0])
            print(d, f"{sum(~keep):4}", *(f"{gains(date,e)[i]:+10.5f}" for e in errors),
                  f"{gains(date[keep], refit).mean():+10.5f}")
    if label in ("unchanged", "prefix"):
        groups = [np.flatnonzero(direction == name) for name in np.unique(direction)]
        rng = np.random.default_rng(2679)
        exceed = 0
        for _ in range(499):
            cue = cues[:, 0].copy()
            for g in groups:
                if len(g) > 1:
                    cue[g] = np.roll(cue[g], rng.integers(1, len(g)))
            rotated = gains(date, losses(date, base, y, cue)).mean()
            exceed += int(rotated >= avg[0] - 1e-12)
        print("rotation rank", 1 + exceed, "/ 500")
    return avg[0], both


def main(path):
    rows, prefix = records(old.load_paired_tags(path))
    gain, both = compare("parent", rows, stress=True)
    stable = [r for r in rows if r.unchanged()]
    screened, _ = compare("unchanged", stable, stress=True)
    print("Both > half and unchanged < half:", both > gain / 2 and screened < gain / 2)
    compare("restore A", rows, restore_a=True)
    compare("restore target", rows, restore_b=True)
    compare("restore both", rows, restore_a=True, restore_b=True)
    compare("prefix", prefix, stress=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    main(parser.parse_args().source)
