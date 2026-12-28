"""What was measured before the plan was public. No pace of a Canadian recording was put beside its hour. See plan.md.

  python3 -I before.py same TABLES        is the compiled search the same as the original?
  python3 -I before.py control CLICKS     Northeast Channel 2023 to 2025 with one hydrophone, against the whales told by direction
  python3 -I before.py mixtures TABLES    recordings made of 1 to 4 whales, hours dropped on reading
  python3 -I before.py noise TABLES       what more noise does to the pace, all hours together
  python3 -I before.py power TABLES       after control. Real hours, made-up paces

CLICKS holds 2023.parquet and 2024.parquet of the release whale-minutes. Needs numpy, scipy, numba, pyarrow.
"""
import concurrent.futures
import csv
import datetime
import glob
import gzip
import json
import sys
import time
import zlib

import numpy as np

import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import day_pace as p

import air_gun_pause as guns
import chain
import daylight

pct = lambda x: 100 * (np.exp(x) - 1)
UNITS = p.HERE / "control.csv"


def draws(e, groups, n=2000):
    _, g = np.unique(groups, return_inverse=True)
    s, c = np.bincount(g, e), np.bincount(g)
    r = np.random.default_rng(0).integers(len(s), size=(n, len(s)))
    return np.quantile(s[r].sum(1) / c[r].sum(1), [0.025, 0.975])


# ---- recordings of stations 14 and 16 whose peaks are all kept. Names, days and hours are not returned

def minutes(path):
    out = []
    with gzip.open(path, "rt") as lines:
        for line in lines:
            r = json.loads(line)
            if r.get("peaks"):
                out.append([(np.array(a["tc"]), np.array(b[0]), np.array(b[1])) if a and b else None for a, b in zip(r["pieces"], r["peaks"])])
    return out


def lonely(path):
    """Recordings with a whale in six minutes or more in which no second one is noticed."""
    out = []
    for M in minutes(path):
        if sum(m is not None for m in M) >= 6 and not any(p.second(*m, i) for i, m in enumerate(M) if m):
            v = p.pace([m[0] for m in M if m])
            if np.isfinite(v):
                out.append((M, v))
    return out


def mixed(job):
    whales, seed = job
    rng, chains, noticed = np.random.default_rng(seed), [], []
    for i in range(min(len(M) for M, _ in whales)):
        t, q = [], []
        for j, (M, _) in enumerate(whales):
            if M[i] is None:
                continue
            tc, tt, qq = M[i]
            k = np.ones(len(tt), bool) if j == 0 else (guns.echoes(tc, tt) >= 0) | (np.min(np.abs(tt[:, None] - tc[None]), axis=1) < 1e-3)
            t.append(tt[k] + (rng.uniform(-0.7, 0.7) if j else 0))
            q.append(qq[k])
        if t:
            t, q = np.concatenate(t), np.concatenate(q)
            o = np.argsort(t)
            t, q = guns.highest(t[o], q[o])
            found = chain.whale(t, q, seed * 20 + i)
            if found:
                chains.append(found[0])
                noticed.append(p.second(found[0], t, q, seed * 20 + i + 7))
    v = [w for _, w in whales]
    return len(whales), p.pace(chains), np.mean(v), min(v), np.mean(noticed) if noticed else np.nan


def mixtures(folder):
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        P = [r for part in pool.map(lonely, sorted(glob.glob(f"{folder}/development/part-*.gz"))) for r in part]
        rng = np.random.default_rng(3)
        rng.shuffle(P)
        print(f"{len(P)} recordings of stations 14 and 16 with one whale. Spread of their pace, log: {np.std([v for _, v in P]):.3f}")
        jobs = [([P[k] for k in rng.choice(len(P), n, False)], 1000 + i + 10000 * n) for n in (1, 2, 3, 4) for i in range(400)]
        R = np.array(list(pool.map(mixed, jobs, chunksize=10)))
    for n in (1, 2, 3, 4):
        k = (R[:, 0] == n) & np.isfinite(R[:, 1])
        e = R[k, 1] - R[k, 2]
        c = draws(e, np.arange(len(e)))
        few = k & (R[:, 4] < 1 / 3)
        print(f"{n} whale(s), {k.sum()} recordings: against the mean of their paces {pct(e.mean()):+.1f}% ({pct(c[0]):+.1f} to {pct(c[1]):+.1f}), below the fastest by 5% or more in {100 * np.mean(R[k, 1] < R[k, 3] - 0.05):.0f}%, "
              f"a second whale noticed in {100 * np.nanmean(R[k, 4]):.0f}% of minutes. Only recordings with it in under a third of minutes: {few.sum()}, {pct((R[few, 1] - R[few, 2]).mean()):+.1f}%")


