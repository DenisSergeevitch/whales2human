"""T-2729. Run python3 -I replay.py ROOT. Prints only summaries."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.stats import beta, rankdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import rank_range
from controls import controls
from gates import challenge
from runs import dm, gh, load, rosters, EXPOSURE, HERE, SUSPECT

SEED, N = 20261222, 4999


def values(group, field):
    return np.array([getattr(h, field) for h in group])


def blocks(dates):
    # Connect successive date codes within each year in the scored roster.
    out, last = {}, None
    for d in sorted(set(dates)):
        if last is None or d[:5] != last[:5] or int(d[5:]) - int(last[5:]) > 1:
            start = d
        out[d], last = start, d
    return out


def per_date(x, keys):
    out = defaultdict(list)
    for k, y in zip(keys, x):
        out[k].append(y)
    return np.array([np.mean(ys, axis=0) for ys in out.values()])


def trend(r):
    k = np.arange(r.shape[-1]) - (r.shape[-1]-1)/2
    w = r - ((r*k).sum(-1, keepdims=True) / (k@k))*k
    return w / np.maximum(w.std(-1, keepdims=True), 1e-9)


def ranks(x, mid):
    if not mid:
        return dm.ranks(x)
    r = rankdata(x)
    if not r.std():
        raise ValueError("midranks are constant")
    return (r-r.mean()) / r.std()


def replay(groups, field, memory, mid=False, flat=False, original=False):
    """Return tag scores alongside the tag's permutation draws."""
    rng = np.random.default_rng(SEED)
    if original:
        # T-1376 advanced this stream through two earlier targets.
        for _ in range(2):
            for v in groups.values():
                rng.permuted(np.tile(np.arange(len(v), dtype=float), (N, 1)), axis=1)
    out = {}
    for t, v in groups.items():
        x = values(v, field)
        if not np.isfinite(x).all():
            raise ValueError("compare on common complete tags")
        if not memory:
            near = gh.nearness(x)
            rate = np.array([h.buzz/(h.end-h.start)*3600 if h.whole else np.nan for h in v])
            ok = np.isfinite(rate) & np.isfinite(near)
            if ok.sum() < 4:
                continue
            x, y = rate[ok], ranks(near[ok], mid)
        r = ranks(x, mid)
        batch = np.vstack((r, rng.permuted(np.tile(r, (N, 1)), axis=1)))
        out[t] = dm.alike(trend(batch) if flat else batch) if memory else (batch*y).mean(-1)
    return out


def report(out, label, detail=False):
    each = np.array(list(out.values()))
    if not len(each) or not np.isfinite(each).all():
        raise ValueError("no finite comparison")
    dates = [t[:8] for t in out]
    daily = per_date(each, dates)
    obs, *draws = daily.mean(0)
    null = np.array(draws)
    p = (1+(null >= obs-1e-12).sum()) / (N+1)
    print(f"{label:23} tags {len(each):2} dates {len(daily):2} {obs:+.6f} vs {null.mean():+.6f} p={p:.4f}")
    if detail:
        mapping = blocks(dates)
        linked = per_date(daily, [mapping[d] for d in dict.fromkeys(dates)])
        left = [per_date(np.delete(each[:, 0], i), dates[:i]+dates[i+1:]).mean()
                for i in range(len(each))]
        print(f"  omit tag {min(left):+.4f}..{max(left):+.4f}")
        for name, g in (("date", daily), ("block", linked)):
            loo = (g[:, 0].sum()-g[:, 0])/(len(g)-1)
            print(f"  {len(g)} {name}s {g[:, 0].mean():+.4f}, omit {loo.min():+.4f}..{loo.max():+.4f}")
    return null


def forecasts(groups, field, describe=True):
    x, y, tag, target = [], [], [], []
    for t, v in groups.items():
        d = values(v, field)
        for k in range(2, len(d)):
            x.append([1, t.startswith(dm.cs.NORWAY), d[:k].mean(), d[k-1]])
            y.append(d[k])
            tag.append(t)
            target.append(k)
    ids, count = np.unique(tag, return_inverse=True)[1], Counter(tag)
    w = 1/np.sqrt([count[t] for t in tag])
    y, x = np.array(y), np.array(x)
    pred = np.empty((len(y), 2))
    for i in np.unique(ids):
        train = ids != i
        for j in range(2):
            design = x[:, :3+j]
            coef = np.linalg.lstsq(design[train]*w[train, None], y[train]*w[train], rcond=None)[0]
            pred[~train, j] = design[~train] @ coef
    mse = per_date((pred-y[:, None])**2, tag)
    gain = 1 - mse[:, 1].mean()/mse[:, 0].mean()
    if not describe:
        return gain
    # Post hoc: re-train every held-out fold after dropping one date.
    omit = {t: forecasts({u: v for u, v in groups.items() if u != t}, field, False)
            for t in groups}
    print("  leave-date-out refit gain range", round(min(omit.values()), 5),
          round(max(omit.values()), 5), "negative", sum(x < 0 for x in omit.values()),
          "worst", min(omit, key=omit.get))
    print(f"{field} forecast n={len(y)}, RMSE {np.sqrt(mse.mean(0))}, MSE gain {gain:.5f},",
          "better dates", (mse[:, 1]<mse[:, 0]).sum(), "of", len(mse))
    return list(zip(tag, target, y, *pred.T)), mse


