"""Second implementation, written from plan.md: all even trains of a recorder from its click table. trains.py RECORDER..."""
import csv, gzip, os, pathlib, sys, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pyarrow.parquet as pq

S = os.environ["TICKS"].rstrip("/") + "/"
X = str(pathlib.Path(__file__).resolve().parents[2]) + "/"
EPS = 1e-6
circ = lambda a, b: (np.asarray(a) - b + 180.0) % 360.0 - 180.0


def find_directions(b):
    """Busiest 5-degree windows of one half minute, at least 10 clicks; returns list of (bearing, indices)"""
    idx = np.arange(len(b)); res = []
    while len(idx) >= 10:
        o = np.sort(b[idx]); two = np.concatenate([o, o + 360.0])
        count = np.array([np.searchsorted(two, v + 5.0 + EPS, side="right") - i for i, v in enumerate(o)])
        i = int(count.argmax())
        if count[i] < 10: break
        mid = float(np.median(two[i:i + count[i]]))
        d = circ(b[idx], mid); inside = np.abs(d) <= 2.5 + EPS
        if inside.sum() < 10: break
        way = mid + float(np.median(d[inside]))
        res.append((float(circ(way, 0.0)), idx[inside]))
        idx = idx[np.abs(circ(b[idx], way)) > 5.0 + EPS]
    return res


def tracker(t, b, bins):
    """Tracks as dicts: bins, ways, click indices"""
    alive, done = [], []
    edges = np.searchsorted(t, np.arange(bins + 1) * 30.0, side="left")
    for k in range(bins):
        lo, hi = edges[k], edges[k + 1]
        f = find_directions(b[lo:hi])
        done += [a for a in alive if k - a["bins"][-1] > 2]; alive = [a for a in alive if k - a["bins"][-1] <= 2]
        cand = sorted((round(float(abs(circ(w, a["ways"][-1]))), 6), a["born"], j) for a in alive for j, (w, _) in enumerate(f))
        who = {a["born"]: a for a in alive}; usedt, usedf = set(), set()
        for d, i, j in cand:
            a = who[i]
            if i in usedt or j in usedf or d > 4.0 * (k - a["bins"][-1]): continue
            usedt.add(i); usedf.add(j)
            a["bins"].append(k); a["ways"].append(f[j][0]); a["idx"].append(f[j][1] + lo)
        for j, (w, ix) in enumerate(f):
            if j not in usedf: alive.append(dict(born=(k, j), bins=[k], ways=[w], idx=[ix + lo]))
    return sorted(done + alive, key=lambda a: a["born"])


def thin(t, loud, gap=0.3):
    """Indices kept: from the loudest, equal ones the earlier first; one closer than gap to a kept one goes"""
    keep = np.zeros(len(t), bool); kept = []
    for i in np.lexsort((t, -loud)):
        if all(abs(t[i] - t[j]) >= gap for j in kept[-0:] if abs(t[i] - t[j]) < 1): kept.append(i); keep[i] = True
    return np.flatnonzero(keep)


def evenness(t, most=3.0):
    g = np.diff(t); near = g < most
    p = near[1:] & near[:-1]
    if near.sum() < 15 or p.sum() < 10: return None
    m = float(np.median(g[near])); r = np.abs(g[1:][p] / g[:-1][p] - 1)
    a, c = g[:-1][p], g[1:][p]; q = (np.abs(a / m - 1) < .3) & (np.abs(c / m - 1) < .3)
    return m, float((r < 0.2).mean()), float(np.median(np.abs(c[q] - a[q])) / m * 100) if q.sum() >= 10 else np.nan


