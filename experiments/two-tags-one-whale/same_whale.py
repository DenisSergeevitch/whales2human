"""How far apart do two tags put the same dive when both sit on one whale? The truth is zero.

same_whale.py DIR --dev   counts, clocks and the first three departures of 248 (development), published Dominica counts
same_whale.py DIR         the score: the other departures of 248, all of 250, and the Dominica rules with that error

DIR holds Supplementary_data.Rdata, clall.txt, s19a.csv and S06/. Prints no click times and no depths of single clicks. Rules: plan.md
"""
import csv
import hashlib
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
import rdata
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion-stop"))
import companion_stop as cs  # noqa: E402

DEV = 3                                       # departures of 248 read before the plan
UP, DEEP, NEAR = 10.0, 200.0, 90.0            # m, m, s
SPEED = (.5, 3.0)                             # m/s, a believable start of a descent
CLOCK, DRIFT, AT = 6586.8326, .0398 / 3600, 1.96 * 3600   # 248a minus 248b by clicks on both lists, s; #429's drift; time on a
SKIP = {"sw15_091a": (6432, 11.23)}           # the pressure record leaves these seconds out
PAIRS = {"sw14_119": "ab", "sw15_061": "bc", "sw15_078": "abc", "sw15_090": "ab", "sw15_091": "ab"}
SEED = 20261222
PUBLISHED = (("T-1428, second below 2 m after the first", 4.0), ("T-1428, 'at once' limit", 3), ("T-1384, 'within 10 s'", 10),
             ("T-1384, 'within 60 s'", 60), ("T-1405, last minute", 60), ("T-1442, two minutes", 120), ("T-1229 (#1274), silence", 180))


def check(folder):
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        known, name = line.split()
        with open(folder / name, "rb") as h:
            assert hashlib.file_digest(h, "sha256").hexdigest() == known, name


def minutes(path):
    m = rdata.read_rda(path)["mtab"]
    out = {}
    for tag in ("sw19_248a", "sw19_248b", "sw19_250a", "sw19_250b"):
        g = m[m.ind == tag].sort_values("datetime")
        out[tag] = g.datetime.to_numpy(float), g.depth_first.to_numpy(float)
    return out


def start(clicks, minute):
    """UTC second at which a tag's own time is zero: lays its minute depths on the depths of its click list."""
    (s, z), (t, d) = clicks, minute
    guess, best = t[0] - 1800, None
    for step, reach in ((5, 7200), (.5, 10), (.02, 1)):
        tries = np.arange(guess - reach, guess + reach + step / 2, step)
        miss = []
        for o in tries:
            j = np.clip(np.searchsorted(s, t - o), 1, len(s) - 1)
            ok = (s[j] - s[j - 1] < 3) & (d > 50)
            miss.append(np.median(np.abs(np.interp(t - o, s, z) - d)[ok]) if ok.sum() > 30 else np.inf)
        guess, best = tries[int(np.argmin(miss))], min(miss)
    return guess, best


def edge(t, z, zero=0., down=True):
    """Moments of crossing 10 m next to each dive below 200 m, drawn back from the two nearest deeper minute samples."""
    z = z - zero
    if not down:
        return -edge(-t[::-1], z[::-1])[::-1]
    out, shallow = [], np.flatnonzero(z < UP)
    for k in np.flatnonzero((z[1:] >= DEEP) & (z[:-1] < DEEP)) + 1:
        i = np.searchsorted(shallow, k) - 1
        if i < 0 or shallow[i] + 2 >= len(z):
            continue
        k = shallow[i] + 1
        v = (z[k + 1] - z[k]) / (t[k + 1] - t[k])
        if SPEED[0] <= v <= SPEED[1]:
            out.append(t[k] - (z[k] - UP) / v)
    return np.unique(out)


def lags(a, b):
    """b minus a for each event of a with one event of b within 90 s."""
    out = [(x, b[np.abs(b - x).argmin()] - x) for x in a if len(b)]
    return np.array([(x, y) for x, y in out if abs(y) < NEAR]).reshape(-1, 2)


def zero(z):
    return np.median(z[z < 5])