def summary(seq):
    print(len(seq), Counter(h.status for h in seq),
          "forced deep", sum(h.lo >= 200 for h in seq), "forced shallow", sum(h.hi < 200 for h in seq),
          "median width", round(np.median([h.hi-h.lo for h in seq if h.status == "ok"]), 4))


def pressure(seq):
    def table(key, pin):
        data = (HERE.parent/key).read_bytes()
        if hashlib.sha256(data).hexdigest() != pin:
            raise ValueError(key)
        return csv.DictReader(data.decode().splitlines())

    on = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
          for r in table("behaviour-labels/deployments.csv",
                         "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")}
    bad = defaultdict(list)
    for r in table("pressure-faults/faults.csv",
                   "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2"):
        bad[r["tag"]].append((float(r["start_s"])-1, float(r["end_s"])+1))

    def clean(h):  # Post hoc attachment and fault masks. Do not refit the tag check.
        key = h.tag[:9]
        a, b = on[key]
        return (a <= h.start and h.end < b and
                not any(h.start <= end and h.end >= start for start, end in bad[key]))

    covered = [h for h in seq if np.isfinite(h.pressure)]
    keep = [h for h in covered if h.error <= 2]
    print("S06 covered", len(covered), "passing tag check", len(keep))
    print("S06 near gate (within 100 m)", sum(abs(h.pressure-200) <= 100 for h in keep))
    flagged = [h for h in keep if h.outside]
    print("post hoc mark discrepancies, compared, spans, tags", sum(h.outside for h in keep),
          sum(h.compared for h in keep), len(flagged), len({h.tag for h in flagged}))
    for label, rows in [("main", keep), ("drop four", [h for h in keep if h.tag not in SUSPECT]),
                        ("post hoc masks", [h for h in keep if clean(h)])]:
        ids = [h.tag for h in rows]
        err = abs(np.column_stack([values(rows, m) for m in ("all", "usual", "minute", "linear")])
                  - values(rows, "pressure")[:, None])
        e = per_date(err, ids)
        # Post hoc. Average tag improvements within date, then drop dates.
        by_day = per_date(e[:, 0]-e[:, -1], [t[:8] for t in dict.fromkeys(ids)])
        omit = (by_day.sum()-by_day)/(len(by_day)-1)
        print("  all minus time, better dates", (by_day>0).sum(),
              "mean", round(by_day.mean(), 5), "omit", np.round([omit.min(), omit.max()], 5))
        good = [h for h in rows if h.status == "ok"]
        hit = [h.lo <= h.pressure <= h.hi for h in good]
        print(label, len(rows), len(e), len(set(t[:8] for t in ids)), "tag MAE", e.mean(0).round(5),
              "better than all", (e[:, -1] < e[:, 0]).sum(), "inside", sum(hit), "/", len(hit),
              "equal tag", round(per_date(hit, [h.tag for h in good]).mean(), 5))
    return keep


def certify(groups, basic):
    limits = np.array([rank_range(values(g, "lo"), values(g, "hi")) for g in groups.values()])
    lo, hi, _ = limits.mean(0)
    null = np.mean(list(basic.values()), 0)[1:]
    k = int((null >= lo-1e-12).sum())
    upper = beta.ppf(.99, k+1, N-k) if k < N else 1
    print(f"outer {lo:+.9f}..{hi:+.9f}, exact searches {int(limits[:, 2].sum())},",
          f"tail {k}/{N}, upper {upper:.7f}, pass {upper <= .05/3}")
    return limits


