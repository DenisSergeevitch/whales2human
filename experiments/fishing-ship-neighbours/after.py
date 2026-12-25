"""Checks chosen AFTER the score. python3 -I after.py LINES.tsv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, collections, datetime
import stay
from lines import load, watched, km

trips = load(sys.argv[1])
idx = stay.pieces(trips)
notes = [[float(x.sperm > 0) for x in t] for t in trips]
say = lambda name, a: print(f"{name:58s} arrivals {int(a[0, 2]):4d}  noted {a[0, 0]:.2f}  expected {a[0, 1]:.2f}  missing %+.2f (%+.2f to %+.2f)" % stay.loss(a)[:3], flush=True)


def both(name, trips, notes, idx, only_bird=False, draws=1000):
    for kind, cuts in (("same", ("all",)), ("next", ("all", "clear", "with"))):
        R = stay.table(trips, notes, idx, kind)
        if only_bird:
            R = R[R[:, 16] == 1]
        for c, a in stay.losses(R, draws, 1, cuts).items():
            say(f"{name}: {'arrival line' if kind == 'same' else 'next lines, ' + c}", a)


print("1. Lines with a bird note only")
both("bird lines", trips, notes, idx, True)

print("2. Roles exchanged: sperm whales come to a ship where killer whales had been; are killer whales noted less?")
sw = [[x._replace(sperm=x.killer, killer=x.sperm) for x in t] for t in trips]
both("roles exchanged", sw, [[float(x.sperm > 0) for x in t] for t in sw], stay.pieces(sw))

print("3. By period")
for name, ok in (("2013 to 2017", lambda y: y <= 2017), ("2018 to 2022", lambda y: y >= 2018)):
    both(name, trips, notes, [x for x in idx if ok(datetime.datetime.fromtimestamp(trips[x[0]][0].time * 3600, datetime.timezone.utc).year)])

print("4. No regression: each arrival against comparison lines of the same trip with the same note at the last line before")
for kind in ("same", "next"):
    for cut in ("all",) if kind == "same" else ("all", "clear"):
        R = stay.table(trips, notes, idx, kind)
        if cut == "clear":
            R = R[R[:, 4] == 0]
        mean = collections.defaultdict(list)
        for r in R:
            mean[int(r[0]), int(r[1]), r[2], r[8]].append(r[6])
        line = {k: np.mean(v) for k, v in mean.items()}
        out = []
        for (n, i, case, last), v in line.items():
            if case:
                m = [w for (n2, i2, c2, l2), w in line.items() if n2 == n and not c2 and l2 == last]
                if m:
                    out.append((n, v, np.mean(m)))
        out = np.array(out)
        rng = np.random.default_rng(1)
        u = np.unique(out[:, 0]); d = []
        for _ in range(2000):
            q = np.concatenate([out[out[:, 0] == k] for k in rng.choice(u, len(u))])
            d.append((q[:, 1] - q[:, 2]).mean())
        print(f"   {kind} {cut:6s} arrivals {len(out)} in {len(u)} trips: noted {out[:, 1].mean():.2f}, comparison {out[:, 2].mean():.2f}, difference {(out[:, 1] - out[:, 2]).mean():+.2f} ({np.quantile(d, .025):+.2f} to {np.quantile(d, .975):+.2f})")

print("5. Made-up notes, 200 runs each. Part of the lines without killer whales is not watched (single lines, or stretches of three on average).")
print("   Whales leave for 72 h at a share of the arrivals. How often a run looks like the real notes in: all next lines at most +0.11, lines without")
print("   killer whales at least +0.24, arrival line at most -0.24, all three")
for lost, runs in ((0, "line"), (.25, "line"), (.4, "line"), (.25, "stretch"), (.4, "stretch")):
    for leave in (0, .25, .33, .5):
        V, seen = [], collections.Counter()
        for r in range(200):
            rng = np.random.default_rng([r, 11])
            s = stay.world(trips, rng)
            if leave:
                s = stay.plant(trips, s, rng, "leave 72 h", leave)
            for t, x in zip(trips, s):
                off = False
                for k in range(len(t)):
                    if runs == "line" or rng.random() < 1 / 3:
                        off = rng.random() < lost
                    if off and not t[k].killer:
                        x[k] = 0
            v, there, res, _ = stay.verdict(trips, s, idx, 60, r)
            seen[v] += 1
            V.append([res[c][0] for c in ("all", "clear", "with", "same", "late", "mirror")])
        V = np.array(V)
        q = V[:, 0] <= .11, V[:, 1] >= .24, V[:, 3] <= -.24
        print(f"   not watched {lost:.2f} by {runs:7s} leave {leave:.2f}: mean missing all %+.2f clear %+.2f with %+.2f arrival line %+.2f late %+.2f mirror %+.2f" % tuple(V.mean(0)),
              "| like the real ones: %.0f%% %.0f%% %.0f%%, all three %.0f%%" % tuple(100 * np.mean(x) for x in (*q, q[0] & q[1] & q[2])), "|", {k: f"{n / 2:.0f}%" for k, n in sorted(seen.items())}, flush=True)
