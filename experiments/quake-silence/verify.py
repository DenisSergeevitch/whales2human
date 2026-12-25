"""Second reader's check of T-2694, written from plan.md. The table part imports nothing of the author's programs.

    python3 -I verify.py tables            from times, peeks, low, before, after, pieces .csv beside it
    python3 -I verify.py list CAT WORK     the list of earthquakes again from the USGS tables (WORK holds files.json)
    python3 -I verify.py sound WORK OUT    clicks again from the sound with one fixed limit per time (only reader.stretch is borrowed, to fetch)
    python3 -I verify.py fixed OUT         the comparison from that table
    python3 -I verify.py overload WORK     does the recorder fail while the rumble is loudest? (reads the sound, about 50 MB)"""
import csv
import datetime as dt
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rd = lambda f: list(csv.DictReader(open(HERE / f)))
K = lambda r: (r["site"], r["id"])
P = dt.datetime.fromisoformat
isl = lambda s: "hawaii" if s == "hawaii" else "marianas"


def days(rows):
    d = defaultdict(list)
    for stratum, quake, day, x in rows:
        d[stratum, quake, day].append(x)
    return [(s, q, sum(v) / len(v)) for (s, q, _), v in d.items()]


def est(u):
    a = b = 0
    for s in {x[0] for x in u}:
        q, m = [x[2] for x in u if x[0] == s and x[1]], [x[2] for x in u if x[0] == s and not x[1]]
        if q and m:
            w = len(q) * len(m) / (len(q) + len(m))
            a, b = a + w * (np.mean(q) - np.mean(m)), b + w
    return a / b


def line(name, rows, n=3000, seed=77):
    """difference inside strata, percentile interval, p from dealing the kinds anew"""
    u = days(rows)
    used = {s for s in {x[0] for x in u} if len({x[1] for x in u if x[0] == s}) == 2}
    u = [x for x in u if x[0] in used]
    rng, e, cell = np.random.default_rng(seed), est(u), defaultdict(list)
    for x in u:
        cell[x[0], x[1]].append(x)
    boot = [est([c[i] for c in cell.values() for i in rng.integers(0, len(c), len(c))]) for _ in range(n)]
    hit = 0
    for _ in range(n):
        z = []
        for s in sorted(used):
            g = [x for x in u if x[0] == s]
            z += [(s, g[j][1], x[2]) for j, x in zip(rng.permutation(len(g)), g)]
        hit += abs(est(z)) >= abs(e) - 1e-12
    lo, hi = np.exp(np.percentile(boot, [2.5, 97.5]))
    print(f"{name:66s} {sum(x[1] for x in u):2d} against {sum(not x[1] for x in u):2d} days  x {math.exp(e):.2f} ({lo:.2f} to {hi:.2f})  p {(hit + 1) / (n + 1):.3f}")


def chosen():
    low = {K(r): r for r in rd("low.csv")}
    ok = [r for r in rd("before.csv") if r["seconds"].isdigit() and int(r["seconds"]) >= 100 and int(r["sounds"]) >= .3 * int(r["seconds"]) and int(r["rows"]) >= 3]
    return ok, low


