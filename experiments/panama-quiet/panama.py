"""Do Bryde's whales in the Panama Basin also stop calling just after a neighbour's call reaches them (T-2751, Kauai)?
Other ocean, other recorders, other team, other call finder.

usage (Python 3.11+, numpy). FOLDER holds NonLinLoc_locations.txt and hypoDD_relocations.txt of doi:10.5281/zenodo.14998950
  python3 -I panama.py counts  FOLDER             # supply and chance level, never the real count after an arrival
  python3 -I panama.py made-up FOLDER RUNS SEED   # the rule on whales with the link cut, spoiled or planted
  python3 -I panama.py score   FOLDER             # the one score of the list
"""
import hashlib, sys
from datetime import datetime, timezone
import numpy as np

SHA = {"NonLinLoc_locations.txt": "6f123e55dd1c4ee7a43699b9ca5fee9eca0b9aa455dbe96aa1519c01ac9b7d03",
       "hypoDD_relocations.txt": "6238d667e9ed6f8b5f36f57f0b85e6be296444a27218f4d04a41705d3ed18376"}
C = 1.5                      # km/s, speed of sound
WIN = (10, 30)               # s after arrival            } all five unchanged from T-2751
BASE = (120, 300)            # s either side: own pace    }
EDGE = 320                   # s on record either side    }
KM = (10, 45)                #                            }
MOVE = 900                   # s                          }
DAY = datetime(2015, 1, 29, 12, tzinfo=timezone.utc).timestamp()     # noon; the three whales call from 14:25 to 21:30
WORLDS = 9999
NAMES = ("north", "south, ahead", "south, behind")


