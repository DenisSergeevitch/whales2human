"""Independent recount for T-368. Read the original tables and a --details run."""

import itertools
import math
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import rdata


SAMPLES = ("199a 199b 199c", "182a 182b", "186a 186b", "241a 241b",
           "244a 245a", "255b 255c", "259a 259b")


def records(folder):
    # Same R decoder as score.py. Use unrounded seconds and native row order.
    result = {}
    files = ("Manuscript_mtab_etab.Rd", "Supplementary_data.Rdata")
    for filename in files:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
            d = rdata.read_rda(folder / filename)
        m = d["mtab"]
        old = "nBUZZ" in m
        m["usable"] = (m.Session == "Baseline") if old else d["fitBool_baseline"]
        for label, h in m.groupby("Tag_ID" if old else "ind", observed=True):
            z, s, n, t = (h[k].to_numpy(float, na_value=np.nan) for k in (
                "depth_first", "fl_rate" if old else "fluken",
                "nBUZZ" if old else "BUZZ_pres", "Start_UTC" if old else "datetime"))
            bit = np.where(np.isnan(n), np.nan, np.sign(n))
            result[label[-4:]] = SimpleNamespace(z=z, s=s, x=bit, t=t, u=h.usable.to_numpy(),
                                                 row=h.index.to_numpy(),
                                                 active=h.BUZZ_prop.to_numpy() if old else None)
    return result


def first(tag, when):
    return int(math.ceil((when - tag.t[0] - 1e-5) / 60))


def audit(data):
    # Enumerate each physical time edge once, testing eligibility at either end.
    stats, counts, why = defaultdict(Counter), Counter(), Counter()
    keys = {}
    for sample in SAMPLES:
        tags = sample.split() + (["254a", "255d"] if "255b" in sample else [])
        for a, b in itertools.permutations(tags, 2):
            left, right = data[a], data[b]
            for i, t in enumerate(left.t):
                j = first(right, t + 60)
                if j < 0 or j >= len(right.t):
                    continue
                if not (left.u[i] and right.u[j] and np.isfinite(left.x[i]) and np.isfinite(right.x[j])):
                    continue
                cells = []
                for side, (name, rec, k, cue) in enumerate((
                        (b, right, j, left.x[i]), (a, left, i, right.x[j]))):
                    if name == "255d":
                        reason = "donor-only"
                    elif k < 2:
                        reason = "edge"
                    elif not rec.u[k-2:k].all():
                        reason = "nonbaseline"
                    elif not np.isfinite(rec.x[k-2:k]).all() or not np.isfinite(rec.z[k-1:k+1]).all():
                        reason = "missing"
                    else:
                        dz = rec.z[k] - rec.z[k-1]
                        cell = side, a, b, tuple(rec.x[k-2:k]), rec.z[k] < 20, abs(dz) > 10, dz > 10
                        stats[cell][cue, rec.x[k]] += 1
                        cells.append(cell)
                if not cells or cells[0][0]:
                    continue
                keys[left.row[i], right.row[j]] = cells
                counts["F"] += 1
                counts["joint"] += int(left.x[i] * right.x[j])
                if len(cells) == 2:
                    counts["overlap"] += 1
                    counts["both"] += int(left.x[i] * right.x[j])
                else:
                    why[reason] += 1

    mixed, scores = set(), np.zeros((2, 3))
    for k, table in stats.items():
        a, b, c, d = (table[p] for p in itertools.product((0, 1), repeat=2))
        n = a+b+c+d
        scores[k[0]] += [n, (a*d - b*c)/n, (a+b)*(c+d)/n]
        if (a+b)*(c+d):
            mixed.add(k)
    for cells in keys.values():
        counts["mixed"] += int(cells[0] in mixed)
        counts["both mixed"] += int(len(cells) == 2 and set(cells) <= mixed)
    example = keys[43960, 43661]
    assert len(example) == 2 and set(example) <= mixed
    print("Physical pairs", counts, "missing transposes", why)
    print("Totals and adjusted differences", scores[:, 0], scores[:, 1]/scores[:, 2])
    assert tuple(scores[:, 0]) == (11795, 11771)
    assert [counts[k] for k in ("overlap", "joint", "both", "mixed", "both mixed")] == [
        11050, 881, 748, 11337, 10049]
    np.testing.assert_allclose(scores[:, 1]/scores[:, 2], [.02646807, .02465130], atol=5e-9, rtol=0)


