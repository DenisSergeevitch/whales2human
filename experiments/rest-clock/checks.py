"""Attempts to break the score of rest_clock.py.
checks.py clall.txt named     named in the plan;    checks.py clall.txt after     chosen after the score;    checks.py GOC depth     chosen after the score, ten whales with depth and no clicks"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rest_clock as c  # noqa: E402

end = lambda m, a=5: (m.left <= a).to_numpy(float)


def line(name, v):
    print(f"   {name}: {v[0]:+.1%} ({v[1]:+.1%} to {v[2]:+.1%})", flush=True)


def both(name, d, old=20):
    for part, m in (("all moments", d), (f"from {old} min", d[d.e >= old].reset_index(drop=True))):
        line(f"{name}, {part}, {m.groupby(['tag', 'rest']).ngroups} rests on {m.date.nunique()} dates", c.gain(m, end(m), *c.unseen(m, end(m), c.MODEL)))
        line("   every minute alike (chosen after the score)", alike(m, end(m))[0])


def table(m, y, edges):
    """share of all minutes in a bin, every minute alike, with the number of rests"""
    t = m.assign(b=pd.cut(m.e, edges), y=y, r=m.tag + " " + m["rest"].astype(str)).groupby("b", observed=True).agg(y=("y", "mean"), r=("r", "nunique"))
    print("      " + "; ".join(f"{int(k.left) + 1}-{int(k.right)}: {v.y:.2f} ({int(v.r)})" for k, v in t.iterrows()))


def alike(m, y, model=c.MODEL, by="sea", ref=None):
    """forecast fitted and judged with every minute alike. Dates alike let a date with one short stay weigh as much as one with hours, and its minutes are nearly all followed by a hunt"""
    keep, c.each_date = c.each_date, lambda d: np.ones(len(d))
    p, q = c.unseen(m, y, model, by)
    c.each_date = keep
    q = q if ref is None else ref
    g = pd.DataFrame({"d": m.date.to_numpy(), "own": (p - y) ** 2, "ref": (q - y) ** 2}).groupby("d").sum().to_numpy()
    out, n = 1 - g[:, 0].sum() / g[:, 1].sum(), len(g)
    one = 1 - (g[:, 0].sum() - g[:, 0]) / (g[:, 1].sum() - g[:, 1])
    h = c.student.ppf(.975, n - 1) * np.sqrt((n - 1) / n * ((one - one.mean()) ** 2).sum())
    return (out, out - h, out + h), p


def per_sea(d):
    """all moments: error taken off in each sea, dates alike as planned and minutes alike. Added after review"""
    y = end(d)
    plan = c.unseen(d, y, c.MODEL)
    keep, c.each_date = c.each_date, lambda x: np.ones(len(x))
    even = c.unseen(d, y, c.MODEL)
    c.each_date = keep
    for name, (p, q), w in (("dates alike as planned", plan, c.each_date(d)), ("minutes alike", even, np.ones(len(d)))):
        v = {s: 1 - (w * (p - y) ** 2)[k].sum() / (w * (q - y) ** 2)[k].sum() for s in sorted(d.sea.unique()) for k in [(d.sea == s).to_numpy()]}
        print(f"      by sea, {name}: " + ", ".join(f"{s} {x:+.1%}" for s, x in v.items()) + f"; above 0 in {sum(x > 0 for x in v.values())} of {len(v)}")


EDGES = [7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 29, 34, 39, 49, 59, 89, 119, 9999]


def world(job):
    """rests of `old` minutes or more get a length without a clock, as many as there are and as long on average"""
    r, old, seed = job
    rng, k, x, out = np.random.default_rng([9, old, seed]), (r.length >= old).to_numpy(), r.length.to_numpy().copy(), []
    for _ in range(8):
        x[k] = old + rng.exponential((r.length[k] - old).mean(), k.sum())
        m = c.moments(r.assign(length=x), [np.empty(0)] * len(r))
        m = m[m.e >= old].reset_index(drop=True)
        out.append((*c.gain(m, end(m), *c.unseen(m, end(m), c.MODEL)), *alike(m, end(m))[0]))
    return out


if __name__ != "__main__":
    pass
elif sys.argv[2] == "named":
    data = c.load(sys.argv[1])
    r, inside = c.rests(data)
    d = c.moments(r, inside)
    print("NAMED IN THE PLAN. Error taken off")
    both("without the Azores", d[d.sea != "Azores"].reset_index(drop=True))
    one = d.groupby("date").tag.transform("first")
    both("one tag per date", d[d.tag == one].reset_index(drop=True))
    both("clicks inside a rest ignored", c.moments(r, [np.empty(0)] * len(r)))
    for old in (15, 30):
        both("long stays from another minute", d, old)
    for silence in (300, 720):
        c.SILENCE = silence
        q, w = c.rests(data)
        both(f"a hunt ends after {silence // 60} min of silence", c.moments(q, w, silence // 60), 20)
elif sys.argv[2] == "after":
    from concurrent.futures import ProcessPoolExecutor
    r, inside = c.rests(c.load(sys.argv[1]))
    d = c.moments(r, inside)
    print("CHOSEN AFTER THE SCORE. Error taken off")
    print("   every minute alike in place of every date alike")
    for old in (8, 20, 25, 30):
        m = d[d.e >= old].reset_index(drop=True)
        line(f"   from {old} min, {m.groupby(['tag', 'rest']).ngroups} rests on {m.date.nunique()} dates, happened in {end(m).mean():.0%}", alike(m, end(m))[0])
    per_sea(d)
    for a in (10, 20):
        m = d[d.e >= 25].reset_index(drop=True)
        line(f"   from 25 min, begins within {a} min, happened in {end(m, a).mean():.0%}", alike(m, end(m, a))[0])
    for old in (25, 30):
        m = d[d.e >= old].reset_index(drop=True)
        line(f"every date alike as planned, from {old} min", c.gain(m, end(m), *c.unseen(m, end(m), c.MODEL)))
    m = d[d.e >= 20].reset_index(drop=True)
    y, (p, q) = end(m), c.unseen(m, end(m), c.MODEL)
    for name, k in (("minutes 20 to 24", m.e < 25), ("minutes 25 and later", m.e >= 25)):
        k = k.to_numpy()
        line(f"the planned forecast for long stays, judged in {name} only", c.gain(m[k], y[k], p[k], q[k]))
        print(f"      chance given {p[k].mean():.2f}, happened {y[k].mean():.2f}, constant {q[k].mean():.2f}, every minute alike")
    print("   long stays made up without a clock, 48 worlds")
    with ProcessPoolExecutor(6) as pool:
        for old in (20, 25):
            v = np.array(sum(pool.map(world, [(r, old, i) for i in range(6)]), []))
            print(f"      from {old} min: dates alike {v[:, 0].mean():+.1%}, range above 0 in {np.mean(v[:, 1] > 0):.0%}; minutes alike {v[:, 3].mean():+.1%}, range above 0 in {np.mean(v[:, 4] > 0):.0%}")
    print("   CHANCE THAT THE NEXT HUNT BEGINS WITHIN 5 MIN, every minute alike (rests)")
    table(d, end(d), EDGES)
    print("      Norway")
    table(d[d.sea == "Norway"], end(d[d.sea == "Norway"]), [7, 9, 11, 13, 15, 19, 29, 9999])
    k = d[~d.sea.isin(["Azores", "Dominica", "Norway"])]
    print("      without Norway, the Azores and Dominica")
    table(k, end(k), [7, 9, 11, 13, 15, 17, 19, 24, 29, 59, 9999])
    q = r["length"].quantile([.1, .25, .5, .75, .9]).round(1).tolist()
    long = r["length"] >= 25
    print(f"   length of a rest in minutes, 10, 25, 50, 75, 90%: {q}; {np.mean(long):.0%} last 25 or more, middle half of these {r['length'][long].quantile(.25):.0f} to {r['length'][long].quantile(.75):.0f}")
    print("   by sea, middle half and share of 25 min or more: " + "; ".join(f"{s} {x['length'].quantile(.25):.0f} to {x['length'].quantile(.75):.0f}, {np.mean(x['length'] >= 25):.0%}" for s, x in r.groupby("sea")))
    print("   a whale's earlier rests on top of clock and depth, all moments, minutes alike")
    k = d[d.before.notna()].reset_index(drop=True)
    ref = alike(k, end(k))[1]
    line("   its own", alike(k, end(k), "all, own earlier rests", ref=ref)[0])
    rng, got, f = np.random.default_rng(3), [], r[r.before.notna()]
    for _ in range(20):
        new = {}
        for s, x in f.groupby("sea"):
            for i, a, t in zip(x.index, x.tag, x.date):
                o = x.index[(x.date != t).to_numpy()]
                new[a, r["rest"][i]] = f.before[rng.choice(o)] if len(o) else np.nan
        k2 = k.assign(before=[new[a, n] for a, n in zip(k.tag, k["rest"])])
        got.append(alike(k2, end(k2), "all, own earlier rests", ref=ref)[0][0])
    print(f"      those of a whale of another date in the same sea, 20 draws: {np.mean(got):+.1%} ({min(got):+.1%} to {max(got):+.1%})")
    x = r.assign(prev=r.groupby("tag")["length"].shift())
    x = x[x.prev.notna()]
    print(f"   after a rest of 25 min or more the next one is as long in {np.mean(x['length'][x.prev >= 25] >= 25):.0%} of {np.sum(x.prev >= 25)}, after a shorter one in {np.mean(x['length'][x.prev < 25] >= 25):.0%} of {np.sum(x.prev < 25)}")
else:
    sys.path.insert(0, str(c.HERE.parent / "far-depth"))
    import far_depth as f
    A, rows = f.load(sys.argv[1]), []
    for w, (t, z) in A.items():
        v = f.dives(t, z)[:, :2] / 60
        for n in range(1, len(v)):
            u, x = v[n - 1, 1], v[n, 0] - v[n - 1, 1]
            for e in range(1, int(np.ceil(x))):
                rows.append((w, f"{w} {int((u + e) // 720)}", w, n, e, x - e, x))
    d = pd.DataFrame(rows, columns="sea date tag rest e left length".split())
    print("TEN WHALES OF THE GULF OF CALIFORNIA, eight tagged in 2007 and two in 2008, by depth: from the end of one deep dive to the start of the next. Chosen after the score")
    x = d.drop_duplicates(["tag", "rest"]).length
    print(f"   {len(x)} stays, 10, 25, 50, 75, 90%: {x.quantile([.1, .25, .5, .75, .9]).round(1).tolist()}")
    print("   chance that the next deep dive begins within 5 min, by minutes since the end of the last one, every minute alike (stays)")
    table(d, end(d), [0, 2, 4, 6, 8, 10, 12, 14, 19, 24, 29, 39, 59, 119, 9999])
    c.KNOTS = (3, 5, 7, 9, 12, 16, 20, 30, 45, 60, 120)
    for first in (1, 12, 15, 20, 30):
        m = d[d.e >= first].reset_index(drop=True)
        line(f"clock alone, every whale from the others, minutes alike, from {first} min, {m.groupby(['tag', 'rest']).ngroups} stays, happened in {end(m).mean():.0%}", alike(m, end(m), "clock")[0])
