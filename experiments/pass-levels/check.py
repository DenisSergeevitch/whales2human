"""Reconstruct by row position, check extreme worlds and optionally refit #3980."""

import sys
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

OLD = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
EARLY = [("sw17_182a", "sw17_182b"), ("sw17_186a", "sw17_186b")]


def read(path, old):
    if sha256(path.read_bytes()).hexdigest() != (OLD if old else score.FILE):
        raise ValueError("Wrong supplement")
    data = rdata.read_rda(
        path, constructor_dict=dict(rdata.conversion.DEFAULT_CLASS_MAP, POSIXct=lambda x, attrs: x)
    )
    names = (
        ["Tag_ID", "Start_UTC", "nBUZZ", "SELmax"]
        if old
        else ["ind", "datetime", "BUZZ_pres", "SEL_max_incr"]
    )
    m = data["mtab"][names + ["depth_first"]].copy()
    m.columns = ["tag", "time", "mark", "level", "depth"]
    if old:
        m["mark"] = np.where(m.mark >= 0, (m.mark > 0).astype(float), np.nan)
    else:
        if sha256(score.AUDIT.read_bytes()).hexdigest() != score.EVENTS:
            raise ValueError("Wrong extract")
        events = pd.read_csv(score.AUDIT)
        events = events[(events.label == "BUZZ") & np.isfinite(events.GMTtime)]
    tags = {}
    for pair in EARLY if old else score.PAIRS:
        for tag in pair:
            r = m[m.tag == tag].sort_values("time").reset_index(drop=True)
            r["tick"] = (r.time * 10).round().astype("int64")
            assert (np.diff(r.tick) > 0).all() and r.tick.mod(600).nunique() == 1
            r["fixed"] = r.mark
            if old:
                passes = [
                    (round(z.Start_UTC * 10), round(z.End_UTC * 10), z.Session)
                    for z in data["etab"].itertuples()
                    if z.Tag_ID == tag and z.Session in ("CAS", "HPAS", "MPAS")
                ]
            else:
                e = np.sort(np.rint(events.loc[events.ind == tag, "GMTtime"] * 1000))
                ms = np.rint(r.time * 1000)
                for col, offset in [("listed", 0), ("late", 60000)]:
                    r[col] = (
                        np.diff(np.searchsorted(e, [ms - offset, ms + 60000 - offset]), axis=0)[0]
                        > 0
                    )
                if tag == "sw19_244a":
                    extra = (r.mark == 0) & r.listed
                    assert extra.sum() == 140
                    r.loc[extra, "fixed"] = 1
                active = r.tick[r.level > 0].to_numpy()
                passes = [
                    (p[0], p[-1] + 600, "PAS")
                    for p in np.split(active, np.flatnonzero(np.diff(active) != 600) + 1)
                ]
            tags[tag] = r, sorted(p for p in passes if 21000 <= p[1] - p[0] <= 27000)
    return tags


def worlds(frame, run, floor):
    # All plateaus at ceiling vs all at floor. Each recreates the entire record.
    use = frame.tick.between(run[0], run[1], inclusive="left")
    hi = frame.level[use]
    lo = hi.where(~hi.duplicated(), floor)
    assert np.array_equal(lo.cummax(), hi) and np.array_equal(hi.cummax(), hi)
    return lo, hi


def compare(a, b, p, q, ac, t, delta):
    floor = (
        min(
            a.level[a.tick.between(p[0], p[1] - 1)].min(),
            b.level[b.tick.between(q[0], q[1] - 1)].min(),
        )
        - 1
    )
    xlo, xhi = worlds(a, p, floor)
    ylo, yhi = worlds(b, q, floor)
    touching = b.index[abs(b.tick - a.tick[ac] - delta) < 600].tolist()
    status, naive = "", ""
    for use in (touching, [t], touching + [t]):
        if not set(use).issubset(yhi.index):
            status += "-"
            naive += "-"
            continue
        win = xhi[ac] > max(ylo[use])
        forced = xlo[ac] > max(yhi[use])
        status += "C" if forced else "?" if win else "N"
        naive += str(int(xhi[ac] > max(yhi[use])))
    return naive, status