def recorder(name):
    m = {r["recording"]: r for r in csv.DictReader(gzip.open(X + f"whale-minutes/recordings/{name}.csv.gz", "rt"))}
    ok = {k: float(r["seconds"]) for k, r in m.items() if r["fit"] and float(r["fit"]) >= 70}
    held = {r["path"].split(".")[-2] for r in csv.DictReader(open(X + "adeon-coupling-files.csv")) if r["split"] == "held" and r["site"] == name[:3] and f"AMAR{name[-3:]}." in r["path"]}
    shut = {r["day"] for r in csv.DictReader(open(X + "virginia-ticks/closed-days.csv"))} if name in ("2022", "2023", "2024") else set()
    d = pq.read_table(S + f"clicks/{name}.parquet", columns=["recording", "second", "bearing", "height", "loud", "khz", "low"])
    c = d["recording"].combine_chunks(); rec = c.indices.to_numpy(); names = c.dictionary.to_pylist()
    v = {k: d[k].to_numpy().astype(float) for k in ("second", "bearing", "height", "loud", "khz", "low")}
    good = np.isfinite(v["bearing"]) & (v["height"] <= 60); rec = rec[good]; v = {k: x[good] for k, x in v.items()}
    v["bearing"] = np.round(v["bearing"], 1); o = np.lexsort((v["second"], rec)); rec = rec[o]; v = {k: x[o] for k, x in v.items()}
    rows, clicks, seen = [], [], 0
    for i in np.unique(rec):
        n = names[i]
        if n not in ok or n in held or n[:8] in shut: continue
        seen += 1
        a, z = np.searchsorted(rec, i), np.searchsorted(rec, i, "right"); w = {k: x[a:z] for k, x in v.items()}
        for tr in tracker(w["second"], w["bearing"], int(ok[n] // 30)):
            if len(tr["bins"]) < 3: continue
            ix = np.sort(np.concatenate(tr["idx"])); raw = len(ix); ix = ix[thin(w["second"][ix], w["loud"][ix])]
            if len(ix) < 40: continue
            t = w["second"][ix]; e, e6 = evenness(t), evenness(t, 6.0)
            if (e is None or e[1] < 0.5) and (e6 is None or e6[1] < 0.5): continue
            by3 = e is not None and e[1] >= 0.5; by6 = e6 is not None and e6[1] >= 0.5; e = e or (np.nan,) * 3; e6 = e6 or (np.nan,) * 3
            hb = [float(np.median(np.diff(t[(t >= k * 30) & (t < k * 30 + 30)]))) if ((t >= k * 30) & (t < k * 30 + 30)).sum() >= 4 else None for k in tr["bins"]]
            med = {k: float(np.median(w[k][ix])) for k in ("loud", "khz", "height", "low")}
            rows.append(dict(recorder=name, recording=n, first=tr["bins"][0], last=tr["bins"][-1], halves=len(tr["bins"]), bearing=float(circ(np.median(np.degrees(np.unwrap(np.radians(tr["ways"])))), 0)),
                             interval=e[0], share=e[1], uneven=e[2], by3=by3, by6=by6, interval6=e6[0], share6=e6[1], uneven6=e6[2], clicks=len(ix), raw=raw, **med, paces=hb, ways=tr["ways"], bins=tr["bins"]))
            clicks.append(np.c_[t, w["loud"][ix]])
    # copies: half of the clicks repeat another train at one delay up to 6 s within 20 ms -> only the louder counts
    by = {}
    for j, r in enumerate(rows): by.setdefault(r["recording"], []).append(j)
    for js in by.values():
        for j in js:
            for l in js:
                if l == j or rows[l]["loud"] < rows[j]["loud"] or (rows[l]["loud"] == rows[j]["loud"] and l > j): continue
                a, b = clicks[j][:, 0], clicks[l][:, 0]; lag = (b[None] - a[:, None]).ravel(); who = np.repeat(np.arange(len(a)), len(b))
                k = np.abs(lag) <= 6; lag, who = lag[k], who[k]; q = np.argsort(lag); lag, who = lag[q], who[q]
                hi = np.searchsorted(lag, lag + 0.04, "right"); best = 0
                for s in np.argsort(-(hi - np.arange(len(lag))))[:50]: best = max(best, len(set(who[s:hi[s]])))
                narrow = np.searchsorted(lag, lag + 0.02, "right"); best20 = max([len(set(who[s:narrow[s]])) for s in np.argsort(-(narrow - np.arange(len(lag))))[:50]] + [0])
                if best >= 0.5 * len(a): rows[j]["copy"] = 1
                if best20 >= 0.5 * len(a): rows[j]["copy20"] = 1
    json.dump(rows, open(S + f"second/trains-{name}.json", "w"))
    np.savez(S + f"second/clicks-{name}.npz", **{str(j): c for j, c in enumerate(clicks)})
    return f"{name}: {seen} recordings, {len(rows)} even trains, copies {sum('copy' in r for r in rows)} ({sum('copy20' in r for r in rows)} at 20 ms total width)"


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as p:
        for x in p.map(recorder, sys.argv[1:]): print(x, flush=True)
