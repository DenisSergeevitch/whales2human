"""Angular selection on S08K. Default prints support only."""

import hashlib
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np

here = Path(__file__).resolve().parent
same = run_path(str(here.parent / "ade/windows.py"))["same"]


def window(track, start):
    t = track[:, 0]
    a, b = t.searchsorted([start, start + 20])
    if b - a < 11:
        return
    z = track[a:b]
    g = np.diff(z[:, 0])
    v = g[(g >= 0.30) & (g <= 2.0)]
    if len(v) < 10:
        return
    m = np.median(v)
    v = v[(v >= 0.75 * m) & (v <= 1.25 * m)]
    if len(v) < 10 or len(v) < 0.6 * len(g):
        return
    u = np.median(z[:, 1])
    if np.median(abs(z[:, 1] - u)) > 0.10:
        return
    y = np.log(v)
    return u, np.array(
        [np.log(np.median(v)), np.median(abs(y - np.median(y))), len(v) / len(g), len(z)]
    )


def pairs(w):
    def dist(i, j, h):
        return abs(w[i][h][0] - w[j][h][0])

    def apart(i, j):
        return i != j and min(dist(i, j, h) for h in (0, 1)) >= 0.5

    for b in sorted(w):
        choices = [a for a in w if apart(b, a)]
        if len(choices) < 2:
            continue
        a = min(choices, key=lambda i: (dist(b, i, 1), i))
        far = [c for c in choices if apart(a, c) and dist(b, c, 1) >= dist(b, a, 1) + 0.25]
        if far:
            yield b, a, min(far, key=lambda i: (-dist(b, i, 1), i))


def rows(args):
    repo, folder, name, score = args
    sys.path.insert(0, str(repo / "experiments"))
    import beat_pace as bp
    import beat_pace_posthoc as post

    day = Path(name).stem[:10]
    mixed = name.startswith("mix/")

    def get(n):
        p = (
            repo
            / "experiments"
            / ("beat-pace-mix.sha256" if n.startswith("mix/") else "beat-pace.sha256")
        )
        h = dict(s.split()[::-1] for s in p.read_text().splitlines() if s)[n]
        assert hashlib.sha256((folder / n).read_bytes()).hexdigest() == h
        return (np.load(folder / n, allow_pickle=False) / (1e5, 1e4)).T

    t, d = get(name)
    assert np.all(np.diff(t) >= 0)
    if mixed:
        t0, d0 = get(day + ".npy")
        later = int(Path(name).stem[-2:])
        a = post.known(t, d, t0, d0)
        b = post.known(t, d, t0 - 60 * later, d0)
        x = np.column_stack([t, d, a & ~b, b & ~a])
    else:
        x = np.column_stack([t, d])
    grid = defaultdict(dict)
    tracks = {}
    for ix in bp.follow(t, d):
        k = int(ix[0])
        z = x[ix[np.r_[True, np.diff(t[ix]) > 0.03]]]
        if len(z) < 22:
            continue
        tracks[k] = z
        l = None
        for start in range(int(z[0, 0] // 20) * 20, int(z[-1, 0]) + 1, 20):
            r = window(z, start)
            if l and r and abs(l[0] - r[0]) <= 0.5 and 60 <= start + 20 <= t[-1] - 22:
                grid[start + 20][k] = (l, r)
            l = r
    cases = []
    for now, w in sorted(grid.items()):

        def clip(j, lo=-40, hi=0):
            z = tracks[j]
            i, k = z[:, 0].searchsorted([now + lo, now + hi])
            return z[i:k]

        def p(j):
            return w[j][1][1]

        def change(j):
            return p(j) - w[j][0][1]

        for b, a, c in pairs(w):
            js = [b, a, c]
            past = [clip(j) for j in js]
            risky = any(same(i[:, 0], j[:, 0]) for i, j in combinations(past, 2))
            if risky:
                cases.append(dict(t=now, b=b, risk=True))
                continue
            runs = [SimpleNamespace(x=np.diff(s[:, 0])) for s in past]
            echo = any(bp.copy(i, j) for i, j in combinations(runs, 2))
            u, v = change(a)[0], change(c)[0]
            X = np.r_[p(b), change(b), p(a)[[0, 2]], p(c)[[0, 2]], (u + v) / 2]
            row = dict(
                event=day,
                file=name,
                t=now,
                b=b,
                a=a,
                c=c,
                risk=False,
                echo=echo,
                x=X,
                xa=u,
                xc=v,
            )
            if mixed:
                for alien, key in [(0.1, "strict"), (0.3, "loose")]:
                    i, j, k = [post.side(np.mean(s[:, 2:], axis=0), alien) for s in past]
                    row[key] = i if i and j == k and i + j == 3 else 0
            future = window(tracks[b], now + 2)
            row["ok"] = bool(future)
            if future and mixed:
                f = clip(b, 2, 22)
                for alien, key in [(0.1, "strict"), (0.3, "loose")]:
                    row[key + "ok"] = (
                        row[key] != 0 and post.side(f[:, 2:].mean(0), alien) == row[key]
                    )
            if future and score:
                row["target"] = future[1][0] - p(b)[0]
                if not mixed:
                    row["first"] = [t[j] for j in js]
                    row["delay"] = []
                    for j in js:
                        for lo in (-40, -20):
                            d = clip(j, lo, lo + 20)[:, 1]
                            med = np.median(d)
                            row["delay"].extend([med, np.median(abs(d - med))])
            cases.append(row)
    return name, len(t), cases


def disjoint(s):
    end = {}
    for r in sorted(s, key=lambda z: (z["file"], z["t"], z["b"])):
        if r["t"] >= end.get(r["file"], -100):
            end[r["file"]] = r["t"] + 62
            yield r


def gather(repo, folder, score=False):
    files = sorted(str(p.relative_to(folder)) for p in folder.glob("**/*.npy"))
    assert len(files) == 16
    out = []
    print(
        "name clicks triples passed_past_echo usable disjoint #1171_copy strict_opportunity usable_with_origin loose_opportunity usable_with_origin"
    )
    with ProcessPoolExecutor(3) as pool:
        for name, n, cases in pool.map(rows, [(repo, folder, f, score) for f in files]):
            v = [r for r in cases if not r["risk"]]
            ok = [r for r in v if r["ok"]]
            print(
                name,
                n,
                len(cases),
                len(v),
                len(ok),
                len(list(disjoint(ok))),
                sum(r["echo"] for r in ok),
                *[
                    i
                    for k in ("strict", "loose")
                    for i in (
                        sum(bool(r.get(k)) for r in v),
                        sum(r.get(k + "ok", False) for r in ok),
                    )
                ],
                flush=True,
            )
            out.extend(ok)
    return out


if __name__ == "__main__":
    gather(*map(Path, sys.argv[1:3]))
