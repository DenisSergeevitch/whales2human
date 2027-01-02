"""POST HOC after the second review (26 December 2026). Written after every other output of this folder was known.
Nothing here is part of plan.md and nothing here changes the line that the frozen rule printed in result.txt.
It asks what that line depends on.

Set D to the data folder, then
python3 -I experiments/caller-click-ascent/climb_checks.py --data "$D" --out experiments/caller-click-ascent/climb_checks.txt --out134 experiments/caller-click-ascent/result_with_134a.txt

Rows come from the frozen row builder (score.rows_for_tag). Fits use Newton steps on the frozen objective.
P1  How many event rows have a whale that is already climbing? Climbing = 30 s vertical speed below -0.35 m/s,
    the screen of T-1420 (experiments/caller-ascent-plan.md, "not-already-ascending guard").
P2  Where the published held-out gain comes from: rows already climbing against the rest, frozen fit.
P3  Both models refitted on the rows not yet climbing, and on the rows already climbing. Other cuts.
P4  The outcome moved to the beginning of the final rise: from A backwards while the next 30 s rise faster than 0.35 m/s.
P5  sw16_134a put back. Depth agreement after a linear fit, the frozen scorer with EXCLUDED emptied and nothing else
    changed (written to --out134), 20 bootstrap seeds, one run with 200,000 resamples.
P6  The clock of sw15_091a: the sensor record skips 11.23 s at 6,432 s (theories/failed/next-click.md), the clicks do not.
    11.23 s are taken off its later click times. The same page finds clicks and sensors of sw15_078c in step on both sides
    of its own skip, so 078c is left alone; shifts of 9, 11.23 and 17 s after 16,346 s are shown as a sensitivity.
P7  Movement rivals that can bend: hinge terms at the development 10, 25, 50, 75 and 90 % points of each feature.
P8  Changes combined.
Only counts, gains and model summaries are printed. No click time and no click depth is written.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import score as S  # noqa: E402

UP = -0.35  # m/s, T-1420
TAG = "sw16_134a"
EXTRA = ["vz10", "vz60", "vz180", "zsd60", "dpitch"]  # the richer set of robust.py
LAST5 = ["vz5", "pitch5"]
CACHE = {}
_load = C.load_record


def cached(data, tag):
    if tag not in CACHE:
        CACHE[tag] = _load(data, tag)
    return CACHE[tag]


C.load_record = cached


def shifted(t, at, by):
    """click times put on a sensor clock that skips `by` seconds at `at`; clicks inside the skip have no sensor second"""
    return np.concatenate([t[t < at], t[t >= at + by] - by])


def build(data, clall, tags, fix91=False, fix78=0.0):
    rows = []
    for tag in tags:
        t = clall[C.TAGS[tag]][0]
        if fix91 and tag == "sw15_091a":
            t = shifted(t, 6432.0, 11.23)
        if fix78 and tag == "sw15_078c":
            t = shifted(t, 16346.0, fix78)
        new = S.rows_for_tag(data, tag, (t, None), [])
        z, th = CACHE[tag]["z"], CACHE[tag]["pitch"]
        for r in new:
            k, s = r["t"], int(r["dive"].split(":")[1])
            a60, a180 = max(s, k - 60), max(s, k - 180)
            r.update(vz5=(z[k] - z[k - 5]) / 5, vz10=(z[k] - z[k - 10]) / 10, vz60=(z[k] - z[a60]) / max(k - a60, 1),
                     vz180=(z[k] - z[a180]) / max(k - a180, 1), zsd60=float(np.std(z[a60:k + 1])),
                     pitch5=float(np.mean(th[k - 4:k + 1])),
                     dpitch=float(np.mean(th[k - 9:k + 1]) - np.mean(th[k - 29:k - 9])))
        rows += new
    return rows


def newton(X, y, w):
    X = np.column_stack([np.ones(len(X)), X])
    P = np.eye(X.shape[1]) * 2 * S.LAM
    P[0, 0] = 0

    def obj(b):
        e = X @ b
        return w @ (np.logaddexp(0, e) - y * e) + b @ P @ b / 2
    b = np.zeros(X.shape[1])
    f = obj(b)
    for _ in range(200):
        p = 1 / (1 + np.exp(-(X @ b)))
        step = np.linalg.solve(X.T @ (X * (w * p * (1 - p))[:, None]) + P, X.T @ (w * (p - y)) + P @ b)
        k = 1.0
        while obj(b - k * step) > f + 1e-12 and k > 1e-6:
            k /= 2
        b = b - k * step
        f = obj(b)
        if np.abs(step).max() < 1e-9:
            return b
    raise RuntimeError("Newton did not converge")


def hinges(cols, train):
    T = S.table(train, cols)
    knots = np.quantile(T, [0.10, 0.25, 0.50, 0.75, 0.90], axis=0)

    def f(rows):
        X = S.table(rows, cols)
        return np.hstack([X] + [np.maximum(X - k, 0) for k in knots])
    return f


def linear(cols):
    return lambda rows: S.table(rows, cols)


def compare(train, test, base):
    """row losses of rival and rival + pace on test, both fitted on train; coefficient of pace"""
    fill = float(np.nanmedian([r["C2_pace"] for r in train]))
    ytr, yte, w = S.table(train, ["y"]).ravel(), S.table(test, ["y"]).ravel(), S.weights(train)
    out, coef = [], None
    for full in (False, True):
        def mat(rows):
            X = base(rows)
            if full:
                c = S.table(rows, ["C2_pace"])
                X = np.hstack([X, np.where(np.isnan(c), fill, c)])
            return X
        Xtr, Xte = mat(train), mat(test)
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd[sd == 0] = 1
        b = newton((Xtr - mu) / sd, ytr, w)
        e = b[0] + ((Xte - mu) / sd) @ b[1:]
        out.append(np.logaddexp(0, e) - yte * e)
        coef = b[-1]
    return out[0], out[1], coef


def per_dive(rows, v):
    d = {}
    for r, x in zip(rows, v):
        d.setdefault(r["dive"], []).append(x)
    return {k: float(np.mean(x)) for k, x in d.items()}


def interval(diff, seed=0, n=2000):
    """the two-stage bootstrap of score.py"""
    by = {}
    for d in sorted(diff):
        by.setdefault(d[:8], []).append(d)
    dates = sorted(by)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        pick = []
        for d in rng.choice(dates, len(dates)):
            pick += list(rng.choice(by[d], len(by[d])))
        out.append(np.mean([diff[x] for x in pick]))
    return np.percentile(out, [2.5, 97.5])


def fine_bound(diff, n=200000, seed=0):
    """lower 2.5 % point of the same two-stage bootstrap with many more resamples"""
    by = {}
    for d in sorted(diff):
        by.setdefault(d[:8], []).append(diff[d])
    groups = [np.array(v) for _, v in sorted(by.items())]
    rng = np.random.default_rng(seed)
    total, count = np.zeros(n), np.zeros(n)
    for _ in groups:
        c = rng.integers(0, len(groups), n)
        for i, g in enumerate(groups):
            k = np.flatnonzero(c == i)
            total[k] += g[rng.integers(0, len(g), (len(k), len(g)))].sum(1)
            count[k] += len(g)
    return np.percentile(total / count, 2.5)


def by_date(diff):
    d = {}
    for k, v in diff.items():
        d.setdefault(k[:8], []).append(v)
    return {k: float(np.mean(v)) for k, v in sorted(d.items())}


def parts(rows):
    return [r for r in rows if r["dev"]], [r for r in rows if not r["dev"]]


def describe(name, rows, base, lodo=False):
    dev, held = parts(rows)
    a, b, coef = compare(dev, held, base(dev))
    diff = per_dive(held, a - b)
    lo, hi = interval(diff)
    dates = by_date(diff)
    line = (f"{name}: rival {np.mean(list(per_dive(held, a).values())):.5f}, gain {np.mean(list(diff.values())):+.5f} "
            f"({lo:+.5f} to {hi:+.5f}), {len(diff)} dives, {sum(r['y'] for r in held)} events, "
            f"dates above 0: {sum(v > 0 for v in dates.values())} of {len(dates)}, coefficient {coef:+.3f}")
    if lodo:
        g = []
        for d in sorted({r["date"] for r in dev}):
            tr, te = [r for r in dev if r["date"] != d], [r for r in dev if r["date"] == d]
            u, v, _ = compare(tr, te, base(tr))
            g.append(np.mean(list(per_dive(te, u - v).values())))
        line += f"; development leave-one-date-out gain {np.mean(g):+.5f}"
    return line, diff


def lin7(_):
    return linear(S.RIVAL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--out134", required=True)
    a = ap.parse_args()
    data = Path(a.data).expanduser()
    clall = C.read_clall(data)
    kept = [t for t in C.TAGS if t not in S.EXCLUDED]
    L = ["# POST HOC after the second review. Not in the plan. The frozen output stays in result.txt."]
    say = L.append
    rows = build(data, clall, kept)
    dev, held = parts(rows)
    say(f"P0 rows: development {len(dev)}, held out {len(held)}")
    line, diff5 = describe("P0 published comparison", rows, lin7, lodo=True)
    say(line)

    say(f"# P1 already climbing (30 s vertical speed below {UP} m/s)")
    for name, rs in (("development", dev), ("held out", held)):
        ev, no = [r for r in rs if r["y"]], [r for r in rs if not r["y"]]
        up = lambda x: 100 * np.mean([r["vz"] < UP for r in x])  # noqa: E731
        lead = []
        for d in sorted({r["dive"] for r in rs}):
            r = next(x for x in rs if x["dive"] == d)
            z, s, t = CACHE[r["tag"]]["z"], int(d.split(":")[1]), r["A"]
            while t - 30 > s and (z[t] - z[t - 30]) / 30 < UP:
                t -= 1
            lead.append(r["A"] - t)
        say(f"P1 {name}: event rows climbing {up(ev):.1f}% of {len(ev)}; other rows climbing {up(no):.1f}% of {len(no)}; "
            f"steady climb before the plan's start A: median {np.median(lead):.0f} s; "
            f"event rows, median depth / maximum so far {np.median([r['relz'] for r in ev]):.3f}")

    say("# P2 where the published held-out gain comes from (frozen fit)")
    u, v, _ = compare(dev, held, linear(S.RIVAL))
    w = S.weights(held)
    up = np.array([r["vz"] < UP for r in held])
    c = w * (u - v)
    say(f"P2 rows climbing: {100 * w[up].sum() / w.sum():.1f}% of the weight, {100 * c[up].sum() / c.sum():.1f}% of the gain")
    for name, k in (("not yet climbing", ~up), ("already climbing", up)):
        diff = per_dive([r for r, q in zip(held, k) if q], (u - v)[k])
        lo, hi = interval(diff)
        dt = by_date(diff)
        say(f"P2 frozen fit on rows {name}: gain {np.mean(list(diff.values())):+.5f} ({lo:+.5f} to {hi:+.5f}), {len(diff)} dives, "
            f"dates above 0: {sum(x > 0 for x in dt.values())} of {len(dt)}")

    say("# P3 both models refitted on one kind of row")
    line, _ = describe("P3 not yet climbing", [r for r in rows if r["vz"] >= UP], lin7, lodo=True)
    say(line)
    line, _ = describe("P3 already climbing", [r for r in rows if r["vz"] < UP], lin7)
    say(line)
    for cut in (-0.2, -0.5, -0.7):
        line, _ = describe(f"P3 rows at or above {cut} m/s", [r for r in rows if r["vz"] >= cut], lin7)
        say(line)

    say("# P4 outcome = beginning of the final rise")

    def moved(rs):
        start, out = {}, []
        for r in rs:
            d = r["dive"]
            if d not in start:
                z, s, t = CACHE[r["tag"]]["z"], int(d.split(":")[1]), r["A"]
                while t > s + 30 and (z[min(t + 30, len(z) - 1)] - z[t]) / 30 < UP:
                    t -= 1
                start[d] = t
            if r["t"] < start[d]:
                out.append(dict(r, y=int(start[d] - r["t"] <= C.HORIZON)))
        return out
    line, _ = describe("P4 beginning of the final rise", moved(rows), lin7, lodo=True)
    say(line)

    say(f"# P5 {TAG} put back")
    rec = cached(data, TAG)
    t, z = clall[C.TAGS[TAG]]
    d = C.depth_at(rec, t)
    ok = np.isfinite(d)
    k, m = np.polyfit(d[ok], z[ok], 1)
    say(f"P5 listed depth against S06 depth: correlation {np.corrcoef(d[ok], z[ok])[0, 1]:.5f}, slope {k:.4f}, intercept {m:+.2f} m; "
        f"median difference {np.median(z[ok] - d[ok]):+.2f} m, median |residual| after the linear fit {np.median(np.abs(z[ok] - k * d[ok] - m)):.2f} m")
    best = []
    for off in np.arange(-60, 60.5, 1.0):
        q = C.depth_at(rec, t + off)
        g = np.isfinite(q)
        kk, mm = np.polyfit(q[g], z[g], 1)
        best.append((float(np.median(np.abs(z[g] - kk * q[g] - mm))), off))
    say(f"P5 offset with the smallest residual after a linear fit, -60 to +60 s in 1 s steps: {min(best)[1]:+.0f} s ({min(best)[0]:.2f} m)")
    old, argv = S.EXCLUDED, sys.argv
    S.EXCLUDED = {}
    sys.argv = ["score.py", "--data", str(data), "--out", a.out134]
    try:
        S.main()
    finally:
        S.EXCLUDED, sys.argv = old, argv
    out = Path(a.out134)
    txt = out.read_text()
    out.write_text(f"# POST HOC, not the frozen result: score.py with EXCLUDED emptied, so {TAG} is scored. Written by climb_checks.py.\n" + txt)
    say("P5 frozen scorer with the tag: " + next(x for x in txt.splitlines() if x.startswith("two-stage")))
    say("P5 frozen scorer with the tag: " + next(x for x in txt.splitlines() if x.startswith("VERDICT")))
    rows6 = build(data, clall, list(C.TAGS))
    line, diff6 = describe("P5 with the tag", rows6, lin7)
    say(line)
    own = [v for k_, v in diff6.items() if k_.startswith(TAG)]
    say(f"P5 the tag alone: gain {np.mean(own):+.5f}, {len(own)} dives, {sum(x > 0 for x in own)} above 0")
    lows = [interval(diff6, seed=s)[0] for s in range(20)]
    say(f"P5 lower bound over bootstrap seeds 0 to 19: {min(lows):+.5f} to {max(lows):+.5f}, below 0 for {sum(x < 0 for x in lows)} of 20")

    say(f"P5 lower bound with 200,000 resamples: {fine_bound(diff6):+.6f} with the tag, {fine_bound(diff5):+.6f} without it")

    say("# P6 clock of sw15_091a")
    rec = cached(data, "sw15_091a")
    t, z = clall["sw15_091a"]
    late = t > 6500
    med = lambda off: np.nanmedian(np.abs(C.depth_at(rec, t[late] + off) - z[late]))  # noqa: E731
    say(f"P6 listed depth against S06 depth after 6,500 s: median |difference| {med(0):.2f} m on the record's own seconds, "
        f"{med(-11.23):.2f} m with 11.23 s taken off. The listed depths were read from the faulty record, so they cannot show the fault")
    fixed = build(data, clall, kept, fix91=True)
    line, _ = describe("P6 091a repaired", fixed, lin7, lodo=True)
    say(line)
    for by in (9.0, 11.23, 17.0):
        line, _ = describe(f"P6 091a repaired and 078c shifted by {by:g} s", build(data, clall, kept, fix91=True, fix78=by), lin7, lodo=True)
        say(line)

    say("# P7 movement rivals that can bend (091a repaired)")
    for name, cols, bend in (("linear, 7 features", S.RIVAL, False), ("hinges, 7 features", S.RIVAL, True),
                             ("linear, 7 + robust.py's 5", S.RIVAL + EXTRA, False), ("hinges, 7 + 5", S.RIVAL + EXTRA, True),
                             ("hinges, 7 + 5 + speed and pitch of the last 5 s", S.RIVAL + EXTRA + LAST5, True)):
        base = (lambda tr, c_=cols: hinges(c_, tr)) if bend else (lambda tr, c_=cols: linear(c_))
        line, _ = describe(f"P7 {name}", fixed, base, lodo=True)
        say(line)

    say("# P8 combined")
    both = build(data, clall, list(C.TAGS), fix91=True)
    line, _ = describe(f"P8 091a repaired, {TAG} put back", both, lin7, lodo=True)
    say(line)
    line, _ = describe("P8 091a repaired, not yet climbing", [r for r in fixed if r["vz"] >= UP], lin7, lodo=True)
    say(line)
    line, _ = describe(f"P8 091a repaired, {TAG} put back, not yet climbing", [r for r in both if r["vz"] >= UP], lin7, lodo=True)
    say(line)
    line, _ = describe(f"P8 091a repaired, {TAG} put back, already climbing", [r for r in both if r["vz"] < UP], lin7)
    say(line)
    bend = lambda tr: hinges(S.RIVAL, tr)  # noqa: E731
    line, _ = describe(f"P8 091a repaired, {TAG} put back, hinges on 7 features", both, bend, lodo=True)
    say(line)
    line, _ = describe("P8 091a repaired, not yet climbing, hinges on 7 features", [r for r in fixed if r["vz"] >= UP], bend)
    say(line)
    line, _ = describe("P8 091a repaired, already climbing, hinges on 7 features", [r for r in fixed if r["vz"] < UP], bend)
    say(line)
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
