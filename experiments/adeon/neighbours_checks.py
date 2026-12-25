"""What the review of the neighbour-clicks test asked for. Everything here was written after its score.

    python3 neighbours_checks.py tracks.pkl [tracks.pkl ...] [--draws 5] [--jobs 4] [--recordings recordings.csv]
                                 [--days days.csv --bins bins.csv]
    python3 neighbours_checks.py --days neighbours-days.csv --bins neighbours-bins.csv         the scores again from the tables

1  Each deployment alone.
2  Pauses against one whale's record slid along the other's, as the page had said. pause_test() assumed a constant pause rate instead.
3  Effects planted in the recipient's click times or track, before the tracker's output reaches any test. The planted truth uses ranges
   that are wrong by a constant 10 to 20% per whale and by a slow drift, so the test does not know where the whales really are."""
import argparse
import multiprocessing
import warnings

import numpy as np

import neighbours as N

DATA = []
SLIDES = np.r_[-120:-10:5.0, 15:125:5.0]


def pause_slide(data, copy=0.0, seed=0):
    """Pauses of B in the 10 s after a pause of A, and after the same moments slid by 15 to 120 s."""
    rng = np.random.default_rng(seed)
    rows, cache = [], {}
    for _, day, a, b, loud, _ in data:
        if min(len(a["t"]), len(b["t"])) < 150:
            continue
        for x in (a, b):
            if id(x) not in cache:
                cache[id(x)] = N.pauses(x, loud)
        pa, pb = cache[id(a)], cache[id(b)]
        if len(pa) and len(pb):
            rows.append((day, pa, pb, b["t"][0], b["t"][-1] - 10))

    def count(s):
        hit, all_ = {}, {}
        for day, pa, pb, lo, hi in rows:
            p = pa + s
            p = p[(p > lo) & (p < hi)]
            hit[day] = hit.get(day, 0) + sum(((pb >= q) & (pb < q + 10)).sum() for q in p)
            all_[day] = all_.get(day, 0) + len(p)
        return hit, all_
    hit, events = count(0.0)
    days = sorted(events)
    slid = [count(s) for s in SLIDES]
    rate = {d: sum(h[d] for h, _ in slid) / max(sum(n[d] for _, n in slid), 1) for d in days}
    o, e = np.array([hit[d] for d in days], float), np.array([events[d] * rate[d] for d in days])
    k = rng.integers(len(days), size=(4000, len(days)))
    return dict(observed=int(o.sum()), expected=e.sum(), ratio=o.sum() / e.sum(), days=days, o=o, e=e,
                ci=np.percentile(o[k].sum(1) / np.maximum(e[k].sum(1), 1e-9), [2.5, 97.5]))


def wrong_range(x, rng, error):
    """Factor on the horizontal range at each click: constant for a whale, plus a drift of a third of that in five minutes"""
    return np.exp(rng.normal(0, error) + rng.normal(0, error / 3) * (x["t"] - x["t"].mean()) / 300)


def place(x, factor, t, depth):
    return N.position(dict(x, r=x["r"] * factor), t, depth)


def plant_click(a, b, loud, depth, rng, effect, error):
    """B's next interval is longer by the effect when a click of A reaches it within 0.15 s after its own click"""
    t = b["t"]
    pa, pb = place(a, wrong_range(a, rng, error), t, depth), place(b, wrong_range(b, rng, error), t, depth)
    n = np.linalg.norm
    extra = (n(pa - pb, axis=1) + n(pb, axis=1) - n(pa, axis=1)) / N.C
    step, new = np.diff(t), t.copy()
    for k in range(len(step)):
        x = new[k] - extra[k]
        j = np.searchsorted(a["t"], x)
        new[k + 1] = new[k] + step[k] * (1 + effect if j < len(a["t"]) and a["t"][j] - x < 0.15 else 1)
    return dict(b, t=new)


def plant_pace(a, b, loud, effect):
    """B's pace follows A's with this strength"""
    t, speed = b["t"], np.nan_to_num(N.pace(a, len(loud) - 1))
    now = np.clip((t[:-1] / 2).astype(int), 0, len(speed) - 1)
    return dict(b, t=np.r_[t[0], t[0] + np.cumsum(np.diff(t) * np.exp(effect * speed[now]))])


def plant_pause(a, b, loud, rng, share):
    """B falls silent for 6 s, 5 s after this share of A's pauses"""
    t, stops = b["t"], N.pauses(a, loud)
    keep = np.ones(len(t), bool)
    for p in stops[rng.random(len(stops)) < share]:
        keep &= ~((t > p + 5) & (t < p + 11))
    return {k: v[keep] if isinstance(v, np.ndarray) and len(v) == len(t) else v for k, v in b.items()}


