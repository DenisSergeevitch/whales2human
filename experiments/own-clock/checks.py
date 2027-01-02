"""Attempts to break the score of own_clock.py, named in plan.md or chosen after it (marked). checks.py clall.txt"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import own_clock as o  # noqa: E402

data, rng = o.load(sys.argv[1]), np.random.default_rng(1)
d = o.moments(data)
end = lambda x: (x.left <= 10).to_numpy(float)
both = lambda name, x: [o.say(f"{name}, {w}", k, end(k), *o.unseen(k, end(k), o.MODEL), rng) for w, k in (("all moments", x.reset_index(drop=True)), ("at depth", x[x.deep].reset_index(drop=True)))]

print("NAMED IN THE PLAN")
both("without the Azores", d[d.sea != "Azores"])
for silence in (300, 720):
    o.SILENCE = silence
    both(f"a silence of {silence // 60} min ends a hunt", o.moments(data))
o.SILENCE = 480
both("first hunts kept", o.moments(data, 0))
for up in (.02, .1):
    x = d[(d.e >= 10) & (d.z >= .8 * d.deepest) & (d.up2 < up)].reset_index(drop=True)
    o.say(f"at depth means risen less than {up * 1000:.0f} m in 2 min", x, end(x), *o.unseen(x, end(x), o.MODEL), rng)
one = d.drop_duplicates(["tag", "hunt"]).groupby(["date", "tag"]).size().reset_index().sort_values(0).drop_duplicates("date", keep="last").tag
both("one tag per date", d[d.tag.isin(one)])

print("\nCHOSEN AFTER THE SCORE")
both("without Norway", d[d.sea != "Norway"])
n = d[d.sea == "Norway"]
for w, k in (("all moments", n), ("at depth", n[n.deep])):
    for model in ("clock", o.MODEL):
        k = k.reset_index(drop=True)
        o.say(f"Norway by itself, every date from the 8 others, {model}, {w}", k, end(k), *o.unseen(k.assign(sea=k.date), end(k), model), rng)
print("hunts by sea, minutes: median, middle half, tenth and ninetieth percent")
h = d.drop_duplicates(["tag", "hunt"])
for s, k in h.groupby("sea"):
    print(f"   {s:15s} {len(k):3d} hunts  " + "  ".join(f"{v:.0f}" for v in k.length.quantile([.5, .25, .75, .1, .9])))
print("length of a hunt, from hunts before it. Error in minutes, every date alike: median, and root mean square")
x, w = h[h.before.notna()].reset_index(drop=True), None
w = o.each_date(x)


def middle(v, w):
    k = np.argsort(v)
    return v[k][np.searchsorted(np.cumsum(w[k]), w.sum() / 2)]


others = np.array([middle(h.length[h.sea != s].to_numpy(), o.each_date(h[h.sea != s])) for s in x.sea])
same = np.array([middle(k.length.to_numpy(), o.each_date(k)) for s, t in zip(x.sea, x.date) for k in [h[(h.sea == s) & (h.date != t)]]])
for name, keep in (("all", x.length > 0), ("without Norway", x.sea != "Norway"), ("Norway", x.sea == "Norway")):
    k = keep.to_numpy()
    print(f"   {name}, {k.sum()} hunts: " + ", ".join(f"{q} {middle(np.abs(x.length - f).to_numpy()[k], w[k]):.1f} and {np.sqrt(np.average((x.length - f).to_numpy()[k] ** 2, weights=w[k])):.1f}"
          for q, f in (("usual length in other seas", others), ("in the same sea, other dates", same), ("mean of its earlier hunts", x.before))))
print("does the forecast mean what it says? chance given (all moments, seas left out), then what happened, Norway apart")
p = o.unseen(d, end(d), o.MODEL)[0]
for name, k in (("warm seas", d.sea != "Norway"), ("Norway", d.sea == "Norway")):
    b = pd.cut(p[k], [0, .05, .2, .4, .6, .8, 1])
    print("  ", name, "  ".join(f"{g.p.mean():.2f}: {g.y.mean():.2f} ({len(g)})" for _, g in pd.DataFrame({"p": p[k], "y": end(d)[k]}).groupby(b, observed=True)))
print("when does the climb begin? minutes from the last moment at depth to the last click, median and middle half")
last = d[d.deep].groupby(["tag", "hunt"]).agg(sea=("sea", "first"), left=("left", "min"))
print("   " + ", ".join(f"{s} {v.left.median():.1f} ({v.left.quantile(.25):.1f} to {v.left.quantile(.75):.1f})" for s, v in last.groupby("sea")))
print("two whales that never met, both begin a hunt at the same minute (pairs of hunts from different dates, warm seas, every pair of dates alike): how often do they end within 2, 5 and 10 minutes of each other?")
k = h[h.sea != "Norway"]
L = [v.to_numpy() for _, v in k.groupby("date").length]
for name, late in (("begun together", 0), ("one begins 10 minutes later", 10)):
    g = [np.abs(a[:, None] - b[None] - late).ravel() for i, a in enumerate(L) for j, b in enumerate(L) if i != j]
    print(f"   {name}: " + ", ".join(f"{np.mean([(v <= m).mean() for v in g]):.0%}" for m in (2, 5, 10)))
print(f"hunts of 30 to 45 minutes: warm seas {k.length.between(30, 45).mean():.0%} of {len(k)}, longest {k.length.max():.0f}; Norway {h[h.sea == 'Norway'].length.between(30, 45).mean():.0%} of {(h.sea == 'Norway').sum()}, longest {h[h.sea == 'Norway'].length.max():.0f}")
print("silences of 8 to 12 minutes, which a 12 minute rule would count as part of a hunt")
q = np.array([(g, a, b, m) for s, z in data.values() for i in np.flatnonzero((np.diff(s) > 480) & (np.diff(s) <= 720)) for g, a, b, m in [(s[i + 1] - s[i], z[i], z[i + 1], z[max(0, i - 3000):i + 1].max())]])
print(f"   {len(q)}: long enough to reach the surface and come back at 1.3 m/s in {np.mean((q[:, 1] + q[:, 2]) / 1.3 < q[:, 0]):.0%}; last click at {np.median(q[:, 1]):.0f} m and first at {np.median(q[:, 2]):.0f} m, medians")