def local_check(groups, basic, limits):
    """Post hoc. Check certificate leverage and orientations of adjacent pairs."""
    margins = np.array(list(basic.values()))[:, 1:] - limits[:, :1]
    worst, tag = max((((margins.sum(0)-m >= -1e-9).sum(), t)
                      for t, m in zip(groups, margins)))
    print("worst omission", tag, worst, "upper", round(beta.ppf(.99, worst+1, N-worst), 6))
    relaxed = limits[:, 0].copy()
    for i, group in enumerate(groups.values()):
        flagged = np.array([h.error <= 2 and h.outside > 0 for h in group])
        if flagged.any():
            relaxed[i] = rank_range(np.where(flagged, 0., values(group, "lo")),
                                    np.where(flagged, np.inf, values(group, "hi")))[0]
            # Also try an empirical finite allowance on the same tag.
            # Adding m metres of tolerance widens either cone by at most m.
            pad = max(h.padding for h in group)
            widened = rank_range(values(group, "lo")-pad, values(group, "hi")+pad)[0]
            print("free extra ranks", int(flagged.sum()), "on", group[0].tag,
                  "marks", sum(h.outside for h in group), "finite padding", round(pad, 5),
                  "tag lower change", round(widened-limits[i, 0], 6))
    k = (np.mean(list(basic.values()), 0)[1:] >= relaxed.mean()-1e-12).sum()
    print("relaxed score bound", round(relaxed.mean(), 6), "tail", k,
          "upper", round(beta.ppf(.99, k+1, N-k), 7) if k < N else 1.)
    for start in (0, 1):
        rng = np.random.default_rng(20261224)
        made, obs = [], []
        for group in groups.values():
            r = dm.ranks([values(group, f) for f in ("all", "linear")])
            n = len(group)
            j = np.arange(start, n-1, 2)
            flips = rng.integers(2, size=(49999, len(j)))
            idx = np.tile(np.arange(n), (len(flips), 1))
            idx[:, j] += flips
            idx[:, j+1] -= flips
            obs.append(dm.alike(r))
            made.append(dm.alike(r[:, idx]))
        hits = (np.mean(made, 0) >= np.mean(obs, 0)[:, None]-1e-12).sum(1)
        print("local swaps offset", start, "all, linear p", (1+hits)/50000)


def main(runs, singles):
    seq = [h for group in runs.values() for h in group]
    summary(seq)
    print("duration dates", len({h.tag[:8] for h in seq}))
    print("gate old, in, out, forced in, forced out", sum(h.gate for h in seq),
          sum(not h.gate and h.linear >= 200 for h in seq),
          sum(h.gate and not h.linear >= 200 for h in seq),
          sum(not h.gate and h.lo >= 200 for h in seq), sum(h.gate and h.hi < 200 for h in seq))
    covered = pressure(seq)
    exposed = set(EXPOSURE.read_text().split())
    fixed, changed = rosters(runs, singles), rosters(runs, singles, True)
    print("shared hunts", sum(h in fixed[1].get(t, []) for t, v in fixed[0].items() for h in v))
    for i, (groups, other) in enumerate(zip(fixed, changed)):
        memory = i == 0
        old = "all" if memory else "usual"
        print("T-1376" if memory else "T-1387")
        def keys(panel):
            return {(t, h.block) for t in panel for h in panel[t] if h.whole}

        print("whole added/removed", len(keys(other)-keys(groups)), len(keys(groups)-keys(other)))
        for panel, name in [(groups, "fixed"), (other, "time gate")]:
            rows = [h for v in panel.values() for h in v]
            print(name, "whole", sum(h.whole for h in rows), "all", len(rows))
            if not memory:
                print("usable pairs", sum(h.whole for v in panel.values() for h in v[:-1]))
            for f in (old, "linear"):
                result = replay(panel, f, memory, original=memory and f == old and panel is groups)
                report(result, f, panel is groups)
                if memory and f == old and panel is groups:
                    basic = result
        for f in ("usual" if memory else "all", "minute"):
            report(replay(groups, f, memory), f)
        for f in (old, "linear"):
            report(replay(groups, f, memory, mid=True), "mid "+f)
            if memory:
                report(replay(groups, f, True, flat=True), "refit trend "+f)
                forecasts(groups, f)
            for label, drop in [("drop listed", exposed), ("north", {t for t in groups if not t.startswith(dm.cs.NORWAY)}),
                                ("other", {t for t in groups if t.startswith(dm.cs.NORWAY)})]:
                report(replay({t: g for t, g in groups.items() if t not in drop}, f, memory), label+" "+f)
    memory = fixed[0]
    rows = [h for group in memory.values() for h in group]
    summary(rows)
    print("S06 overlap by study", [sum(h in covered for v in g.values() for h in v) for g in fixed])
    overlap = [v for v in memory.values() if all(h in covered for h in v)]
    print("post hoc complete tags in S06", len(overlap), "changed order vs pressure (all, time)",
          [sum(not np.array_equal(np.argsort(values(v, f)), np.argsort(values(v, "pressure")))
               for v in overlap) for f in ("all", "linear")])
    print("all vs time sorted-order changes", sum(
        not np.array_equal(np.argsort(values(g, "linear")), np.argsort(values(g, "all")))
        for g in memory.values()))
    if len(memory) != 43 or abs(np.mean(list(basic.values()), 0)[0] - .13565653372) > 1e-9:
        raise ValueError("original score did not reproduce")
    limits = certify(memory, basic)
    controls([len(v) for v in memory.values()], np.mean(list(basic.values()), 0)[1:])
    local_check(memory, basic, limits)
    challenge(runs, singles)
    return basic, limits


if __name__ == "__main__":
    main(*load(Path(sys.argv[1])))