def one_click_pauses(x, loud, lo=4.0, hi=60.0):
    """Gaps that hold one click without a surface echo and would count as a pause without it. That click may come from another whale."""
    t, out, known = x["t"], [], N.pauses(x, loud)
    gap = t[2:] - t[:-2]
    for k in np.flatnonzero((gap > lo) & (gap < hi) & ~x["paired"][1:-1]):
        j = min(k, 40)
        u = np.delete(t[k - j:k + 42], j + 1)
        i = np.diff(u)
        if (i[j] > 5 * np.median(i[max(0, j - 5):j + 6]) and ((u > u[j] - 10) & (u <= u[j])).sum() >= 8
                and ((u >= u[j + 1]) & (u < u[j + 1] + 10)).sum() >= 8 and not loud[int(u[j]):int(u[j + 1]) + 1].any()):
            out.append(u[j])
    return np.array([p for p in out if not len(known) or abs(known - p).min() > 1e-6])


def plant_pause_worst(a, b, loud, rng, share):
    """As plant_pause, but every click of B without a surface echo stays, as if it came from another whale"""
    t, stops, keep = b["t"], N.pauses(a, loud), np.ones(len(b["t"]), bool)
    for p in stops[rng.random(len(stops)) < share]:
        keep &= ~((t > p + 5) & (t < p + 11) & b["paired"])
    return {k: v[keep] if isinstance(v, np.ndarray) and len(v) == len(t) else v for k, v in b.items()}


def strays(data):
    """Could one click of a third whale hide B's pause? Asked by @lwroo."""
    rows = [(N.pauses(a, loud), N.pauses(b, loud), one_click_pauses(b, loud), b["t"][0], b["t"][-1] - 10)
            for _, _, a, b, loud, _ in data if min(len(a["t"]), len(b["t"])) >= 150]

    def count(s, which):
        hit = n = 0
        for r in rows:
            p = r[0] + s if len(r[0]) else r[0]
            p = p[(p > r[3]) & (p < r[4])]
            n, hit = n + len(p), hit + sum(((r[which] >= q) & (r[which] < q + 10)).sum() for q in p)
        return hit, n
    for name, which in (("pauses", 1), ("pauses but for one click without echo", 2)):
        (seen, n), slid = count(0.0, which), [count(s, which) for s in SLIDES]
        print(f"  {name}: {seen} within 10 s after {n} pauses of A, {n * sum(h for h, _ in slid) / sum(m for _, m in slid):.1f} slid")
    for share in (0.05, 0.1, 0.2):
        r = []
        for seed in range(5):
            rng = np.random.default_rng(seed)
            s = pause_slide([(f, d, a, plant_pause_worst(a, b, loud, rng, share), loud, z) for f, d, a, b, loud, z in data], seed=seed)
            r.append((s["ratio"], *s["ci"]))
        print("  {:.0%} of pauses copied, clicks without echo stay: ratio {:.2f} ({:.2f} to {:.2f})".format(share, *np.mean(r, 0)))


def plant_approach(a, b, loud, depth, rng, metres, error):
    """After each pause of A, B moves this many metres towards the place where A paused, within 60 s"""
    t, ka, kb = b["t"], wrong_range(a, rng, error), wrong_range(b, rng, error)
    pb = place(b, kb, t, depth)
    shift = np.zeros_like(pb)
    for p in N.pauses(a, loud):
        there, here = place(a, ka, np.array([p]), depth)[0], place(b, kb, np.array([p]), depth)[0]
        shift += metres * (there - here) / np.linalg.norm(there - here) * np.clip((t - p) / 60, 0, 1)[:, None]
    q = pb + shift
    return dict(b, r=np.hypot(q[:, 0], q[:, 1]) / kb, az=np.degrees(np.unwrap(np.arctan2(q[:, 1], q[:, 0]))), dep=depth - q[:, 2])


def planted(job):
    """One effect planted in every pair, then the test as published. Returns what the test finds."""
    kind, size, error, seed = job
    rng, rows = np.random.default_rng(seed), []
    for f, day, a, b, loud, depth in DATA:
        x = (plant_click(a, b, loud, depth, rng, size, error) if kind == "click" else plant_pace(a, b, loud, size) if kind == "pace" else
             plant_pause(a, b, loud, rng, size) if kind == "pause" else plant_approach(a, b, loud, depth, rng, size, error))
        if x["t"][-1] < len(loud) - 1:
            rows.append((f, day, a, x, loud, depth))
    if kind == "click":
        dev, sd = N.click_test(rows)["heard"]
        h = N.phase_test(rows)
        return dev[:3].max(), ((dev / sd) ** 2).sum(), (abs(dev) + 1.96 * sd).max(), (h["power"] - h["null"]) / h["sd"]
    if kind == "pace":
        # pace_test() keeps one order of each pair by object id, so give it both orders of the pairs planted in one direction
        first = {}
        for f, day, a, x, loud, depth in rows:
            first.setdefault((f, frozenset((round(a["t"][0], 3), round(x["t"][0], 3)))), (f, day, a, x, loud, depth))
        r = N.pace_test([r for f, day, a, x, loud, depth in first.values() for r in ((f, day, a, x, loud, depth), (f, day, x, a, loud, depth))])
        return r["r"], (r["r"] - r["null"]) / r["sd"]
    if kind == "pause":
        p = pause_slide(rows)
        return p["ratio"], *p["ci"]
    w = N.approach_test(rows)
    return w["gain"] - w["null"], w["gain"] - w["null"] - 1.96 * w["sd"], w["gain"] - w["null"] + 1.96 * w["sd"]