def tables():
    T, pk, (use, low) = rd("times.csv"), rd("peeks.csv"), chosen()
    look = lambda r: any(r[f"row{s}"] == "1" or r[f"sounds{s}"].isdigit() and int(r[f"sounds{s}"]) >= 5 for s in (60, 150, 240, 330))
    jump = lambda r: r["onset"] != "-" and float(r["peak"]) - float(r["base"]) >= 20
    ok = [r for r in low.values() if r["state"] == "ok"]
    kinds = lambda v: dict(Counter(r["kind"] for r in v))
    print("list", kinds(T), "| first look", kinds([r for r in pk if look(r)]), "| enough sound", kinds(ok), "| jump of 20 dB", kinds([r for r in ok if jump(r)]))
    strong = lambda r: float(low[K(r)]["peak50"]) >= 36
    print("whales before", kinds(use), "strong", sum(r["kind"] == "quake" and strong(r) for r in use), "days", {k: len({(isl(r["site"]), r["utc"][:10]) for r in use if r["kind"] == k}) for k in ("quake", "made-up")})
    A = {K(r): r for r in rd("after.csv")}
    old = {K(r): r for r in rd("after-made-up.csv")}
    print("made-up rows after the score as before it:", all(A[k] == v for k, v in old.items()), len(old))

    def rows(stratum=lambda r: isl(r["site"]), keep=lambda r: True, first=False, use=use):
        o = []
        for r in use:
            a = A[K(r)]
            n, s = (int(a["sounds60"]), int(a["seconds60"])) if first else (int(a["sounds"]), int(a["seconds"]))
            if keep(r) and s >= (30 if first else 100):
                o.append((stratum(r), r["kind"] == "quake", r["utc"][:10], math.log((n / s + .05) / (int(r["sounds"]) / int(r["seconds"]) + .05))))
        return o
    q = lambda r: r["kind"] == "quake"
    line("main, all heard, 5 minutes", rows())
    line("strong, 5 minutes", rows(keep=lambda r: not q(r) or strong(r)))
    line("all heard, first minute", rows(first=True))
    print("\nHow like the earthquakes are the made-up times?")
    print("  made-up times belonging to one of the 18 earthquakes:", sum(any(not q(r) and r["site"] == e["site"] and re.fullmatch(re.escape(e["id"]) + r"[+-]\d+d", r["id"]) for e in use if q(e)) for r in use), "of", sum(not q(r) for r in use))
    dq, dm = Counter(r["deployment"] for r in use if q(r)), Counter(r["deployment"] for r in use if not q(r))
    print("  made-up times from recorders that gave no earthquake:", sum(v for k, v in dm.items() if k not in dq), dict((k, v) for k, v in dm.most_common() if k not in dq))
    line("  compared inside the same deployment only", rows(stratum=lambda r: r["deployment"]))
    line("  region, only deployments that gave an earthquake", rows(keep=lambda r: r["deployment"] in dq))

    print("\nNoise at 2 to 4.7 kHz (pieces.csv). The finder's limit moves with it.")
    d = defaultdict(list)
    for r in rd("pieces.csv"):
        d[K(r)].append((float(r["second"]), float(r["planned"]), float(r["noise"])))
    N = {}
    for k, v in d.items():
        v = np.array(v)
        b, a = v[v[:, 0] < 0], v[v[:, 0] >= 0]
        N[k] = a[:, 2].mean() - b[:, 2].mean()
    R = rows()
    use5 = [r for r in use if int(A[K(r)]["seconds"]) >= 100]
    x, dn = np.array([r[3] for r in R]), np.array([N[K(r)] for r in use5])
    iq = np.array([q(r) for r in use5])
    print(f"  change of clicks against change of noise, correlation: earthquakes {np.corrcoef(x[iq], dn[iq])[0, 1]:+.2f}, made-up {np.corrcoef(x[~iq], dn[~iq])[0, 1]:+.2f}")
    slope = np.polyfit(dn[~iq], x[~iq], 1)[0]
    line(f"  noise taken out, slope {slope:+.2f} a dB from made-up times", [(a, b, c, e - slope * n) for (a, b, c, e), n in zip(R, dn)])
    line("  only times whose noise moved by less than 1.5 dB", [r for r, n in zip(R, dn) if abs(n) < 1.5])

    print("\nShort sounds that are no whale: they stay when whales fall silent.")
    calm = [r for r in pk if all(r[f"row{s}"] in "0-" for s in (60, 150, 240, 330))]
    for s in ("hawaii", "saipan", "tinian"):
        v = [int(r[f"sounds{t}"]) / 10 for r in calm if r["site"] == s for t in (60, 150, 240, 330) if r[f"sounds{t}"].isdigit()]
        print(f"  {s}: pieces of times without any row {len(v)}, sounds a second: mean {np.mean(v):.2f}, quarter {np.percentile(v, 25):.2f}, middle {np.percentile(v, 50):.2f}, nine in ten below {np.percentile(v, 90):.2f}")
    made, eq = [r for r in use5 if not q(r)], [r for r in use5 if q(r)]
    for label, group in (("all 18", eq), ("strong 10", [r for r in eq if strong(r)])):
        want = Counter(isl(r["site"]) for r in group)
        for floor in (0, .1, .2):
            rng, fall, out, size = np.random.default_rng(5), 0, 0, []
            for t in range(300):
                rr = []
                for g in ("hawaii", "marianas"):
                    pool = [r for r in made if isl(r["site"]) == g]
                    pick = set(rng.choice(len(pool), want[g], replace=False))
                    for i, r in enumerate(pool):
                        a = int(A[K(r)]["sounds"]) / int(A[K(r)]["seconds"])
                        if i in pick:
                            a = min(a, floor) + .5 * max(a - floor, 0)
                        rr.append((g, i in pick, r["utc"][:10], math.log((a + .05) / (int(r["sounds"]) / int(r["seconds"]) + .05))))
                u = days(rr)
                cell = defaultdict(list)
                for z in u:
                    cell[z[0], z[1]].append(z)
                b = [est([c[i] for c in cell.values() for i in rng.integers(0, len(c), len(c))]) for _ in range(200)]
                lo, hi = np.percentile(b, [2.5, 97.5])
                size.append(est(u))
                fall += hi < 0
                out += lo > math.log(.5) and hi >= 0
            print(f"  {label}: whale clicks halved, {floor:.1f} other sounds a second stay: measured x {math.exp(np.mean(size)):.2f}, interval below 1 in {fall / 3:.0f}%, 'halving excluded' in {out / 3:.0f}%")


