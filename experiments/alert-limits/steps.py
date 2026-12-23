"""Exact piecewise Brier optimization for #73, including clipping and exchanges."""
import sys
from fractions import Fraction as F
from itertools import combinations, pairwise, product
from math import prod, comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import DAYS, clip, forecasts, groups, load, panel, score, write

FIX = F(1, 10)
TARGET = F(1, 200)


def assigned(rows, x, quota):
    """Maximize over answers at one step with frozen issued probabilities."""
    if quota is None:
        return rows
    def move(f):
        _, p, d, _ = f
        return clip(p+x*d)-p
    selected = set()
    for segment in groups(rows, lambda f: quota(f[0])).values():
        k = sum(r.y for r, *_ in segment)
        selected.update(r.ids for r, *_ in sorted(segment, key=move, reverse=True)[:k])
    return [(r._replace(y=int(r.ids in selected)), p, d, w) for r, p, d, w in rows]


def gain(rows, x):
    return sum(w*((r.y-p)**2-(r.y-clip(p+d*x))**2) for r, p, d, w in rows)


def best(rows, quota=None, limit=None, certify=False):
    # A row's move is a ray d*x followed by the constant (A-p).
    # Two displacements change order only where a ray hits another's cap.
    cuts = {F(0)} | {(r.flag-p)/d for r, p, d, w in rows}
    if quota:
        for block in groups(rows, lambda f: quota(f[0])).values():
            for (r, p, d, _), (s, q, e, _) in product(block, repeat=2):
                v = (r.flag-p)/e
                if (r.flag-p)/d < v < (s.flag-q)/e:
                    cuts.add(v)
    if limit is not None:
        cuts = {x for x in cuts if x < limit} | {limit}
    top, step = F(0), F(0)
    for lo, hi in pairwise(sorted(cuts)):
        mid = (lo+hi)/2
        temp = assigned(rows, mid, quota)
        # On this interval G(x) = c + b*x - a*x*x, including clipped constants.
        a = b = c = F(0)
        for r, p, d, w in temp:
            if (r.flag-p)/d <= mid:
                c += w*((r.y-p)**2-(r.y-r.flag)**2)
            else:
                a += w*d*d
                b += 2*w*(r.y-p)*d
        x = min(hi, max(lo, b/(2*a))) if a else lo
        value = c+b*x-a*x*x
        if certify:
            # Negative derivative out of zero, then negative everywhere,
            # including the endpoint of the last (constant thereafter) piece.
            assert (lo == 0 and b < 0 and value == 0) or (lo > 0 and value < 0)
        if value > top:
            top, step = value, x
    assert gain(assigned(rows, step, quota), step) == top
    return step, top, len(cuts)-1


def partial_profiles(block):
    by_h = groups(block, lambda r: r.h)
    k = sum(r.y for r in block)
    options = []
    for parts in product(*(range(min(len(b), k)+1) for b in by_h.values())):
        if sum(parts) != k:
            continue
        # At fixed number per stratum, alerts take precedence at every step.
        opt = []
        for b, n in zip(by_h.values(), parts):
            for j, r in enumerate(sorted(b, key=lambda r: -r.flag)):
                opt.append(r._replace(y=int(j < n)))
        options.append(opt)
    return options


def certify_reduced(rows, primary=True):
    reduced = [r for r in rows if r.day != "061b"]
    days = list(groups(reduced, lambda r: r.day).values())
    profiles, segments = 0, 0
    for profile in product(*(partial_profiles(b) for b in days)):
        ranked = list(forecasts(sum(profile, [])))
        _, top, pieces = best(ranked, certify=True)
        assert top == 0
        profiles += 1
        segments += pieces
    print("exact deletion profiles, intervals, constant tails", profiles, segments, profiles)
    if primary:
        assert (profiles, segments) == (36, 474)
    # Now also regenerate every later stratum bit that directly copies an
    # earlier outcome. Unlinked history bits and eligibility stay as observed.
    options = [list(combinations([r.ids[4] for r in b], sum(r.y for r in b))) for b in days]
    changes = []
    for picks in product(*options):
        ones = set().union(*picks)
        labels = {(r.ids[2], r.ids[4]): int(r.ids[4] in ones) for r in reduced}
        revised = []
        for r in reduced:
            bit = labels.get(r.ids[1:3], r.h[0])
            revised.append(r._replace(y=int(r.ids[4] in ones), h=(bit, *r.h[1:])))
        trial = list(forecasts(revised))
        x, top, pieces = best(trial, certify=True)
        changes.append((top, x, sum(a.h != b.h for a, b in zip(revised, reduced)), gain(trial, FIX)))
    print("reissued", len(changes), "positive", sum(t > 0 for t, *_ in changes),
          "max", float(max(changes)[0]), "max changed strata", max(q[2] for q in changes),
          "best at .10", float(max(q[3] for q in changes)))


def summarize(rows, label):
    rec = list(forecasts(rows))
    b, a, g, s = score(rec)
    x, top, _ = best(rec)
    free = [(r._replace(y=r.flag), p, d, w) for r, p, d, w in rec]
    col = dict(panel=label, cases=len(rows), flags=sum(r.flag for r in rows), changes=sum(r.y for r in rows),
               brier=b, update=a, gain=g, shift=s, step=float(x), maximum=float(top),
               free_at_fixed=float(gain(free, FIX)))
    for name, quota in (("daily", lambda r: r.day), ("cell", lambda r: (r.day, r.h))):
        y, cap, _ = best(rec, quota)
        col[name+"_fixed"] = float(gain(assigned(rec, FIX, quota), FIX))
        col[name+"_max"] = float(cap)
        col[name+"_step"] = float(y)
    return col


def report(source, out):
    out.mkdir(exist_ok=True, parents=True)
    recs = load(source)
    rows, issued, audit = panel(recs)
    print("issued", len(issued), dict(audit))
    assert len({r.ids[4] for r in rows}) == len(rows) == 89 and not any(r.disputed for r in rows)
    full = list(forecasts(rows))
    refs = [(r.ids[2], r.ids[4]) for r in rows]
    print("history copies", sum(r.ids[1:3] in refs for r in rows))
    groups_day = groups(full, lambda f: f[0].day)
    daily = []
    for day, subset in groups_day.items():
        subset = [(r, p, d, w*len(groups_day)) for r, p, d, w in subset]
        base, aug, direct, shifted = score(subset)
        d = dict(tag=day, n=len(subset), flags=sum(r.flag for r,*_ in subset),
                 events=sum(r.y for r,*_ in subset), history=base, updated=aug,
                 gain=direct, rotation=shifted)
        for key, limit in (("s", FIX), ("unit", F(1)), ("free", None)):
            x, v, _ = best(subset, limit=limit)
            d[key+"_step"], d[key+"_max"] = float(x), float(v)
        daily.append(d)
    write(out/"dates.csv", daily)
    panels = [summarize(rows, "observed"), summarize([r for r in rows if not r.overlap], "no_overlap")]
    panels.extend(summarize([r for r in rows if r.day != d], "omit_"+d) for d in DAYS)
    write(out/"fixed.csv", panels)
    for key in ("s_max", "unit_max", "free_max"):
        print("day-adaptive", key, sum(d[key] for d in daily)/len(daily))
    for flag in (0, 1):
        print("contribution", flag, float(gain([f for f in full if f[0].flag == flag], FIX)))
    print("assignments", prod(comb(d["n"], d["events"]) for d in daily))
    certify_reduced(rows)


if __name__ == "__main__":
    report(*map(Path, sys.argv[1:]))