def attempt(test, data):
    """A test on one deployment can have nothing to work on. Then it gives None."""
    try:
        return test(data)
    except (IndexError, ValueError, ZeroDivisionError):
        return None


def summary(data):
    c, r, p, w = (attempt(t, data) for t in (N.click_test, N.pace_test, pause_slide, N.approach_test))
    out = [f"{len(data)} pairs"]
    if c and np.isfinite(c["heard"][0]).all():
        dev, sd = c["heard"]
        out.append(f"{c['clicks']} forecasts, largest bin {dev[abs(dev).argmax()]:+.2f}%, chi2 {((dev / sd) ** 2).sum():.1f} on {len(dev)}")
    if r:
        out.append(f"pace r {r['r']:+.3f} (sd {r['sd']:.3f})")
    if p:
        out.append(f"pauses {p['observed']} against {p['expected']:.1f} slid" + (f", ratio {p['ratio']:.2f} ({p['ci'][0]:.2f} to {p['ci'][1]:.2f})" if p["expected"] > 5 else ""))
    if w and np.isfinite(w["gain"] - w["null"]):
        out.append(f"approach {w['gain'] - w['null']:+.1f} m (sd {w['sd']:.1f}, {w['events']} pauses)")
    return ", ".join(out)


def by_day(data, site, days, bins):
    """The sums behind each test per deployment and date. days: one row each. bins: one row for each of the ten delays."""
    q = [N.next_interval(b, loud) for _, _, _, b, loud, _ in data]
    q = [z[(z[:, 0] > a["t"][0]) & (z[:, 0] < a["t"][-1])] for z, (_, _, a, *_) in zip(q, data)]
    n = np.linalg.norm
    with open(days, "w") as f, open(bins, "w") as g:
        f.write("deployment,date,recordings,ordered_pairs,forecasts,pace_ab,pace_aa,pace_bb,pauses_seen,pauses_slid,approach_events,approach_m,approach_shifted_m\n")
        g.write("deployment,date,delay_from_ms,n,sum_percent,shifted_n,shifted_sum_percent\n")
        for s, d in sorted({(site[x[0]], x[1]) for x in data}):
            use = [k for k, x in enumerate(data) if (site[x[0]], x[1]) == (s, d)]
            table, count = np.zeros((10, 4)), 0
            for k in use:
                if len(q[k]) < 20:
                    continue
                count += len(q[k])
                _, _, a, b, _, depth = data[k]
                t, z = q[k][:, 0], 100 * (q[k][:, 2] - np.median(q[k][:, 2]))
                pa, pb = N.position(a, t, depth), N.position(b, t, depth)
                x = t - (n(pa - pb, axis=1) + n(pb, axis=1) - n(pa, axis=1)) / N.C
                for shift in (0.0, *N.SHIFTS):
                    ta = a["t"] + shift
                    j = np.searchsorted(ta, x)
                    u = np.where(j < len(ta), ta[np.minimum(j, len(ta) - 1)] - x, np.inf)
                    ok = (u <= q[k][:, 1]) & (u < 0.5)
                    i = np.minimum(u[ok] / 0.05, 9).astype(int)
                    c = 2 if shift else 0
                    table[:, c] += np.bincount(i, minlength=10)
                    table[:, c + 1] += np.bincount(i, z[ok], minlength=10)
            for k, r in enumerate(table):
                g.write(f"{s},{d},{50 * k},{r[0]:.0f},{r[1]:.3f},{r[2]:.0f},{r[3]:.3f}\n")
            some = [data[k] for k in use]
            pace, seen = np.zeros(3), {}
            for _, _, a, b, loud, _ in some:
                if id(a) < id(b) and min(len(a["t"]), len(b["t"])) >= 150:
                    u, v = (seen.setdefault(id(x), N.pace(x, len(loud) - 1)) for x in (a, b))
                    m = np.isfinite(u) & np.isfinite(v)
                    pace += (u[m] @ v[m], u[m] @ u[m], v[m] @ v[m])
            p = attempt(pause_slide, some) or dict(observed=0, expected=0.0)
            w = attempt(N.approach_test, some)
            w = w if w and w["events"] else dict(events=0, gain=np.nan, null=np.nan)
            f.write(f"{s},{d},{len({x[0] for x in some})},{len(some)},{count},{pace[0]:.4f},{pace[1]:.4f},{pace[2]:.4f},{p['observed']},{p['expected']:.2f},"
                    f"{w['events']},{w['gain']:.1f},{w['null']:.1f}\n")