# ---- noise

def louder(path):
    """Three eighths of the recordings with all peaks kept: every peak lowered, those below 7 dB taken out, then all is searched again."""
    out = []
    with gzip.open(path, "rt") as lines:
        for line in lines:
            r = json.loads(line)
            crc = zlib.crc32(r["file"].split("/")[-1].encode()) % 2**31
            if not r.get("peaks") or crc % 8 > 2 or sum(map(bool, r["pieces"])) < p.MINUTES:
                continue
            row = []
            for less in LESS:
                chains, noticed = [], []
                for i, k in enumerate(r["peaks"]):
                    if k:
                        t, q = np.array(k[0]), np.array(k[1]) - less
                        t, q = t[q >= 7], q[q >= 7]
                        found = chain.whale(t, q, crc + i) if len(t) else None
                        if found:
                            chains.append(found[0])
                            noticed.append(p.second(found[0], t, q, crc + i))
                v = p.pace(chains)
                row += [v, np.mean(noticed) if np.isfinite(v) else np.nan]
            out.append((crc % 8, zlib.crc32((r["station"] + r["day"]).encode()), *row))
    return out


LESS = (0, 1, 2, 3, 6)


def noise(folder):
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        R = np.array([r for part in pool.map(louder, sorted(glob.glob(f"{folder}/*/*part-*.gz"))) for r in part])
    for lab, k in (("first set", R[:, 0] == 0), ("second set", R[:, 0] > 0)):
        print(lab)
        lowered(R[k & np.isfinite(R[:, 2]), 1:])


def lowered(R):
    v, c = R[:, 1::2], R[:, 2::2]
    days, g = np.unique(R[:, 0], return_inverse=True)
    print(f"{len(R)} recordings with all peaks kept, {len(days)} days of a station. More noise against none, no hour read")
    r = np.random.default_rng(0).integers(len(days), size=(2000, len(days)))

    def mean(x):
        ok = np.isfinite(x)
        s, n = np.bincount(g[ok], x[ok], len(days)), np.bincount(g[ok], minlength=len(days))
        return np.r_[s.sum() / n.sum(), s[r].sum(1) / n[r].sum(1)]

    for i, less in enumerate(LESS[1:], 1):
        d, same, e = mean(v[:, i]) - mean(v[:, 0]), mean(v[:, i] - v[:, 0]), mean(c[:, i]) - mean(c[:, 0])
        q = lambda x: f"({np.quantile(x[1:], 0.025):+.1f} to {np.quantile(x[1:], 0.975):+.1f})"
        print(f"{less} dB: {np.isfinite(v[:, i]).mean():.0%} of recordings stay. Mean pace of the sample {pct(d[0]):+.1f}% {q(pct(d))}, "
              f"in the recordings that stay {pct(same[0]):+.1f}% {q(pct(same))}, a second whale noticed {100 * e[0]:+.1f} points {q(100 * e)}")


# ---- the Northeast Channel

def heard(job):
    """Published clicks of one recording with the directions thrown away."""
    name, t, q = job
    seed, chains, noticed = zlib.crc32(name.encode()) % 2**31, [], []
    for i, b in enumerate(np.arange(1.0, t[-1], 61.4)[:9]):
        k = (t >= b) & (t < b + 61.4)
        if k.sum() >= 25:
            tt, qq = guns.highest(t[k], q[k])
            found = chain.whale(tt, qq, seed + i)
            if found:
                chains.append(found[0])
                noticed.append(p.second(found[0], tt, qq, seed + i + 100))
    return name, p.pace(chains), np.mean(noticed) if noticed else np.nan