def past(r, i):
    if i < 5 or not r.u[i-5:i].all():
        return None
    depth, strokes, marks = r.z[i-5:i+1], r.s[i-5:i], r.x[i-5:i]
    if not np.isfinite([*depth, *strokes, *marks]).all():
        return None
    delta = depth[-1] - depth[-2]
    distance = sum(abs(v-u) for u, v in zip(depth, depth[1:]))
    features = [sum(strokes)/5, strokes[-1], depth[-1]-depth[0], distance, abs(delta),
                delta, math.log(1+max(0, depth[-1])), depth[-1]]
    return features, marks


def build(data):
    # Start on A, advance to the first possible B, resolve competing A's last.
    chosen = {}
    for group, sample in enumerate(SAMPLES):
        for a, b in itertools.permutations(sample.split(), 2):
            src, dst = data[a], data[b]
            for j in range(4, len(src.t)-1):
                ha = past(src, j+1)
                if ha is None or sum(ha[1][2:4]) == 0:
                    continue
                i = first(dst, src.t[j]+90)
                if not (5 <= i < len(dst.t) and dst.z[i] >= 20):
                    continue
                hb = past(dst, i)
                if hb is None or sum(hb[1][2:]) > 0 or not dst.u[i] or np.isnan(dst.x[i]):
                    continue
                lag = round(dst.t[i] - src.t[j] - 60, 1)
                key = dst.row[i]
                if key in chosen and (lag, a) >= chosen[key].rank:
                    continue
                bx, ax = hb[0] + list(hb[1][:2]), ha[0] + list(ha[1][:4])
                k = first(src, dst.t[i]+90)
                later = src.x[k] if k < len(src.t) and src.u[k] else np.nan
                chosen[key] = SimpleNamespace(
                    rank=(lag, a), group=group, a=a, b=b, j=j, i=i, row=key, own=bx,
                    both=bx + ax + [lag, abs(dst.z[i] - src.z[j+1])],
                    x=src.x[j], y=dst.x[i], later=later)
    return chosen


def fit(train, rows, feature, outcome):
    # Solve augmented weighted least squares, with a different feature order.
    z = np.array([getattr(d, feature) for d in train + rows])
    center, sd = z[:len(train)].mean(0), z[:len(train)].std(0)
    z = np.column_stack(((z - center)/np.where(sd > 1e-10, sd, 1.), np.ones(len(z))))
    x, y = z[:len(train)], np.array([getattr(d, outcome) for d in train])
    penalty = np.eye(x.shape[1])[:-1] * math.sqrt(10)
    w = np.zeros(x.shape[1])
    for _ in range(80):
        eta = x @ w
        p = 1/(1+np.exp(-eta))
        scale = np.sqrt(p * (1-p))
        m = np.vstack((scale[:, None] * x, penalty))
        rhs = np.r_[eta * scale + (y-p)/scale, np.zeros(len(penalty))]
        coef = np.linalg.lstsq(m, rhs, rcond=None)[0]
        if np.linalg.norm(coef-w) < 1e-10:
            return 1/(1+np.exp(-z[len(train):] @ coef))
        w = coef
    raise ArithmeticError("No convergence")


def gains(p, y, adjustment):
    odds = p/(1-p) * np.exp(adjustment)
    u = odds/(1+odds)
    return u, np.log(np.where(y, u/p, (1-u)/(1-p)))