def replay(days, bins):
    """The scores again from the two tables, with intervals from resampling station-days."""
    r, g = (np.genfromtxt(x, delimiter=",", names=True, dtype=None, encoding="utf-8") for x in (days, bins))
    pick = np.random.default_rng(0).integers(len(r), size=(4000, len(r)))
    t = np.array([[g[c][g["delay_from_ms"] == k] for k in range(0, 500, 50)] for c in ("n", "sum_percent", "shifted_n", "shifted_sum_percent")], float)
    print(f"{r['ordered_pairs'].sum()} pairs, {r['forecasts'].sum()} forecasts, {len(r)} station-days")
    for k in range(10):
        v = [x[1].sum(-1) / x[0].sum(-1) - x[3].sum(-1) / x[2].sum(-1) for x in (t[:, k], t[:, k][:, pick])]
        lo, hi = np.percentile(v[1], [2.5, 97.5])
        print(f"  next interval, A's click {50 * k}-{50 * k + 50} ms after B's: {v[0]:+.2f}% ({lo:+.2f} to {hi:+.2f})")
    for name, f in (("pace, r", lambda i: r["pace_ab"][i].sum(-1) / np.sqrt(r["pace_aa"][i].sum(-1) * r["pace_bb"][i].sum(-1))),
                    ("pauses, seen / slid", lambda i: r["pauses_seen"][i].sum(-1) / r["pauses_slid"][i].sum(-1))):
        lo, hi = np.percentile(f(pick), [2.5, 97.5])
        print(f"  {name}: {f(np.arange(len(r))):+.3f} ({lo:+.3f} to {hi:+.3f})")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="*", help="none: only score --days and --bins again")
    p.add_argument("--draws", type=int, default=5)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--recordings")
    p.add_argument("--days")
    p.add_argument("--bins")
    p.add_argument("--strays", action="store_true", help="only: can one click of a third whale hide a pause? 25 minutes")
    a = p.parse_args()
    if not a.tracks:
        return replay(a.days, a.bins)
    data, site = [], {}
    np.seterr(all="ignore")
    warnings.simplefilter("ignore", RuntimeWarning)
    print("1 each deployment alone")
    for path in a.tracks:
        d = N.tracks(path)
        rows = list(N.pairs(d["files"], d["depth"]))
        site.update({x[0]: d["station"].split("/")[1].split(".")[0].replace("adeon_", "") for x in rows})
        print(" ", d["station"].split("/")[1].split(".")[0], summary(rows), flush=True)
        data += rows
    print("  all", summary(data), flush=True)
    if a.strays:
        return strays(data)
    if a.recordings:
        with open(a.recordings, "w") as f:
            f.write("deployment,recording,ordered_pairs\n")
            for x in sorted(site):
                f.write(f"{site[x]},{x.split('/')[-1]},{sum(r[0] == x for r in data)}\n")
    if a.days:
        by_day(data, site, a.days, a.bins)
        replay(a.days, a.bins)
    if a.draws:
        global DATA
        DATA = data
        jobs = ([("click", 0.03, e) for e in (0, 0.1, 0.15, 0.2)] + [("click", e, 0.15) for e in (0.05, 0.1)] + [("pace", 0.1, 0), ("pause", 0.05, 0)]
                + [("approach", m, 0.15) for m in (20.0, 30.0, 40.0)] + [("approach", 20.0, 0)])
        every = [(*j, s) for j in jobs for s in range(1 if j[0] == "pace" or j[0] == "click" and j[2] == 0 else a.draws)]
        with multiprocessing.get_context("fork").Pool(a.jobs) as pool:
            found = pool.map(planted, every, chunksize=1)
        print("3 planted in clicks and tracks, mean over random range errors")
        print("  click: first bins %, chi2 on 10, widest limit %, fixed delay in null sd | pace: r, null sd | pause: ratio, limits | approach: m, limits")
        for kind, size, error in jobs:
            r = np.array([v for j, v in zip(every, found) if j[:3] == (kind, size, error)])
            print(f"  {kind:9s}{size:6g}  range error {error:4.0%}  ", "  ".join(f"{x:8.3f}" for x in r.mean(0)), f"  ({len(r)} draws)")


if __name__ == "__main__":
    main()
