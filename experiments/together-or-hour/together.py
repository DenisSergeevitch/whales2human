"""Does being heard at the same moment make two hunting whales more alike in click pace, once whales heard twice are allowed for? See plan.md.

    python3 together.py worlds 0 0.8   made-up whales on the real recordings: does the range hold the truth, what can be seen. Reads no pace
    python3 together.py score       the planned score, then the checks without a vote"""
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
for x in ("adeon", "aeon", "who"):
    sys.path.insert(0, str(HERE.parent / x))
import aeon as A
import pace as P
import who as W

ENTRANCE = ["2022", "2023", "2024"]
INSIDE = ["georges2022", "georges2023", "georges2024", "jordan2023", "wilkinson2024", "basin2023"]
NEAR, APART, FULL = 1.5, 12.0, 5             # hours, degrees, pairs a station-day may count
OWN = 0.68                                   # likeness of a whale with itself an hour later (#2310)
FADE, LINE = 0.05, 0.12                      # what fading within the hour can make by itself, and the limit of "little or nothing"


def load(names):
    """All whales of the recorders, with their pace and spacing. Rows of one table keep the order of who.load"""
    import csv
    D = {k: [] for k in P.FIELDS}
    kind_of, start = {}, 0
    for n in names:
        s = W.load(n)
        rows = [r for r in csv.DictReader(open(HERE.parent / "aeon" / W.PACE[n][0])) if r["station_day"][:-8] == W.PACE[n][1]]
        for k in P.FIELDS:
            D[k] += [r[k] if k in ("recording", "station_day") else float(r[k] or "nan") for r in rows]
        i, j, _, _, kind = W.relate(s)
        kind_of.update({(min(a, b), max(a, b)): c for a, b, c in zip(i + start, j + start, kind)})
        start += len(rows)
    d = {k: np.array(v) for k, v in D.items()}
    d["season"] = np.array([a.split(".")[0] + b[:3] for a, b in zip(d["recording"], d["station_day"])])
    return d, kind_of


def sets(d):
    """Pairs in one recording, and pairs of one station-day in two recordings up to 1.5 h apart. All 12 degrees apart, all whales with company"""
    p = P.pairs(d)
    c, q = np.unique(p), []
    for v in np.unique(d["station_day"][c]):
        i = c[d["station_day"][c] == v]
        a, b = (i[k] for k in np.triu_indices(len(i), 1))
        k = (d["recording"][a] != d["recording"][b]) & (abs(d["hour"][a] - d["hour"][b]) <= NEAR) & (abs(P.turn(d["bearing"][a] - d["bearing"][b])) >= APART)
        q.append(np.c_[a, b][k])
    return p, np.vstack(q)


def sums(d, z, p, kind, g, G):
    """Per week: products, squares, pairs with one spacing, pairs with two clear spacings. A station-day counts by its pairs, up to five"""
    n = np.unique(d["station_day"][p[:, 0]], return_inverse=True, return_counts=True)
    w = (np.minimum(n[2], FULL) / n[2])[n[1]]
    a, b = z[p[:, 0]], z[p[:, 1]]
    known = np.isfinite(kind)
    return np.array([np.bincount(g[p[:, 0]], v, G) for v in (w * a * b, w * (a * a + b * b) / 2, w * (kind == 1), w * known)])


def value(S, T, own=OWN, times=1.0):
    """S one recording, T within 1.5 h, both summed over weeks"""
    one, near = S[0] / S[1], T[0] / T[1]
    chance, agree = S[2] / S[3], T[2] / T[3]
    f = np.clip(times * (agree - chance) / (1 - chance), 0, 0.9)
    return np.array([one - (near - f * own) / (1 - f), one, near, f, one - near])


def estimate(d, z, p, q, kp, kq, **o):
    """Value, 95% range from leaving out one week at a time, Student's t with the number of equal weeks that the weights are worth"""
    g = np.unique(A.weeks(d["station_day"]), return_inverse=True)[1]
    G = g.max() + 1
    S, T = sums(d, z, p, kp, g, G), sums(d, z, q, kq, g, G)
    v = value(S.sum(1), T.sum(1), **o)
    use = np.flatnonzero(S[1] + T[1] > 0)
    L = np.array([value(S.sum(1) - S[:, k], T.sum(1) - T[:, k], **o) for k in use])
    se = np.sqrt((len(use) - 1) / len(use) * ((L - L.mean(0)) ** 2).sum(0))
    worth = S[1].sum() ** 2 / (S[1] ** 2).sum()
    h = student.ppf(0.975, worth - 1) * se
    return v, v - h, v + h, len(use), worth