def control(folder):
    import pyarrow.parquet as pq

    rows = []
    for year in ("2023", "2024"):
        true = {}
        for r in csv.DictReader(gzip.open(p.HERE.parent / f"whale-minutes/whales/{year}.csv.gz", "rt")):
            if int(r["steady"]) >= 60:
                true.setdefault(r["recording"], []).append(np.log(float(r["interval"])))
        T = pq.read_table(f"{folder}/{year}.parquet", columns=["recording", "second", "loud"])
        code = T["recording"].combine_chunks()
        c, names = code.indices.to_numpy(), code.dictionary.to_pylist()
        t, q = T["second"].to_numpy().astype(float), T["loud"].to_numpy().astype(float)
        o = np.lexsort((t, c))
        c, t, q = c[o], t[o], q[o]
        at = np.r_[0, np.flatnonzero(np.diff(c)) + 1, len(c)]
        jobs = [(names[c[i]], t[i:j], q[i:j]) for i, j in zip(at[:-1], at[1:]) if names[c[i]] in true]
        with concurrent.futures.ProcessPoolExecutor(2) as pool:
            for name, v, noticed in pool.map(heard, jobs, chunksize=8):
                if np.isfinite(v):
                    h = (datetime.datetime.strptime(name, "%Y%m%dT%H%M%SZ") - datetime.datetime(2016, 1, 1)).total_seconds() / 3600
                    rows.append((year, name, h, v, np.mean(true[name]), len(true[name]), noticed))
    with open(UNITS, "w") as f:
        f.write("season,recording,hour,one_hydrophone,by_direction,whales,noticed\n")
        f.writelines(f"{a},{b},{h:.3f},{v:.5f},{m:.5f},{n},{s:.3f}\n" for a, b, h, v, m, n, s in rows)
    d = units()
    e, day = d["pace"] - d["true"], (d["t"] // 24).astype(int)
    print("Northeast Channel, February 2023 to April 2025. One chain a recording against the mean of the whales told by direction")
    for lab, k in (("1 whale", d["whales"] == 1), ("2 whales", d["whales"] == 2), ("3 whales", d["whales"] == 3), ("4 or more", d["whales"] >= 4)):
        c = draws(e[k], day[k])
        print(f"{lab:10s} {k.sum():5d} recordings {pct(e[k].mean()):+.1f}% ({pct(c[0]):+.1f} to {pct(c[1]):+.1f}), a second whale noticed in {100 * d['noticed'][k].mean():.0f}% of minutes")
    a, b = p.sides(d)
    print(f"two whales or more: {100 * np.mean(d['whales'][a] > 1):.0f}% of recordings by day, {100 * np.mean(d['whales'][b] > 1):.0f}% in the evening")
    for lab, k in (("all", d["whales"] > 0), ("one whale by direction", d["whales"] == 1), ("two or more", d["whales"] > 1)):
        x = p.part(d, k)
        print(lab)
        daylight.say("  one hydrophone", daylight.contrast(x, daylight.usual(x)))
        daylight.say("  the same recordings by direction", daylight.contrast(x, daylight.usual(x, x["true"])))
        daylight.say("  one hydrophone less direction", daylight.contrast(x, daylight.usual(x, x["pace"] - x["true"])))


def units():
    R = list(csv.DictReader(open(UNITS)))
    t = np.array([float(r["hour"]) for r in R])
    solar, unit = t + daylight.EAST["aeon1"] / 15, np.array([r["season"] for r in R])
    return dict(unit=unit, t=t, solar=solar % 24, day=np.array([f"{u} {int(s // 24)}" for u, s in zip(unit, solar)]),
                pace=np.array([float(r["one_hydrophone"]) for r in R]), true=np.array([float(r["by_direction"]) for r in R]),
                whales=np.array([int(r["whales"]) for r in R]), noticed=np.array([float(r["noticed"]) for r in R]))


# ---- power

def power(folder, sims=300):
    from scipy.optimize import nnls

    d = units()
    x = d["pace"] + 0.1 * p.sides(d)[0]  # the daily difference found there is taken out
    for u in np.unique(d["unit"]):
        x[d["unit"] == u] -= x[d["unit"] == u].mean()
    i, j = np.triu_indices(len(x), 1)
    same = d["unit"][i] == d["unit"][j]
    lag, both = np.abs(d["t"][i] - d["t"][j])[same], (x[i] * x[j])[same]
    edges = [0, 0.5, 1, 2, 4, 8, 16, 30, 72, 168, 400, 900]
    C = [(lag[k].mean(), both[k].mean(), k.sum()) for a, b in zip(edges[:-1], edges[1:]) for k in [(lag >= a) & (lag < b)]]
    memory = np.array([3.0, 12, 48, 200, 800])
    w = np.sqrt([n for *_, n in C])
    share, _ = nnls(np.exp(-np.array([l for l, *_ in C])[:, None] / memory) * w[:, None], np.array([c for _, c, _ in C]) * w)
    own = x.var() - share.sum()
    print(f"Spread at the Northeast Channel with one hydrophone {x.std():.3f}. Of its variance {own / x.var():.0%} is a recording's own, the rest fades with "
          + ", ".join(f"{m:.0f} h ({s / x.var():.0%})" for m, s in zip(memory, share) if s > 0))
    full = p.load(folder, False)
    full = p.part(full, full["calm"] & (full["minutes"] >= p.MINUTES))
    for lab, k in (("six stations", full["t"] > -1e9), ("without 14 and 16", ~np.isin(full["station"], ["stn14", "stn16"]))):
        s = p.part(full, k)
        L, N = [], []
        for u in np.unique(s["unit"]):
            q = np.flatnonzero(s["unit"] == u)
            gap = np.abs(s["t"][q][:, None] - s["t"][q])
            K = sum(a * np.exp(-gap / m) for a, m in zip(share, memory) if a > 0)
            K[np.diag_indices(len(q))] += own + 1e-9
            near = (gap < daylight.SEASON).astype(np.float32)
            L.append((q, np.linalg.cholesky(K).astype(np.float32)))
            N.append((q, near, near.sum(1)))
        weeks, g = np.unique(p.week(s), return_inverse=True)
        day, evening = p.sides(s)
        places = np.unique(s["station"], return_inverse=True)[1]
        print(f"\n{lab}: {day.sum()} recordings by day, {evening.sum()} in the evening, {len(weeks)} weeks of a recorder")
        for wide in (1.0, 1.5):
            for effect, uneven, loud in ((0, 0, 0), (-0.02, 0, 0), (-0.035, 0, 0), (-0.08, 0, 0), (0, 0, -0.01), (-0.035, 0, 0.01), (0, 0.03, 0), (-0.035, 0.03, 0)):
                rng = np.random.default_rng(int(1e4 * abs(effect) + 100 * uneven + 10 * wide))
                X = np.empty((len(g), sims), np.float32)
                for q, l in L:
                    X[q] = wide * (l @ rng.standard_normal((len(q), sims), np.float32))
                X[day] += np.log(1 + effect) + loud + (uneven * rng.standard_normal((places.max() + 1, sims)))[places[day]]
                Y = np.empty_like(X)
                for q, near, n in N:
                    Y[q] = np.where((n >= 5)[:, None], X[q] - near @ X[q] / n[:, None], np.nan)
                ok, r = np.isfinite(Y[:, 0]), rng.integers(len(weeks), size=(1000, len(weeks)))
                times = np.stack([np.bincount(b, minlength=len(weeks)) for b in r]).astype(float)
                mean, boot = [], []
                for m in (day & ok, evening & ok):
                    S = np.zeros((len(weeks), sims))
                    np.add.at(S, g[m], Y[m])
                    n = np.bincount(g[m], minlength=len(weeks))
                    mean.append(S.sum(0) / n.sum())
                    boot.append(times @ S / (times @ n)[:, None])
                v, (lo, hi) = mean[0] - mean[1], np.quantile(boot[0] - boot[1], [0.025, 0.975], axis=0)
                crowd = (0, (-0.02, 0.02), 0, 0, 99)  # company known to 2 points
                got = {m: [p.answer((v[i], (lo[i], hi[i]), 0, 0, 99), crowd, (v[i], (lo[i], hi[i]), 0, 0, 99), m) for i in range(sims)] for m in (p.MARGIN, (0, 0))}
                print(f"spread x{wide}, true {100 * effect:+.1f}%" + (f", stations differ by {100 * uneven:.0f}%" if uneven else "")
                      + ("" if not loud else ", a noisy day" if loud < 0 else ", a noisy evening") + f": error {100 * v.std():.2f}%. "
                      + " | ".join(lab + ", ".join(f"{a} {100 * got[m].count(a) / sims:.0f}%" for a in ("yes", "yes, but under 5%", "no", "not clear", "the opposite"))
                                   for lab, m in (("", p.MARGIN), ("without a margin ", (0, 0)))))


def same(folder):
    M = [m for r in minutes(f"{folder}/development/part-0.jsonl.gz")[:60] for m in r if m][:150]
    chain.whale(M[0][1], M[0][2], 1)
    a = time.time()
    new = [chain.whale(t, q, i) for i, (_, t, q) in enumerate(M)]
    b = time.time()
    old = [guns.whale(t, q, i) for i, (_, t, q) in enumerate(M)]
    equal = sum((x is None) == (y is None) and (x is None or (np.array_equal(x[0], y[0]) and np.allclose(x[1], y[1]))) for x, y in zip(new, old))
    print(f"{equal} of {len(M)} minutes the same, a whale in {sum(x is not None for x in old)}. {b - a:.1f} s against {time.time() - b:.0f} s")


if __name__ == "__main__":
    {"same": same, "control": control, "mixtures": mixtures, "noise": noise, "power": power}[sys.argv[1]](sys.argv[2])