def check(data, path):
    raw = [s.split() for s in path.read_text(encoding="utf-8-sig").splitlines() if s.startswith("row ")]
    rows = build(data)
    assert len(rows) == len(raw) == len({s[5] for s in raw}) == 905
    by_row = {int(s[5]): s for s in raw}
    assert set(rows) == set(by_row)
    for k, d in rows.items():
        s = by_row[k]
        assert s[1:5] == [SAMPLES[d.group].split()[-1][:3], d.a, str(data[d.a].row[d.j]), d.b]
        np.testing.assert_allclose([d.rank[0], d.x, d.y, d.later], list(map(float, s[6:10])),
                                   atol=1e-6, rtol=0, equal_nan=True)

    scores, pieces, first_null, largest = [], [], [], 0.
    for g, label in enumerate(SAMPLES):
        ids = sorted(k for k, d in rows.items() if d.group == g)
        cases = [rows[k] for k in ids]
        train = [d for d in rows.values() if d.group < 3 and d.group != g]
        own = fit(train, cases, "own", "y")
        p = fit(train, cases, "both", "y")
        q = fit(train, cases, "both", "x")
        x, y = (np.array([getattr(d, f) for d in cases]) for f in ("x", "y"))
        r = x-q
        u, saved = gains(p, y, r * math.log(1.5))
        found = np.column_stack((own, p, q, u, saved))
        recorded = np.array([by_row[k][10:] for k in ids], float)
        largest = max(largest, abs(found-recorded).max())
        assert largest < 1e-9
        loss = -np.log(np.where(y, p, 1-p)).mean()
        slope = (r*(y-p)).mean()
        between = 0.
        for a, b in sorted({(d.a, d.b) for d in cases}):
            pick = np.array([d.a == a and d.b == b for d in cases])
            if pick.any():
                between += pick.mean()*r[pick].mean()*(y-p)[pick].mean()
        print(label, "N", len(ids), "loss", loss, "gain", saved.mean(),
              "slope within/between", slope-between, between)
        if g < 3:
            history = np.array([data[d.b].active[d.i-3:d.i] for d in cases])
            assert (history[:, 1:] == 0).all()
            print("excluding prior activity", (history[:, 0] == 0).sum(),
                  saved[history[:, 0] == 0].mean())
        else:
            scores.append([loss, slope, saved.mean()])
            pieces.append((p, y, r))
            initial = np.array([first_run(data[d.a], d.j) and first_run(data[d.b], d.i)
                                for d in cases])
            print("initial baseline n, starts, gain", initial.sum(), int(y[initial].sum()),
                  saved[initial].mean() if initial.any() else "NA")
        keep = stretches(data, cases, saved)
        first_null.append(first_check(cases, keep, own, p, q, saved))
        if g == 6:
            strongest(data, cases, p, y, r, saved)
    print("first transfer rotations >= actual", (np.mean(first_null[3:], axis=0) >= -1e-14).sum())
    print("Verified", len(rows), "rows, max discrepancy", largest)

    # Concavity gives an upper bound on the improvement at EVERY positive weight.
    loss, slope, saving = np.mean(scores, axis=0)
    cutoff = .01*loss/slope
    at_cut = np.array([gains(p, y, r*cutoff)[1].mean() for p, y, r in pieces])
    np.testing.assert_allclose([loss, saving, slope], [.41297787, .00998488, .02890554],
                               atol=5e-9, rtol=0)
    assert sum(score[2] > 0 for score in scores) == 1
    print("mean saving, slope, necessary weight, savings there", saving, slope, cutoff, at_cut)
    print("decision-weighted gain", np.average(np.array(scores)[:, 2],
                                                weights=[len(p) for p, _, _ in pieces]))
    assert slope > 0 and (at_cut < 0).sum() >= 2


def first_run(tag, index):
    start = int(np.argmax(tag.u))
    return start <= index and tag.u[start:index+1].all()


def stretches(data, cases, saved):
    """Retrospective checks. Reset at each shallow minute or loss of coverage."""
    deep, firsts, events = defaultdict(set), {}, Counter()
    bands = Counter()
    for i, d in enumerate(cases):  # ordered by original B row
        b = data[d.b]
        valid = b.u & (b.z >= 20) & np.isfinite(b.x)
        prior = slice(0, d.i)
        stretch = (d.b, int((~valid[prior]).sum()))
        deep[stretch].add(d.x)
        gap = (stretch, int(np.nansum(b.x[prior])))
        firsts.setdefault(gap, i)
        if d.y:
            events[stretch] += 1
            delta = b.z[d.i] - b.z[d.i-1]
            bands["descending" if delta > 10 else "rising" if delta < -10 else "level"] += 1
    mixed = {k for k in deep if len(deep[k]) == 2}
    keep = list(firsts.values())
    print("stretches/with both cues/with starts/starts in mixed", len(deep), len(mixed),
          len(events), sum(events[k] for k in mixed), "motion before starts", bands)
    print("first in gap", len(keep), "joint/marked/starts",
          int(sum(cases[j].x*cases[j].y for j in keep)),
          int(sum(cases[j].x for j in keep)), int(sum(cases[j].y for j in keep)),
          "saving", saved[keep].mean())
    return keep