def rebuild(tags, old=False, shift=0):
    cases, fits = {}, []
    for x, y in EARLY if old else score.PAIRS:
        matches = [
            (p, q)
            for p, q in product(tags[x][1], tags[y][1])
            if p[2] == q[2] and abs(p[0] - q[0]) <= 1200 and abs(p[1] - q[1]) <= 1200
        ]
        assert len(matches) == (2 if x.endswith("244a") else 3)
        for num, (p, q) in enumerate(matches, 1):
            for donor, receiver, ar, br, d in [(x, y, p, q, shift), (y, x, q, p, -shift)]:
                a, b = tags[donor][0], tags[receiver][0]
                left, right = max(ar[0] + d, br[0]), min(ar[1] + d, br[1])
                eligible = b.index[
                    (b.tick >= max(ar[0], br[0])) & (b.tick + 600 <= min(ar[1], br[1]))
                ]
                for slot, t in enumerate(eligible[::3], 1):
                    now = b.tick[t]
                    j = a.tick.searchsorted(now - d, side="right") - 1
                    ac, bc = j - 2, t - 2
                    # A stale last sample after the end of a record is not a current depth.
                    if j < 4 or t < 4 or t + 1 >= len(b) or now - d - a.tick[j] >= 600:
                        continue
                    if min(a.tick[ac] + d, b.tick[bc], now) < left or now + 600 > right:
                        continue
                    assert (np.diff(a.tick[j - 4 : j + 1]) == 600).all()
                    assert (np.diff(b.tick[t - 4 : t + 2]) == 600).all()
                    depths = [a.depth[j - 2 : j + 1].to_numpy(), b.depth[t - 2 : t + 1].to_numpy()]
                    marks = np.array([a.mark[ac - 2 : ac + 1], b.mark[bc - 2 : bc + 1]])
                    levels = [a.level[ac], b.level[bc]]
                    if (
                        not np.isfinite(depths).all()
                        or not np.isfinite(marks).all()
                        or not np.isfinite(levels).all()
                        or not np.isfinite(b.depth[t + 1])
                        or (not old and min(levels) <= 0)
                    ):
                        continue
                    fixed = np.array([a.fixed[ac - 2 : ac + 1], b.fixed[bc - 2 : bc + 1]])
                    group = x[5:8]
                    if not old:
                        key = (f"{group}/{num}", donor[-4:], slot)
                        conflict = any(
                            (row.mark[k - 2 : k + 1] != row.listed[k - 2 : k + 1]).any()
                            for row, k in ((a, ac), (b, bc))
                        )
                        assert conflict == bool((fixed != marks).any())
                        cases[key] = (
                            a.tick[ac],
                            a.mark[ac],
                            a.listed[ac],
                            a.late[ac],
                            conflict,
                            *compare(a, b, ar, br, ac, t, d),
                        )
                    elapsed = (now - left) / 600
                    features = [not old, ar[2] == "CAS", ar[2] == "HPAS", elapsed, min(elapsed, 20)]
                    for depth in depths:
                        u, v = np.diff(depth)
                        features.extend([depth[-1], u, v, abs(v)])
                    features.extend(levels + [0, 0] if old else [0, 0] + levels)
                    target = abs(b.depth[t + 1] - 2 * b.depth[t] + b.depth[t - 1])
                    fits.append((group, num, target, features, marks, fixed))
    return cases, fits


def refit(rows, variant):
    records = []
    for group, num, y, features, original, fixed in rows:
        if variant == "exclude" and (original != fixed).any():
            continue
        flags = fixed if variant == "restore" else original
        cue = fixed[0, 2] if variant == "cue_only" else flags[0, 2]
        x = features + [*flags[:, :2].mean(axis=1), flags[1, 2], cue]
        records.append((group, num, y, x))
    frame = pd.DataFrame(records, columns=["group", "pass", "target", "x"])
    y = frame.target.to_numpy()
    for model, stop in [("base", -1), ("added", None)]:
        x = np.array(frame.x.tolist(), float)[:, :stop]
        for group in sorted(frame.group.unique()):
            test = (frame.group == group).to_numpy()
            train = x[~test]
            sd = train.std(0)
            z = (x - train.mean(0)) / np.where(sd == 0, 1, sd)
            design = np.column_stack([np.ones(len(z)), z])
            penalty = np.eye(design.shape[1]) * 20
            penalty[0, 0] = 0
            beta = np.linalg.lstsq(
                np.vstack([design[~test], np.sqrt(penalty)]),
                np.r_[y[~test], np.zeros(len(penalty))],
                rcond=None,
            )[0]
            direct = np.linalg.solve(
                z[~test].T @ z[~test] + 20 * np.eye(x.shape[1]),
                z[~test].T @ (y[~test] - y[~test].mean()),
            )
            pred = design[test] @ beta
            np.testing.assert_allclose(pred, y[~test].mean() + z[test] @ direct, atol=1e-8, rtol=0)
            frame.loc[test, model] = abs(y[test] - np.maximum(0, pred))
    losses = frame.groupby(["group", "pass"])[["base", "added"]].mean().groupby(level=0).mean()
    gain = losses.base - losses.added
    if variant == "original":
        assert frame.groupby("group").size().tolist() == [53, 45, 77, 49]
        np.testing.assert_allclose(losses.mean(), [17.327882, 17.382065], atol=1e-6, rtol=0)
    drops = (gain.sum() - gain) / 3
    print(
        variant,
        len(frame),
        int(sum(x[-1] for x in frame.x)),
        " ".join(
            f"{v:.6f}" for v in [*losses.mean(), gain.mean(), *gain, drops.min(), drops.max()]
        ),
    )


def main(file, old=None):
    raw = score.inputs(file)
    tags = read(file, False)
    for shift in [-200, 200, 0]:
        cases, rows = rebuild(tags, shift=shift)
        expected, _ = score.panels(raw, shift)
        assert cases.keys() == expected.keys()
        for key in cases:
            assert cases[key] == expected[key], key
        print("verified decisions at shift (s)", shift // 10, len(cases))
    print("affected slots", [k for k, v in cases.items() if v[4]])
    print("cue conflicts and orders", [(k, v[-1]) for k, v in cases.items() if v[1] != v[2]])
    if old:
        _, early = rebuild(read(old, True), old=True)
        print("fit n marks base added gain 182 186 241 244 omit_min omit_max")
        for variant in ["original", "restore", "exclude", "cue_only"]:
            refit(early + rows, variant)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