def through(s, z, depth, sign=1):
    """Passages through a depth between two clicks at most 3 s apart; within a minute only the first counts."""
    y = sign * (z - depth)
    k = np.flatnonzero((y[:-1] < 0) & (y[1:] >= 0) & (np.diff(s) <= 3))
    t = s[k] - y[k] / (y[k + 1] - y[k]) * np.diff(s)[k]
    return t[np.diff(t, prepend=-np.inf) > 60]


def pressure(folder):
    tags = {}
    for d, g in PAIRS.items():
        for x in g:
            m = loadmat(folder / f"{d}{x}prh10.mat", variable_names=["p", "fs"])
            tags[d + x] = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
    return tags


def gone(tag, p, fs, surface):
    """Last moments above `surface` before each passage below 200 m, and when the whale came up, on the clock of the date."""
    up, deep = np.flatnonzero(p < surface), np.flatnonzero(np.diff((p >= DEEP).astype(int)) == 1) + 1
    k = np.searchsorted(up, deep) - 1
    at = np.unique(up[k[k >= 0]] + 1) / fs
    at = at[at <= cs.SPAN.get((tag[:8], 0, tag), (0, np.inf))[1]]
    when, length = SKIP.get(tag, (np.inf, 0))
    return at + np.where(at > when, length, 0) + cs.SHARED_CLICKS[tag[:8]][0][tag]


def together(tags, surface, reach=60):
    """Signed gaps, second tag minus first, of the departures of two tagged whales within a minute."""
    out = []
    for d, g in PAIRS.items():
        for x, y in combinations([d + k for k in g], 2):
            out += [(x[2:] + y[-1], v) for _, v in lags(gone(x, *tags[x], surface), gone(y, *tags[y], surface)) if abs(v) < reach]
    return out


def tell(name, v):
    v = np.asarray(v)
    text = f"  {name:46s} {len(v):2d}  median {np.median(v):+6.2f} s, from {v.min():+6.2f} to {v.max():+6.2f}, median size {np.median(np.abs(v)):5.2f}"
    if len(v) >= 5:
        many = np.median(np.random.default_rng(SEED).choice(v, (9999, len(v))), 1)
        text += f", 95% of resamples {np.quantile(many, .025):+.2f} to {np.quantile(many, .975):+.2f}"
    print(text)


def codas(path):
    """Clock from codas that both tags list, one set credited to each wearer: the travel time cancels in the mean."""
    rows = {}
    for r in csv.DictReader(open(path, newline="")):
        n = int(float(r["nClicks"]))
        if n >= 4 and r["Focal"] not in ("", "nan"):
            tag = r["REC"][:6]
            rows.setdefault(tag, []).append((float(r["TsTo"]), n, [float(r[f"ICI{i}"]) for i in range(1, min(n, 40))], float(r["Focal"]) == 1))
    for a, b, click in (("sw119a", "sw119b", 1870.17), ("sw090a", "sw090b", 1449.72), ("sw091a", "sw091b", 2000.24)):
        found = [(x[0] - y[0], x[3], y[3]) for x in rows[a] for y in rows[b]
                 if x[1] == y[1] and abs(x[0] - y[0] - click) < 5 and np.allclose(x[2], y[2], atol=.001, rtol=0)]
        A, B = ([v for v, p, q in found if (p, q) == w] for w in ((True, False), (False, True)))
        yield a + b[-1], click, A, B