def places(folder, name="NonLinLoc_locations.txt"):
    """time (s, UTC, when the whale called), km east, km north, error (km) of every placed call"""
    raw = open(f"{folder}/{name}", "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        print("WARNING: this is not the version scored in the plan")
    out = []
    for l in raw.decode().splitlines():
        q = l.split()
        if name[0] == "h" and len(q) > 9:
            t = datetime(*(int(z) for z in q[4:9]), tzinfo=timezone.utc).timestamp() + float(q[9])
            out.append((t, float(q[2]), float(q[1]), 0.))
        elif name[0] == "N" and q and q[0].isdigit():
            h = q[1].zfill(4)
            t = datetime(2000 + int(q[0][:2]), int(q[0][2:4]), int(q[0][4:]), int(h[:2]), int(h[2:]), tzinfo=timezone.utc).timestamp() + float(q[2])
            out.append((t, -(abs(float(q[5])) + abs(float(q[6])) / 60), float(q[3]) + float(q[4]) / 60, float(q[10])))
    z = np.array(sorted(out))
    z[:, 1] = (z[:, 1] + 83.78) * 111.1
    z[:, 2] = (z[:, 2] - 3.27) * 110.6
    return z


def tracks(z, worst=99.):
    """The three whales of 29 January 2015, by place alone: north of y = 5 km; the rest by a line that moves east at 4 km an hour"""
    z = z[(z[:, 0] > DAY) & (z[:, 0] < DAY + 43200) & (z[:, 3] <= worst)]
    h = (z[:, 0] - DAY) / 3600 - 2                       # hours after 14:00
    who = np.where(z[:, 2] > 5, 0, np.where((h < 4) & (z[:, 1] > -6 + 4 * h), 1, 2))
    out = []
    for k in range(3):
        q = z[who == k, :3]
        twice = np.r_[False, np.diff(q[:, 0]) < 10]      # the same call placed twice: a few files are doubled
        out.append(tuple(q[~twice].T))
    return out


def rows(tr, km=KM, win=WIN, speed=C, base=BASE):
    """One row per call of a neighbour that reaches a listener, as in bryde.py of T-2751:
    observed, due, pair, distance, observed and due while neither has heard the other, listener, observed and due in the first 10 s"""
    out = []
    for i in range(len(tr)):
        for j in range(len(tr)):
            if i == j or not len(tr[i][0]) or not len(tr[j][0]):
                continue
            ta, xa, ya = tr[i]
            tb, xb, yb = tr[j]
            d = np.hypot(np.interp(tb, ta, xa) - xb, np.interp(tb, ta, ya) - yb)
            real = tb + d / C
            F = lambda q: np.searchsorted(ta, q)
            G = lambda q: np.searchsorted(tb, q)
            k = ((real - EDGE >= ta[0]) & (real + EDGE <= ta[-1]) & (d >= km[0]) & (d < km[1])
                 & (F(real + EDGE) - F(real - EDGE) < 8) & (G(tb + EDGE) - G(tb - EDGE) < 9))
            r, dd = real[k], d[k]
            a = tb[k] + dd / speed
            pace = (F(r + base[1]) - F(r + base[0]) + F(r - base[0]) - F(r - base[1])) / (2 * (base[1] - base[0]))
            trip = 2 * dd / C
            out.append(np.c_[F(a + win[1]) - F(a + win[0]), pace * (win[1] - win[0]), np.full(len(r), min(i, j) * 10 + max(i, j)), dd,
                             F(r) - F(r - trip), pace * trip, np.full(len(r), i), F(r + 10) - F(r), pace * 10])
    return np.concatenate(out)


def ratio(q, o=0, e=1):
    return q[:, o].sum() / max(q[:, e].sum(), 1e-9)


def moved(tr, rng):
    return [(t + rng.uniform(-MOVE, MOVE), x, y) for t, x, y in tr]


def counts(folder):
    z = places(folder)
    tr = tracks(z)
    for n, (t, x, y) in zip(NAMES, tr):
        g = np.diff(t)
        f = lambda s: datetime.fromtimestamp(s, timezone.utc).strftime("%H:%M")
        print(f"{n}: {len(t)} calls, {f(t[0])} to {f(t[-1])}, own gap: shortest {g.min():.0f}, quarter {np.percentile(g, 25):.0f}, "
              f"middle {np.median(g):.0f}, three quarters {np.percentile(g, 75):.0f}, longest {g.max():.0f} s")
    q = rows(tr)
    print(f"10 to 45 km: calls heard {len(q)}, due in 20 s {q[:, 1].sum():.1f}, due in first 10 s {q[:, 8].sum():.1f}, "
          f"due while neither has heard the other {q[:, 5].sum():.1f}, distance {q[:, 3].min():.1f} to {q[:, 3].max():.1f}, middle {np.median(q[:, 3]):.1f} km")
    for p in np.unique(q[:, 2]):
        k = q[:, 2] == p
        print(f"  {NAMES[int(p) // 10]} and {NAMES[int(p) % 10]}: calls heard {k.sum()}, due {q[k, 1].sum():.1f}, distance {q[k, 3].min():.1f} to {q[k, 3].max():.1f} km")
    a = rows(tr, (0, 45))
    print(f"all distances: calls heard {len(a)}, due {a[:, 1].sum():.1f}")
    rng = np.random.default_rng(1)
    null = np.array([ratio(rows(moved(tr, rng))) for _ in range(2000)])
    print("link cut by moving tracks, ratio: mean %.2f, percentiles 1, 2, 5, 25, 50, 75, 95:" % null.mean(), np.percentile(null, [1, 2, 5, 25, 50, 75, 95]).round(2))


# ---------- made-up whales: the real tracks, each moved in time by its own random amount, then spoiled or planted ----------

STA = np.array([(a, b) for b in (11.1, 6.8, 1.6, -3.0, -8.0) for a in (-9.9, -5.0, 0.0, 5.0, 10.0)])   # the 25 recorders, km, rounded
KAUAI = np.array([.35, .9, .9, .9, .9, .88, .8, .8, .8, .6, .6, .6, .58, .58, .58, .4, .4, .4])       # lack by 5 s steps in T-2751


def change(tr, rng, kind, size):
    """wait: a call due when KAUAI says quiet is put off by 10 to 60 s, the whale's later calls shift along; skip: it never comes;
    lost: a recorder is deaf for `size` s after a call of another whale reaches it, and a call needs 4 of its 8 nearest recorders;
    long: the same, by the shape of KAUAI from the arrival at the caller's place: calls lost for up to 90 s"""
    if kind == "lost":
        out = []
        for i, (t, x, y) in enumerate(tr):
            r = np.hypot(x[:, None] - STA[:, 0], y[:, None] - STA[:, 1])
            near = np.argsort(r, 1)[:, :8]
            at = t[:, None] + np.sqrt(np.take_along_axis(r, near, 1) ** 2 + 9) / C
            bad = np.zeros(at.shape, bool)
            for j, (u, v, w) in enumerate(tr):
                if j != i:
                    for s, a, b in zip(u, v, w):
                        o = s + np.sqrt(np.hypot(a - STA[near, 0], b - STA[near, 1]) ** 2 + 9) / C
                        bad |= (at - o >= 0) & (at - o < size)
            k = (~bad).sum(1) >= 4
            out.append((t[k], x[k], y[k]))
        return out
    made, due = {i: [] for i in range(3)}, {i: (tr[i][0][0], 0) for i in range(3)}
    while due:
        i = min(due, key=lambda z: due[z][0])
        now, k = due[i]
        t, x, y = tr[i]
        px, py = np.interp(now, t, x), np.interp(now, t, y)
        stay = 1.
        for j in range(3):
            for s, a, b, _ in made[j][-3:] if j != i else ():
                lag = now - s - np.hypot(px - a, py - b) / C
                if 0 <= lag < 90:
                    stay *= 1 - min(size * KAUAI[int(lag // 5)], 1)
        ok = rng.random() < stay
        if not ok and kind == "wait":
            due[i] = (now + rng.uniform(10, 60), k)
            continue
        made[i].append((now, px, py, ok))
        due[i] = (now + t[k + 1] - t[k], k + 1) if k + 1 < len(t) else None
        if due[i] is None:
            del due[i]
    return [tuple(np.array([q[:3] for q in made[i] if q[3]]).T) for i in range(3)]


def thin(tr, rng):
    """spells of 3 to 20 minutes, a third of the time, in which half of all calls are missed"""
    a = DAY + np.cumsum(rng.uniform(6, 40, 60) * 60 + np.r_[0, rng.uniform(3, 20, 59) * 60])
    b = a + rng.uniform(3, 20, 60) * 60
    out = []
    for t, x, y in tr:
        k = ~(((t[:, None] > a) & (t[:, None] < b)).any(1) & (rng.random(len(t)) < .5))
        out.append((t[k], x[k], y[k]))
    return out


LIMIT, PMAX, REST = .40, .02, .55


def verdict(tr, rng, worlds=WORLDS):
    q = rows(tr)
    r, un = ratio(q), ratio(q, 4, 5)
    null = np.array([ratio(rows(moved(tr, rng))) for _ in range(worlds)])
    p = (1 + (null <= r).sum()) / (1 + worlds)
    each = [ratio(q[q[:, 2] != k]) for k in (1, 2, 12)]          # without each pair of whales in turn
    word = "undecided"
    if r <= LIMIT and p <= PMAX and max(each) <= REST and r < un:
        word = "quiet"
    elif r >= .60:
        word = "no quiet of the Kauai size"
    return dict(word=word, r=r, p=p, un=un, each=each, q=q, null=null)


CASES = [("no link", 0), ("thin", 0), ("lost", 5), ("lost", 30), ("lost", 60), ("lost", 90), ("wait", 1), ("wait", .8), ("wait", .6), ("wait", .4), ("skip", 1), ("skip", .7)]


def made_up(folder, runs, seed):
    tr0 = tracks(places(folder))
    print("case | quiet | no quiet of the Kauai size | undecided | ratio, mean | first 10 s | neither has heard the other | calls gone")
    for n, (kind, size) in enumerate(CASES):
        rng = np.random.default_rng([seed, n])
        w, v = {}, []
        for _ in range(runs):
            tr = moved(tr0, rng)
            if kind == "thin":
                tr = thin(tr, rng)
            elif kind != "no link":
                tr = change(tr, rng, kind, size)
            z = verdict(tr, rng, 199)
            w[z["word"]] = w.get(z["word"], 0) + 1
            v.append((z["r"], ratio(z["q"], 7, 8), z["un"], 1 - sum(len(t[0]) for t in tr) / sum(len(t[0]) for t in tr0)))
        m = np.mean(v, 0)
        print(f"{kind} {size} | {w.get('quiet', 0)} | {w.get('no quiet of the Kauai size', 0)} | {w.get('undecided', 0)} | {m[0]:.2f} | {m[1]:.2f} | {m[2]:.2f} | {m[3]:.2f}", flush=True)


def score(folder):
    z = places(folder)
    tr = tracks(z)
    v = verdict(tr, np.random.default_rng(20261225))
    q = v["q"]
    f = lambda k, o=0, e=1: f"{k[:, o].sum():.0f} seen, {k[:, e].sum():.1f} due, ratio {ratio(k, o, e):.2f}"
    print("VERDICT of the list:", v["word"])
    print("10 to 30 s after arrival, 10 to 45 km:", f(q))
    print(f"worlds with the link cut that are as low: p = {v['p']:.4f} of {WORLDS}; their middle {np.median(v['null']):.2f}, 2nd percentile {np.percentile(v['null'], 2):.2f}")
    print("without each pair in turn (north-ahead, north-behind, ahead-behind):", np.round(v["each"], 2))
    print("neither whale has heard the other:", f(q, 4, 5))
    print("first 10 s after arrival:", f(q, 7, 8))
    print("planned rows that do not decide")
    for k in np.unique(q[:, 2]):
        print(f"  {NAMES[int(k) // 10]} and {NAMES[int(k) % 10]}: {f(q[q[:, 2] == k])}")
    for i in range(3):
        print(f"  listener {NAMES[i]}: {f(q[q[:, 6] == i])}")
    print("  places within 4 km only:", f(rows(tracks(z, 4))))
    print("  places after the second method (hypoDD):", f(rows(tracks(places(folder, "hypoDD_relocations.txt")))))
    print("  usual level from all 300 s either side:", f(rows(tr, base=(0, 300))))
    print("  10 s steps from arrival, seen/due:", ", ".join(f"{a}: {k[:, 0].sum():.0f}/{k[:, 1].sum():.1f}" for a in range(-60, 150, 10) for k in [rows(tr, win=(a, a + 10))]))
    print("  other speeds of sound:", ", ".join(f"{'at once' if c > 100 else c}: {ratio(rows(tr, speed=c)):.2f}" for c in (.75, 1, 1.5, 2, 3, 1e9)))


if __name__ == "__main__":
    a = sys.argv
    if len(a) < 3:
        sys.exit(__doc__)
    if a[1] == "counts":
        counts(a[2])
    elif a[1] == "made-up":
        made_up(a[2], int(a[3]), int(a[4]))
    elif a[1] == "score":
        score(a[2])