def kinds(p, kind_of):
    return np.array([kind_of.get((min(a, b), max(a, b)), np.nan) for a, b in p])


def verdict(lo, hi):
    return "MORE ALIKE TOGETHER" if lo > FADE else "LITTLE OR NOTHING" if hi < LINE else "OPEN"


def show(name, e):
    v, lo, hi, weeks, worth = e
    print(f"  {name:58s} {v[0]:+.3f} ({lo[0]:+.3f} to {hi[0]:+.3f})  one recording {v[1]:+.3f}, within 1.5 h {v[2]:+.3f}, heard twice {v[3]:.1%}")


def taken_out(d, p, *columns):
    return A.without(d, p, *columns)


def score():
    for name, names in (("Entrance of the Gulf of Maine, 2022 to 2025", ENTRANCE), ("Inside the Gulf, no vote", INSIDE)):
        d, kind_of = load(names)
        p, q = sets(d)
        kp, kq = kinds(p, kind_of), kinds(q, kind_of)
        count = np.log([(d["recording"] == r).sum() for r in d["recording"]])
        z = taken_out(d, p, count)
        e = estimate(d, z, p, q, kp, kq)
        print(f"{name}: {len(p)} pairs in one recording, {len(q)} within 1.5 h, {e[3]} weeks worth {e[4]:.1f}. Two clear spacings in {np.isfinite(kp).sum()} and {np.isfinite(kq).sum()}")
        show("planned", e)
        print(f"    likeness as published, one recording less within 1.5 h: {e[0][4]:+.3f} ({e[1][4]:+.3f} to {e[2][4]:+.3f})")
        print(f"    -> {verdict(e[1][0], e[2][0])}")
        for own in (0.5, 0.85, 1.0):
            show(f"a whale is like itself by {own}", estimate(d, z, p, q, kp, kq, own=own))
        for times in (0.5, 1.5, 2.0):
            show(f"whales heard twice {times} times as often", estimate(d, z, p, q, kp, kq, times=times))
        show("number of whales left in", estimate(d, P.centred(d, p), p, q, kp, kq))
        show("number, noise and loudness taken out", estimate(d, taken_out(d, p, count, d["noise"], d["snr"]), p, q, kp, kq))
        show("number, noise, loudness and clock taken out", estimate(d, taken_out(d, p, count, d["noise"], d["snr"], np.sin(np.pi * d["hour"] / 12), np.cos(np.pi * d["hour"] / 12)), p, q, kp, kq))
        far = lambda x: abs(P.turn(d["bearing"][x[:, 0]] - d["bearing"][x[:, 1]])) >= 25
        show("25 degrees apart or more", estimate(d, z, p[far(p)], q[far(q)], kp[far(p)], kq[far(q)]))
        slow = lambda x: (d["pace"][x] > 0.45).all(1)
        show("both slower than 0.45 s", estimate(d, z, p[slow(p)], q[slow(q)], kp[slow(p)], kq[slow(q)]))
        both = np.intersect1d(d["station_day"][p[:, 0]], d["station_day"][q[:, 0]])
        a, b = (np.isin(d["station_day"][x[:, 0]], both) for x in (p, q))
        show("only days with both sorts of pairs", estimate(d, z, p[a], q[b], kp[a], kq[b]))
        a, b = kp == -1, kq == -1
        if a.sum() > 20:
            show("only surely different whales, nothing to correct", estimate(d, z, p[a], q[b], np.where(a, 0., 0)[a], np.where(b, 0., 0)[b]))
        g = A.weeks(d["station_day"])
        L = [estimate(d, z, p[g[p[:, 0]] != u], q[g[q[:, 0]] != u], kp[g[p[:, 0]] != u], kq[g[q[:, 0]] != u]) for u in np.unique(g[p[:, 0]])]
        print(f"    one week left out: value {min(x[0][0] for x in L):+.3f} to {max(x[0][0] for x in L):+.3f}, upper end up to {max(x[2][0] for x in L):+.3f}, lower end up to {max(x[1][0] for x in L):+.3f}")
        if names is ENTRANCE:
            for s in names:
                y = np.array([x[-8:-4] for x in d["station_day"]])
                m = y == s if s != "2024" else (y >= "2024")
                show(f"season {s}", estimate(d, z, p[m[p[:, 0]]], q[m[q[:, 0]]], kp[m[p[:, 0]]], kq[m[q[:, 0]]]))