def main():
    folder, dev = Path(sys.argv[1]), sys.argv[2:] == ["--dev"]
    check(folder)
    minute, clicks = minutes(folder / "Supplementary_data.Rdata"), cs.read(folder / "clall.txt")
    a, b = "sw19_248a", "sw19_248b"
    zeros = {t: zero(z) for t, (_, z) in minute.items()}
    begin = {t: start(clicks[t], minute[t]) for t in (a, b, "sw19_250a")}
    slip = CLOCK - (begin[b][0] - begin[a][0])        # seconds to add to b's UTC times
    print("clocks: " + ", ".join(f"{t[5:]} minute depths fit its click list to {m:.2f} m" for t, (_, m) in begin.items()))
    print(f"  the UTC stamps put 248b {slip:+.2f} s off the clock of the shared clicks; corrected below. 250b has no click list, so 250 keeps its stamps")
    for name, down in (("leaving the surface (10 m)", True), ("coming up (10 m)", False)):
        print(name)
        for x, y, move in ((a, b, slip), ("sw19_250a", "sw19_250b", 0)):
            for how, o in (("as the depth rule reads it", (0, 0)), ("each tag from its own zero", (zeros[x], zeros[y]))):
                v = lags(edge(*minute[x], o[0], down), edge(minute[y][0] + move, minute[y][1], o[1], down))[:, 1]
                if x == a:
                    v = v[:DEV] if dev else v[DEV:]
                elif dev:
                    print(f"  {x[5:]}b: {len(v)} events on both tags, not read")
                    break
                tell(f"{x[5:]}b, {how}", v)
    print("248 inside the dive, on the clock of the shared clicks")
    (s, z), (u, w) = clicks[a], clicks[b]
    u = u + CLOCK + DRIFT * (u + CLOCK - AT)
    split = np.sort(gone_minutes(minute[a], begin[a][0]))[DEV]
    for depth, sign in ((300, 1), (900, 1), (900, -1)):
        p, q = through(s, z, depth, sign), through(u, w, depth, sign)
        v = lags(p, q)
        v = v[v[:, 0] < split, 1] if dev else v[v[:, 0] >= split, 1]
        if len(v):
            tell(f"{'down' if sign > 0 else 'up'} through {depth} m", v)
    print("Dominica clocks from codas on both lists, credited to each wearer")
    for name, click, A, B in codas(folder / "s19a.csv"):
        text = f"  {name}: {len(A)} and {len(B)} codas"
        if not dev and A and B:
            text += f", clock differs from the one in use by {1000 * ((np.median(A) + np.median(B)) / 2 - click):+.0f} ms, travel time {1000 * (np.median(B) - np.median(A)) / 2:+.1f} ms"
        print(text)
    tags = pressure(folder / "S06")
    print("Dominica, two whales, departures within a minute of each other")
    seen = {}
    for surface in (10., 2.):
        r = together(tags, surface)
        g = np.array([abs(v) for _, v in r])
        seen[surface] = r
        print(f"  last above {surface:.0f} m: {len(g)} pairs, median {np.median(g):.1f} s, within 3 s {(g <= 3).sum()}, within 10 s {(g <= 10).sum()}; by pair {dict(Counter(k for k, _ in r))}")
    if dev:
        return
    v = {}
    for x, y, move in ((a, b, slip), ("sw19_250a", "sw19_250b", 0)):
        v[x] = lags(edge(*minute[x]), edge(minute[y][0] + move, minute[y][1]))[:, 1][DEV if x == a else 0:]
    size, wide = max(abs(np.median(q)) for q in v.values()), np.std(v[a], ddof=1)
    print(f"error for the rerun: a constant of up to {size:.2f} s for each pair of tags, {wide:.2f} s from dive to dive")
    limit = size + 2 * wide
    for name, lag in PUBLISHED:
        print(f"  {name:42s} {lag:5.1f} s  {'above' if lag > 2 * limit else 'below' if lag < limit / 2 else 'near'} the error of {limit:.1f} s")
    rng = np.random.default_rng(SEED)
    for surface, r in seen.items():
        names, at = np.unique([k for k, _ in r], return_inverse=True)
        g = np.array([q for _, q in r])
        for scale, word in ((size, "Norway's size"), (5 * .73, "5 m between the tags")):
            err = rng.uniform(-scale, scale, (9999, len(names)))[:, at] + rng.normal(0, wide, (9999, len(g)))
            both, none = np.abs(g + err), np.abs(err)
            print(f"  above {surface:.0f} m, {word}: with the error added median {np.quantile(np.median(both, 1), .05):.1f} to {np.quantile(np.median(both, 1), .95):.1f} s,"
                  f" within 10 s {np.quantile((both <= 10).sum(1), .05):.0f} to {np.quantile((both <= 10).sum(1), .95):.0f} of {len(g)}, 'at once' in {np.mean((both <= 3).mean(1) >= .5):.0%};"
                  f" from the error alone a median this large in {np.mean(np.median(none, 1) >= np.median(np.abs(g))):.2%}")
        print("  spread inside one pair of tags, free of any constant: " + ", ".join(f"{n} {np.ptp(g[at == i]):.1f} s ({(at == i).sum()})" for i, n in enumerate(names) if (at == i).sum() > 1))


def gone_minutes(minute, begin):
    return edge(*minute) - begin


if __name__ == "__main__":
    main()