def listing(cat, work):
    T = rd("times.csv")
    km = lambda a, b, c, d: 2 * 6371 * math.asin(math.sqrt(math.sin(math.radians(c - a) / 2) ** 2 + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.sin(math.radians(d - b) / 2) ** 2))
    place = dict(hawaii=(19.58, -156.02), saipan=(15.32, 145.46), tinian=(15.04, 145.75))
    span = defaultdict(list)
    for i in json.load(open(work / "files.json")):
        m = re.search(r"_(\d{6})_(\d{6})", i["name"])
        span[i["name"].split("/")[4]].append(dt.datetime.strptime(m[1] + m[2], "%y%m%d%H%M%S"))
    have = {s: {r["id"] for r in T if r["site"] == s and r["kind"] == "quake"} for s in place}
    for s, (la, lo) in place.items():
        ev = {}
        for f in (("hawaii-a", "hawaii-b", "hawaii-collapse-alltypes") if s == "hawaii" else ("marianas",)):
            for r in csv.DictReader(open(cat / (f + ".csv"))):
                dist = math.hypot(km(la, lo, float(r["latitude"]), float(r["longitude"])), float(r["depth"] or 0))
                ev[r["id"]] = (P(r["time"].rstrip("Z")), 130.2 + 15.9 * float(r["mag"]) - 26 * math.log10(dist))
        big = sorted((t, i, L) for i, (t, L) in ev.items() if L >= 130)
        deps = sorted({r["deployment"] for r in T if r["site"] == s})
        mine = {i for n, (t, i, L) in enumerate(big) if L >= 135 and any(min(span[k]) < t < max(span[k]) for k in deps)
                and not any(0 < (t - u).total_seconds() < 7200 for u, _, _ in big[max(0, n - 300):n])}
        print(s, "mine", len(mine), "theirs", len(have[s]), "only mine", len(mine - have[s]), "only theirs", len(have[s] - mine))