def worlds(unevens, reps=1000):
    d, kind_of = load(ENTRANCE)
    p, q = sets(d)
    d["pace"][:] = np.nan                                  # from here on no real pace is within reach
    c = np.unique(p)
    clear = np.zeros(len(d["hour"]), bool)
    clear[np.unique(np.array(list(kind_of)))] = True
    rec, ri = np.unique(d["recording"][c], return_inverse=True)
    hour = np.array([d["hour"][c][ri == k][0] for k in range(len(rec))])
    day = np.array([d["station_day"][c][ri == k][0] for k in range(len(rec))])
    prev = {}                                              # whales a whale may be again
    for a, b in q:
        a, b = (a, b) if d["hour"][a] > d["hour"][b] else (b, a)
        prev.setdefault(a, []).append(b)
    order = sorted(prev, key=lambda x: d["hour"][x])
    place = {k: n for n, k in enumerate(c)}
    print(f"{len(p)} and {len(q)} pairs, {reps} worlds each. Likeness within the hour 0.35, a whale with itself 0.68")
    w = np.unique(d["station_day"][q[:, 0]], return_inverse=True, return_counts=True)
    w = (np.minimum(w[2], FULL) / w[2])[w[1]]
    fade = 0.35 * (1 - np.average(np.exp(-abs(d["hour"][q[:, 0]] - d["hour"][q[:, 1]]) / 6), weights=w))
    print(f"Likeness fades with a scale of 6 h, which alone makes {fade:+.3f}")
    for uneven in unevens:
        for more in (0.0, 0.12, 0.2):
            rng, out = np.random.default_rng(1), []
            for _ in range(reps):
                size = {u: np.exp(uneven * rng.normal()) for u in np.unique(day)}
                level = np.zeros(len(rec))
                for u in np.unique(day):
                    k = np.flatnonzero(day == u)
                    C = np.exp(-abs(hour[k][:, None] - hour[k]) / 6)
                    level[k] = np.linalg.cholesky(C + 1e-9 * np.eye(len(k))) @ rng.normal(size=len(k))
                own = rng.normal(size=len(c))
                name = np.arange(len(c))
                for a in order:
                    if rng.random() < 0.28:
                        b = prev[a][rng.integers(len(prev[a]))]
                        if not (name[ri == ri[place[a]]] == name[place[b]]).any():
                            name[place[a]] = name[place[b]]
                            r = (OWN - 0.35) / (0.65 - more)
                            own[place[a]] = r * own[place[b]] + np.sqrt(1 - r * r) * own[place[a]]
                z = np.full(len(d["hour"]), np.nan)
                z[c] = (np.sqrt(0.35) * level[ri] + np.sqrt(more) * rng.normal(size=len(rec))[ri] + np.sqrt(0.65 - more) * own) * np.array([size[x] for x in day])[ri]
                def spacing(x):
                    k = (name[[place[a] for a in x[:, 0]]] == name[[place[b] for b in x[:, 1]]]) | (rng.random(len(x)) < 0.12)
                    return np.where(clear[x].all(1), np.where(k, 1.0, -1.0), np.nan)
                e = estimate(d, z, p, q, spacing(p), spacing(q))
                out.append((e[0][0], e[1][0], e[2][0], e[0][3], e[0][4]))
            v, lo, hi, f, raw = np.array(out).T
            print(f"  days {'very uneven' if uneven else 'even       '}, being together adds {more:.2f}: middle {np.median(v):+.3f} (uncorrected {np.median(raw):+.3f}), heard twice {np.median(f):.1%}, middle half width {np.median(hi - lo) / 2:.3f}; "
                  f"range holds the truth {np.mean((lo <= more + fade) & (hi >= more + fade)):.1%}; more alike {np.mean(lo > FADE):.0%}, little or nothing {np.mean((lo <= FADE) & (hi < LINE)):.0%}, open {np.mean((lo <= FADE) & (hi >= LINE)):.0%}")


if __name__ == "__main__":
    score() if sys.argv[1] == "score" else worlds([float(x) for x in sys.argv[2:]] or [0.0, 0.8])
