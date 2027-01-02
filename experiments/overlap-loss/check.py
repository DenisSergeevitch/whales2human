#!/usr/bin/env python3
"""A second program for plan.md, written from its text and without loss.py. It shares the finder under test (array_codas.py,
unchanged), the thinned sound and the ship's way from far_groups.py. Pair rules, pulse spacing, cuts and draws are its own.

  check.py table OUT         K and its limits once more from OUT/plants.csv and OUT/made.csv
  check.py again DATA [N]    N new plants (1500) with other draws, callers less than 4 degrees apart
"""
import csv, math, pathlib, statistics, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.stats import t as student

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
RATE, C = 50000, 36.56 / 1.538                                        # samples a second; ms between phones 3 and 4
HP, LP = butter(2, 2500, "high", fs=RATE, output="sos"), butter(2, 12000, "low", fs=RATE, output="sos")
PIECES = [("0036", 8), ("0045", 6), ("0058", 10), ("0135", 11)]       # first minute and number of files


def band(near, local, blocks):
    """near, local: lists of (block, kept). Ratio of the two shares and its 95% limits, blocks left out in turn."""
    def log_ratio(skip=None):
        a, b = ([k for q, k in some if q != skip] for some in (near, local))
        return math.log(statistics.fmean(a)) - math.log(statistics.fmean(b))
    x, out = log_ratio(), [log_ratio(q) for q in blocks]
    n, m = len(out), statistics.fmean(out)
    half = student.ppf(.975, n - 1) * math.sqrt((n - 1) / n * sum((v - m) ** 2 for v in out))
    return f"{math.exp(x):.4f} ({math.exp(x - half):.4f} to {math.exp(x + half):.4f}), {n} blocks"


def table(out):
    rows = list(csv.DictReader(open(out / "plants.csv", newline="")))
    for want in ("close", "wide", "groups"):
        part = {"near": [], "local": []}
        for r in rows:
            if r["what"] == want and r["arm"] in part:
                lag, (lo, hi) = float(r["lag_found"]), ((.05, 1.) if r["arm"] == "near" else (3., 10.))
                part[r["arm"]].append((int(r["block"]), float(r["found"] == want and lo <= lag < hi)))
        print(f"{want}: {len(part['near'])} near, {len(part['local'])} local, K {band(part['near'], part['local'], sorted({b for b, _ in part['near'] + part['local']}))}")
    lost = [1 - int(r["host_back"]) for r in rows if r["what"] == "close" and r["arm"] == "background"]
    print(f"hosts lost beside background alone: {sum(lost)} of {len(lost)}")
    m = [tuple(int(v) for v in r.values()) for r in csv.DictReader(open(out / "made.csv", newline=""))]
    k = lambda some: math.log(np.prod([(sum(f for w, _, _, f in some if w == i) / sum(p for w, _, p, _ in some if w == i)) ** (1 - 2 * i) for i in (0, 1)]))
    x = [k([r for r in m if r[1] != b]) for b in sorted({r[1] for r in m})]; n = len(x); half = student.ppf(.975, n - 1) * np.std(x) * math.sqrt(n - 1)
    print(f"made-up codas: near {sum(f for w, _, _, f in m if w == 0)} of {sum(p for w, _, p, _ in m if w == 0)}, local {sum(f for w, _, _, f in m if w == 1)} of {sum(p for w, _, p, _ in m if w == 1)}, K {math.exp(k(m)):.4f} ({math.exp(k(m) - half):.4f} to {math.exp(k(m) + half):.4f}), {n} blocks")