def sound(work, out):
    """one limit for all ten minutes: 12 dB over the 95th percentile of the 2 s noise levels in them, at 2 to 4.7 kHz;
    a sound is a maximum over it, 0.12 s from a louder one, with at most 25 ms within 6 dB"""
    from concurrent.futures import ThreadPoolExecutor
    from scipy.signal import cheby2, sosfiltfilt, sosfilt, butter, find_peaks, peak_widths
    sys.path.insert(0, str(HERE))
    import reader
    rec, (use, low) = reader.recorders(work / "files.json"), chosen()
    km = {K(r): float(r["km"]) for r in rd("times.csv")}
    F = cheby2(6, 40, [1900, 4800], "bandpass", fs=10000, output="sos")
    LO = butter(2, [10, 100], "bandpass", fs=10000, output="sos")

    def one(r):
        t = P(r["utc"])
        sec = lambda s: dt.timedelta(seconds=s)
        z = float(low[K(r)]["onset"]) if r["kind"] == "quake" else km[K(r)] / 6
        mine = "-"
        if r["kind"] == "quake":                # moment 0 again from the sound
            far = min(km[K(r)] / 1.4, 300) + 60
            v = []
            for a, x in reader.stretch(rec[r["deployment"]], t - sec(120), t + sec(far)):
                y = sosfilt(LO, x - x.mean())
                v += [((a - t).total_seconds() + i, 10 * math.log10((y[i * 10000:(i + 1) * 10000] ** 2).mean() + 1e-9)) for i in range(1, len(y) // 10000)]
            v = np.array(v)
            b, c = v[v[:, 0] < 0], v[v[:, 0] >= 0]
            hot = c[c[:, 1] > max(np.median(b[:, 1]) + 10, b[:, 1].max() + 3)]
            mine = f"{hot[0, 0]:.1f}/{c[:, 1].max() - np.median(b[:, 1]):.0f}" if len(hot) else "none"
        S = []
        for a, x in reader.stretch(rec[r["deployment"]], t + sec(z - 300), t + sec(z + 300)):
            y = sosfiltfilt(F, x) ** 2
            S.append(((a - t).total_seconds() - z, np.convolve(y[:len(y) // 10 * 10].reshape(-1, 10).mean(1), np.ones(3) / 3, "same"), int((abs(x) > 32000).sum())))
        noise = [np.median(s[i:i + 2000]) for _, s, _ in S for i in range(0, len(s) - 1999, 2000)]
        lim, o = 10 ** 1.2 * np.percentile(noise, 95), dict(b=[0, 0], a=[0, 0], f=[0, 0])
        for a, s, _ in S:
            p, _ = find_peaks(s, height=lim, distance=120)
            w = peak_widths(s, p, rel_height=.75)[0] if len(p) else []
            u = a + p[np.asarray(w) <= 25] / 1000 if len(p) else np.array([])
            for k, lo_, hi_ in (("b", -300, 0), ("a", 0, 300), ("f", 0, 60)):
                o[k][0] += int(((u >= lo_) & (u < hi_)).sum())
                o[k][1] += max(0, min(hi_, a + len(s) / 1000) - max(lo_, a))
        return [r["kind"], r["site"], r["utc"], r["id"], *(f"{v:.0f}" for k in "baf" for v in o[k]), sum(c for _, _, c in S), mine, low[K(r)]["onset"]]
    with ThreadPoolExecutor(2) as ex, open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("kind site utc id n_before s_before n_after s_after n_first s_first clipped onset_mine onset_theirs".split())
        for v in ex.map(one, use):
            w.writerow(v)
            f.flush()
    print(round(reader.used[0] / 1e6), "MB read")


def fixed(out):
    low = {K(r): r for r in rd("low.csv")}
    R = list(csv.DictReader(open(out)))
    strong = lambda r: float(low[K(r)]["peak50"]) >= 36
    for need in (0, .1, .3):
        for name, a, least in (("5 minutes", "after", 100), ("first minute", "first", 30)):
            for who, keep in (("all", lambda r: True), ("strong", strong)):
                line(f"fixed limit, at least {need} a second before, {name}, {who}",
                     [(isl(r["site"]), r["kind"] == "quake", r["utc"][:10], math.log((int(r["n_" + a]) / int(r["s_" + a]) + .05) / (int(r["n_before"]) / int(r["s_before"]) + .05)))
                      for r in R if int(r["s_before"]) >= 100 and int(r["s_" + a]) >= least and int(r["n_before"]) >= need * int(r["s_before"]) and (r["kind"] != "quake" or keep(r))])
    print("moment 0, seconds after the earthquake, mine / jump, theirs; samples at the end of the scale")
    for r in R:
        if r["kind"] == "quake":
            print(f"  {r['site']} {r['utc'][:16]} {r['onset_mine']} {r['onset_theirs']} clipped {r['clipped']}  a second before {int(r['n_before']) / int(r['s_before']):.2f} after {int(r['n_after']) / int(r['s_after']):.2f} first minute {int(r['n_first']) / max(1, int(r['s_first'])):.2f}")


def overload(work):
    """does the recorder itself fail in the rumble? The sea's noise at 2 to 4.7 kHz, middle value of each second, may rise in a rumble but has no reason to fall"""
    from scipy.signal import butter, sosfilt
    sys.path.insert(0, str(HERE))
    import reader
    rec, (use, low) = reader.recorders(work / "files.json"), chosen()
    H = butter(4, [2000, 4700], "bandpass", fs=10000, output="sos")
    bad = []
    for r in sorted((r for r in use if r["kind"] == "quake"), key=lambda r: -float(low[K(r)]["peak50"])):
        t, b, a = P(r["utc"]) + dt.timedelta(seconds=float(low[K(r)]["onset"])), [], []
        for s, x in reader.stretch(rec[r["deployment"]], t - dt.timedelta(seconds=60), t + dt.timedelta(seconds=120)):
            y = sosfilt(H, x - x.mean())
            for i in range(1, len(x) // 10000):
                k, w = (s - t).total_seconds() + i, slice(i * 10000, (i + 1) * 10000)
                (b if k < -3 else a).append((10 * math.log10(np.median(y[w] ** 2) + 1e-9), abs(x[w]).max()))
        b, a = np.array(b), np.array(a)
        m = np.median(b[:, 0]) if len(b) else float("nan")
        n = int((a[:, 0] < m - 6).sum())
        if n >= 5:
            bad.append(r["utc"][:10])
        print(f"  {r['site']} {r['utc'][:16]} level50 {float(low[K(r)]['peak50']):.0f}: noise before {m:.1f} dB, lowest after {a[:, 0].min():.1f}, seconds more than 6 dB under it {n} of {len(a)}, largest sample {a[:, 1].max():.0f}")
    A, R = {K(r): r for r in rd("after.csv")}, {}
    for first in (False, True):
        for who in ("all", "strong"):
            o = []
            for r in use:
                a = A[K(r)]
                n, s = (int(a["sounds60"]), int(a["seconds60"])) if first else (int(a["sounds"]), int(a["seconds"]))
                q = r["kind"] == "quake"
                if s < (30 if first else 100) or q and (r["utc"][:10] in bad or who == "strong" and float(low[K(r)]["peak50"]) < 36):
                    continue
                o.append((isl(r["site"]), q, r["utc"][:10], math.log((n / s + .05) / (int(r["sounds"]) / int(r["seconds"]) + .05))))
            line(f"without {', '.join(bad)}: {who}, {'first minute' if first else '5 minutes'}", o)


if __name__ == "__main__":
    a = sys.argv[1:]
    dict(tables=tables, list=listing, sound=sound, fixed=fixed, overload=overload)[a[0]](*map(Path, a[1:]))
