"""Assemble ADEON pace windows without predicting until support is logged."""

import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path
from runpy import run_path

import numpy as np

read = run_path(str(Path(__file__).with_name("extract.py")))


def event_ids(folder):
    dates = defaultdict(set)
    for r in csv.DictReader((folder / "dates.csv").read_text().splitlines()):
        dates[r["site"]].add(date.fromisoformat(r["date"]))
    enc = {}
    for site, days in dates.items():
        last = None
        for d in sorted(days):
            if last is None or (d - last).days > 2:
                current = site + "-" + str(d)
            enc[site, d.strftime("%Y%m%d")] = current
            last = d
    return enc


def angle(a, b):
    return np.degrees(np.arccos(np.clip(a @ b, -1, 1)))


def window(x, start):
    times = x[:, 0]
    a, b = times.searchsorted([start, start + 20])
    if b - a < 11:
        return
    z = x[a:b]
    g = np.diff(z[:, 0])
    v = g[(g >= 0.3) & (g <= 2)]
    if len(v) < 10:
        return
    m = np.median(v)
    v = v[(v >= 0.75 * m) & (v <= 1.25 * m)]
    if len(v) < 10 or len(v) < 0.6 * len(g):
        return
    u = np.median(z[:, 4:], axis=0)
    u = u / np.linalg.norm(u)
    if not np.isfinite(u).all() or np.median(angle(z[:, 4:], u)) > 2:
        return
    y = np.log(v)
    return u, np.array(
        [
            np.log(np.median(v)),
            np.median(abs(y - np.median(y))),
            len(v) / len(g),
            len(z),
            np.median(z[:, 1]),
            np.median(z[:, 2]),
            np.degrees(np.arcsin(np.clip(u[2], -1, 1))),
        ]
    )


def same(x, y):
    if not len(x) or not len(y):
        return False
    lag = (x[:, None] - y).ravel()
    a = np.sort(lag[abs(lag) <= 3])
    return (np.searchsorted(a, a + 0.005, side="right") - np.arange(len(a))).max(
        initial=0
    ) >= 0.20 * min(len(x), len(y))


def pairings(w):
    def distance(i, j, h):
        return float(angle(w[i][h][0], w[j][h][0]))

    gaps = {(i, j): [distance(i, j, h) for h in [0, 1]] for i, j in combinations(w, 2)}
    for (i, j), v in list(gaps.items()):
        gaps[j, i] = v
    for b in sorted(w):
        near = [a for a in w if a != b and min(gaps[a, b]) >= 20]
        if not near:
            continue
        a = min(near, key=lambda j: (gaps[b, j][1], j))
        far = [
            c
            for c in near
            if c != a and min(gaps[a, c]) >= 20 and gaps[b, c][1] >= gaps[b, a][1] + 10
        ]
        c = min(far, key=lambda j: (-gaps[b, j][1], j)) if far else None
        yield b, a, c, gaps


def assemble(file, f, runs, folder, events, labels=False, histories=None):
    with np.load(folder / (file + ".npz")) as pack:
        x, y = pack["x"], pack["y"]
    secs = float(f["seconds"])
    day = file.split(".")[1][:8]
    event = events[f["recorder"][:3], day]
    data = {int(z["train"]): x[y == int(z["train"])] for z in runs if z["echo"] == "no"}
    if histories is not None:
        data = histories
    tgrid = range(60, int(secs - 22) + 1, 20)
    past = {(k, t): window(v, t) for k, v in data.items() for t in range(0, int(secs), 20)}
    future = {}
    for t in tgrid:
        w = {}
        for k in data:
            l, r = past[k, t - 40], past[k, t - 20]
            if not l or not r:
                continue
            if histories is not None:
                end = data[k][:, 0].searchsorted(t)
                if end < 18 or np.median(data[k][:end, 2]) < 6:
                    continue
            drift = angle(l[0], r[0])
            if drift <= 10:
                w[k] = l, r, drift
        if len(w) < 2:
            continue
        for b, a, c, gaps in pairings(w):
            # Freeze predictions before reading target bin.
            pair = [b, a] + ([] if c is None else [c])

            def p(i):
                return w[i][1][1]

            def dx(i):
                return p(i) - w[i][0][1]

            own = np.r_[p(b), dx(b), w[b][2], t / secs]
            scene = [
                len(w),
                np.mean([p(i)[0] for i in w if i != b]),
                np.mean([dx(i)[0] for i in w if i != b]),
            ]
            peers = []
            for j in pair[1:]:
                peers.extend([*p(j)[[0, 2, 4, 5]], gaps[b, j][1], w[j][2]])
            xx = np.r_[own, scene, peers, np.mean([dx(j)[0] for j in pair[1:]])]
            assert len(xx) == (32 if c is not None else 26)
            times = {}
            for j in pair:
                v = data[j][:, 0]
                times[j] = v[(v >= t - 40) & (v < t)]
            risky = any(same(times[i], times[j]) for i, j in combinations(pair, 2))
            old = past[a, t - 60]
            delay = w[a][0][1][0] - old[1][0] if old else np.nan
            z = dict(
                file=file,
                rec=f["recorder"],
                day=day,
                event=event,
                t=t,
                b=b,
                a=a,
                c=c,
                x=xx,
                xa=dx(a)[0],
                xc=dx(c)[0] if c is not None else np.nan,
                delayed=delay,
                strong=min(p(j)[4] for j in pair) >= 20,
                isolated=min(gaps[a, b]) >= 30,
                risky=risky,
            )
            future[t, b] = window(data[b], t + 2)
            tgt = future[t, b]
            z["ok"] = tgt is not None
            if labels:
                z["target"] = tgt[1][0] - p(b)[0] if tgt else np.nan
            yield z


def build(folder, labels=False, limit=0):
    events = event_ids(folder)
    jobs = list(read["roster"](folder))
    out = []
    for f, r, tracks in jobs[: limit or len(jobs)]:
        out.extend(assemble(f, r, tracks, folder, events, labels))
    return out


def support(rows):
    for kind in ["pair", "triple"]:
        s = [r for r in rows if (r["c"] is None) == (kind == "pair")]
        success = [r for r in s if r["ok"]]
        print(
            kind,
            len(s),
            len(success),
            "recordings",
            len({r["file"] for r in success}),
            "days",
            len({r["day"] for r in success}),
            "stations",
            Counter(r["rec"] for r in success),
        )
        if not success:
            continue
        e = Counter(r["event"] for r in success)
        disjoint = Counter()
        end = {}
        for r in sorted(success, key=lambda z: (z["file"], z["t"], z["b"])):
            k = r["file"]
            if r["t"] >= end.get(k, -100) + 62:
                disjoint[r["event"]] += 1
                end[k] = r["t"]
        print(
            "events",
            len(e),
            "ten",
            sum(n >= 10 for n in disjoint.values()),
            "largest",
            e.most_common(1),
            max(e.values()) / len(success),
            "disjoint",
            sum(disjoint.values()),
        )
        print(
            "strong isolated risk delayed",
            *(sum(r[k] for r in success) for k in ["strong", "isolated", "risky"]),
            sum(np.isfinite(r["delayed"]) for r in success),
        )
        if kind == "triple":
            delta = np.array([r["xa"] - r["xc"] for r in success])
            print(
                "contrast std",
                delta.std(),
                "quartiles",
                np.quantile(delta, [0.01, 0.25, 0.5, 0.75, 0.99]),
            )
            for k, v in sorted(Counter(r["event"] for r in s).items()):
                print(k, v, e[k], disjoint[k])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    out = build(folder, False, int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    support(out)