# ---------------------------------------------------------------- new plants
def again(data, n):
    import array_codas as ac, far_groups as fg
    ship = np.array([[float(r[k]) for k in ("minute", "speed_ms", "course", "heading")] for r in csv.DictReader(open(HERE.parent / "far-groups-ship.csv", newline=""))])
    way, wire = fg.Array(tuple(ship.T)), ((1, 2), 0, -37.96)
    listed = list(csv.DictReader(open(HERE.parent / "far-groups-codas.csv", newline="")))
    top = max(abs(float(r["delay_ms"])) for r in listed) - .4
    spacing = {int(r["row_idx"]): (float(r["ipi_34_ms"] or 0), r["reliable"] == "1") for r in csv.DictReader(open(HERE.parent / "hawaii-within-group-ipis.csv", newline=""))}
    grid = np.arange(30 * 60, 120 * 60, 1.0); head = np.unwrap(np.radians(way.at(grid / 60)[1]))

    def coda(t, delay, ipi):
        """t: click times. None if it belongs to no group."""
        m = t[0] / 60
        for leg, (lo, hi, side) in fg.LEGS.items():
            if lo <= m <= hi and abs(delay) < top:
                b = (np.degrees(np.interp(t[0], grid, head)) + side * np.degrees(np.arccos(np.clip(-delay / C, -1, 1)))) % 360
                for g, limits in fg.GROUPS.items():
                    if leg in limits and limits[leg][0] <= b <= limits[leg][1]:
                        return dict(t=t, delay=delay, ipi=ipi, where=(g, leg), b=b)

    def pair(p, q):
        """Two whales of one group, less than 4 degrees apart, by T-1475's rule."""
        if p is None or q is None or p["where"] != q["where"]: return False
        dt, dd, db = abs(p["t"][0] - q["t"][0]), abs(p["delay"] - q["delay"]), abs(p["b"] - q["b"])
        if dt < .05 and dd < .2 or np.abs(np.subtract.outer(p["t"], q["t"])).min() <= .002: return False
        if dt <= 2 and len(p["t"]) == len(q["t"]) and np.abs(np.diff(p["t"]) - np.diff(q["t"])).max() <= .010: return False
        both = p["ipi"][1] and q["ipi"][1]; di = abs(p["ipi"][0] - q["ipi"][0])
        return db < 4 and (both and di >= .25 - 1e-9 or db >= 1.5 and dd >= .4 and not (both and di < .15 - 1e-9))

    def pulses(x, x0, t):
        """Spacing of the pulses on phones 4 and 5, and whether to rely on it."""
        def top_of(r):
            s = np.array([r[max(0, i - 3) : i + 4].mean() for i in range(600)]); q = np.arange(100, 350); v = s[q] + .5 * np.where(2 * q < 600, s[np.minimum(2 * q, 599)], 0)
            mid = np.sort(v)[125]; return q[v.argmax()] / 50, (v.max() - mid) / (1.4826 * np.sort(np.abs(v - mid))[125])
        got = []
        for row in (1, 2):
            for u in t:
                i = int(round((u - x0) * RATE)); w = x[row, i - 600 : i + 1000].astype(float)
                for f in (HP, LP): w = sosfilt(f, sosfilt(f, w)[::-1])[::-1]
                r = np.correlate(w, w, "full")[1599 : 2199]; got.append(np.abs(r) / r[0])
        k = len(t); (a, za), (b, zb), (c, zc) = top_of(np.mean(got[:k], 0)), top_of(np.mean(got[k:], 0)), top_of(np.mean(got, 0))
        return c, zc >= 3.5 and za >= 2.5 and zb >= 2.5 and abs(a - b) <= .2 + 1e-9

    def kept(c): return [r for r in ac.table(c) if r[5] in ("coda", "three") and r[6] <= 8]

    rng, sea, pool = np.random.default_rng(5599), [], {}
    for first, many in PIECES:
        names = sorted((data / "s50").glob("1706_20170719_*.npy")); i = next(k for k, p in enumerate(names) if p.name[14:18] == first)
        x = np.concatenate([np.load(p) for p in names[i : i + many]], 1); t0 = int(first[:2]) * 3600 + int(first[2:]) * 60 + 46.0
        c, _ = ac.clicks(x.astype(np.float32), wire); c[:, 0] += t0                # the whole piece at once, not minute by minute
        sea.append((x, t0, c)); end = t0 + x.shape[1] / RATE; some = []
        for k, r in enumerate(listed):
            if k not in spacing or not t0 <= float(r["start"]) < end: continue
            t = float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps_ms"].split()])] / 1000; d = float(r["delay_ms"])
            far = c[np.abs(c[:, 2] - d) > .3, 0]
            if t[0] >= t0 + 5 and t[-1] <= end - 5 and not any(((far > u - .003) & (far < u + .014)).any() for u in t): some.append(coda(t, d, spacing[k]))
        for h in some:
            for d in some:
                if h is not d and h["where"] == d["where"] and 10 <= abs(h["t"][0] - d["t"][0]) <= 60 and pair(h, coda(d["t"] - d["t"][0] + h["t"][0] + 2, d["delay"], d["ipi"])):
                    pool.setdefault(h["where"][1], []).append((len(sea) - 1, h, d))

    def free(c, t, d):
        wide = 1.5 * np.diff(t).max() + .05; q = c[(c[:, 0] > t[0] - wide) & (c[:, 0] < t[-1] + wide), 2]; return not (np.abs(q - d) <= .15).any()

    def place(x, t0, c, h, d, lo, hi):
        end = t0 + x.shape[1] / RATE
        for _ in range(30):
            s = h["t"][0] + rng.uniform(lo, hi) * (1 if rng.random() < .5 else -1)
            if t0 + 6 < s < end - 9:
                new = coda(d["t"] - d["t"][0] + s, d["delay"], d["ipi"])
                if pair(h, new) and free(c, new["t"], d["delay"]): return new

    ramp = np.ones(800); ramp[:25] = np.sin(np.pi * (np.arange(25) + .5) / 50) ** 2; ramp[-25:] = ramp[24::-1]
    near, local, done = [], [], {}
    for leg, weight in {"1": 61, "2": 21, "4": 13, "5b": 14}.items():
        for _ in range(round(n * weight / 109)):
            for _ in range(50):
                k, h, d = pool[leg][rng.integers(len(pool[leg]))]; x, t0, c = sea[k]
                places = [place(x, t0, c, h, d, *w) for w in ((.05, 1.), (3., 10.))]
                if all(places): break
            else: continue
            done[leg] = done.get(leg, 0) + 1
            for new, (lo, hi), out in zip(places, ((.05, 1.), (3., 10.)), (near, local)):
                a = max(t0, t0 + math.floor(new["t"][0] - t0) - 6.0); b = min(t0 + x.shape[1] / RATE, a + 16.0)     # 16 s are searched anew
                i0 = int(round((a - t0) * RATE)); y = x[:, i0 : int(round((b - t0) * RATE))].astype(np.float32); shift = int(round((new["t"][0] - d["t"][0]) * RATE))
                for u in d["t"]:
                    for row, late in enumerate((d["delay"] / 1000, 0, 0)):
                        i = int(round((u + late - .002 - t0) * RATE)); y[row, i + shift - i0 : i + shift - i0 + 800] += ramp * x[row, i : i + 800]
                f, _ = ac.clicks(y, wire); f[:, 0] += a; lo_, hi_ = a + (1.5 if a > t0 else 0), b - 1.5
                f = np.concatenate([c[(c[:, 0] < lo_) & (c[:, 0] > a - 25)], f[(f[:, 0] >= lo_) & (f[:, 0] < hi_)], c[(c[:, 0] >= hi_) & (c[:, 0] < b + 25)]])
                rows = kept(f); H = [r for r in rows if abs(r[0] - h["t"][0]) < .5 and abs(r[3] - h["delay"]) < .3]; D = [r for r in rows if abs(r[0] - new["t"][0]) < 1 and abs(r[3] - d["delay"]) < .3]
                best = sorted((abs(p[0] - h["t"][0]) + abs(q[0] - new["t"][0]), i, j) for i, p in enumerate(H) for j, q in enumerate(D) if p is not q); ok = False
                if best:
                    p, q = H[best[0][1]], D[best[0][2]]; made = []
                    for r in (p, q):
                        t = r[0] + np.r_[0, np.cumsum(r[7])]; inside = t[0] > a + .02 and t[-1] < b - .03
                        made.append(coda(t, r[3], pulses(y if inside else x, a if inside else t0, t)))
                    ok = pair(*made) and lo <= abs(p[0] - q[0]) < hi
                out.append((int(h["t"][0] // 120), float(ok)))
    print(f"new plants by leg {done}, pairs to copy {sum(map(len, pool.values()))}")
    print(f"kept {np.mean([k for _, k in near]):.3f} near, {np.mean([k for _, k in local]):.3f} local, K {band(near, local, sorted({b for b, _ in near + local}))}")


if __name__ == "__main__":
    if sys.argv[1] == "table": table(pathlib.Path(sys.argv[2]))
    else: again(pathlib.Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1500)