def first_check(cases, take, own, p, q, saved):
    """Same predictions. Only the first eligible decision in each gap contributes."""
    sel = [cases[i] for i in take]
    x, y, later = (np.array([getattr(d, name) for d in sel]) for name in ("x", "y", "later"))
    own, p, q, s = own[take], p[take], q[take], saved[take]
    hit = y == 1
    own_gain = np.log(np.where(hit, p/own, (1-p)/(1-own))).mean() + s.mean()
    omit = (s.sum()-s)/(len(s)-1)
    ok = np.isfinite(later)
    future = gains(p[ok], y[ok], math.log(1.5)*(later[ok]-q[ok]))[1]
    print("first gain vs own", own_gain, "sum on starts/zeros", s[hit].sum(),
          s[~hit].sum(), "omit one", omit.min(), omit.max(), "worst omission B",
          sel[omit.argmin()].b, "row", sel[omit.argmin()].row)
    print("first common/observed/future", ok.sum(), s[ok].mean(), future.mean())
    rng = np.random.default_rng(20261220 + sel[0].group)
    r = np.zeros((999, len(s)))
    for a, b in sorted({(d.a, d.b) for d in sel}):
        ix = np.array([d.a == a and d.b == b for d in sel])
        diff = (x-q)[ix]
        choices = rng.integers(1, len(diff), len(r)) if len(diff) > 1 else np.zeros(len(r), int)
        r[:, ix] = np.stack([np.roll(diff, k) for k in choices])
    null = gains(p, y, math.log(1.5)*r)[1].mean(axis=1)
    print("first rotations >= actual", (null >= s.mean()-1e-14).sum(), "of 999")
    return null-s.mean()


def strongest(data, cases, p, y, residual, saved):
    # Exploratory. The first of four B intervals ends before the earliest possible cue.
    for d in cases:
        if d.y:
            steps = np.diff(data[d.b].z[d.i-4:d.i+1])
            trend = "down" if min(steps) > 10 else "up" if max(steps) < -10 else "mixed"
            a = data[d.a]
            last = d.j + int(d.rank[0] >= 60)  # remove the buffer for inspection only
            lag = data[d.b].t[d.i] - a.t[last] - 60
            assert a.u[last] and 0 <= lag < 60
            print("259 return", d.b, d.row, "four prior minutes", trend,
                  "A chosen/latest", a.row[d.j], a.row[last],
                  "latest lag/flag", round(lag, 1), int(a.x[last]))
    # All cyclic rotations, including both unshifted, on this pair.
    shifts = []
    for name in ("259a", "259b"):
        ix = np.array([d.a == name for d in cases])
        x = np.array([d.x for d in cases])[ix]
        print(name, "A starts, B starts, joint, total", int(x.sum()), int(y[ix].sum()),
              int(x @ y[ix]), sum(ix), "saving", saved[ix].mean())
        shifts.append([gains(p[ix], y[ix], np.roll(residual[ix], k)*math.log(1.5))[1].sum()
                       for k in range(ix.sum())])
    grid = np.add.outer(*shifts)/len(y)
    print("259 shifts >= actual", (grid >= saved.mean()-1e-12).sum(), "of", grid.size)
    for offset in (-2, -1, 0, 1, 2):
        x = []
        for d in cases:
            a, j = data[d.a], d.j + offset
            x.append(a.x[j] if 0 <= j < len(a.t) and a.u[j] else np.nan)
        ok = np.isfinite(x)
        delta = np.array(x) - [d.x for d in cases]
        gain = gains(p[ok], y[ok], (residual + delta)[ok]*math.log(1.5))[1]
        print("259 A flag offset, n, gain", offset, sum(ok), gain.mean())


if __name__ == "__main__":
    tags = records(Path(sys.argv[1]))
    audit(tags)
    check(tags, Path(sys.argv[2]))
