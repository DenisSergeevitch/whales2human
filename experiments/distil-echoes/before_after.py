#!/usr/bin/env python3
"""Takes the echoes out of the sound itself (clean.py) and runs the call finder of ../gulf-fast-start on the sound before and after. On calls that we knew, so no test.

    python3 before_after.py gulf_pairs.csv ../gulf-fast-start/calls.csv before_after.csv PIECES     needs the public recordings, two minutes; PIECES: folder for the sound levels of the picture
    python3 before_after.py draw before_after.csv PIECES OUT.png [example.csv "dep02_s9_2  20190214_035612  44 s"]     every echo that was taken out; the levels of one call as a table
    python3 before_after.py count before_after.csv

Every stretch of sound with a pair of calls less than half a second apart: from 2 s before the first of them to 7 s after the last, stretches closer than 8 s to each other read as one.
One line for each call: kind call or echo (by who.py), listed: 1 if the finder finds it before and after. A call is found if all of its clicks but one stand within 1 ms in a call of the finder. Kind new: calls that the finder gives only after the cleaning.
"""
import collections, csv, pathlib, sys
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "gulf-fast-start")]
SPAN = (-.12, 1.2)                                                # s around the first click, for the picture


def level(x, fs):
    """dB over the noise from 3 to 40 kHz, a step every .5 ms."""
    from scipy.signal import butter, sosfilt
    y = sosfilt(butter(4, [3000, 40000], btype="band", fs=fs, output="sos"), x) ** 2; n = int(fs * .0005); y = y[:len(y) // n * n].reshape(-1, n).max(1); return 10 * np.log10(np.maximum(y / np.median(y), .1)).astype("f4")


def one(job):
    import clean, whale as w
    (dep, stamp, a, b), C = job; name, size, _ = next(q for q in w.recordings(dep) if w.stamp(q[0]) == stamp); x, t0 = w.sound(name, size, max(0, a - 2), b + 7); C = sorted((c for c in C if a - 1 < c["t"][0] < b + 3), key=lambda c: c["t"][0]); echo, J = clean.jobs(C); true = np.concatenate([c["t"] for i, c in enumerate(C) if i not in echo]); y = x.astype("f8")
    for clicks, lag in J: y = clean.take_out(y, w.FS, clicks - t0, lag, [t - t0 for t in true if np.abs(clicks - t).min() > .002])
    calls = lambda v: [r["T"] + t0 for r in w.groups(w.clicks(v)) if w.kind(r)]; A, B = calls(x), calls(y.astype("f4")); same = lambda c, L: any(np.sum(np.abs(c[:, None] - v[None]).min(1) < .001) >= len(c) - 1 for v in L); text = lambda t: " ".join(f"{g:.1f}" for g in 1e3 * np.diff(t))
    R = [dict(deployment=dep, file=stamp, start=f"{c['t'][0]:.4f}", gaps=text(c["t"]), kind="echo" if i in echo else "call", before=int(same(c["t"], A)), after=int(same(c["t"], B))) for i, c in enumerate(C)] + [dict(deployment=dep, file=stamp, start=f"{v[0]:.4f}", gaps=text(v), kind="new", before=0, after=1) for v in B if not same(v, A) and not any(same(c["t"], [v]) for c in C)]
    L = []
    for clicks, lag in J: i, k = (int((clicks[0] - t0 + s) * w.FS) for s in SPAN); L.append(dict(name=f"{dep}  {stamp}  {clicks[0]:.0f} s", lag=lag, clicks=clicks - clicks[0], before=level(x[max(0, i):k], w.FS), after=level(y[max(0, i):k], w.FS)))
    return R, L


def read(pairs, calls, out, folder):
    S, C = collections.defaultdict(list), collections.defaultdict(list); jobs = []
    for r in csv.DictReader(open(pairs)): S[r["deployment"], r["file"]].append(float(r["start"]))
    for r in csv.DictReader(open(calls)): C[r["deployment"], r["file"]].append(dict(t=float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3))
    for k, v in S.items():
        v.sort(); g = [[v[0]]]
        for t in v[1:]: g[-1].append(t) if t - g[-1][-1] < 8 else g.append([t])
        jobs += [((*k, q[0], q[-1]), C[k]) for q in g]
    with get_context("fork").Pool(2) as pool: X = pool.map(one, jobs, 1)
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, "deployment file start gaps kind before after".split(), lineterminator="\n"); W.writeheader(); W.writerows(r for R, _ in X for r in R)
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); L = [l for _, Q in X for l in Q]; np.savez(folder / "levels.npz", n=len(L), **{f"{k}{i}": v for i, l in enumerate(L) for k, v in l.items()}); count(out)


def count(table):
    R = list(csv.DictReader(open(table))); n = lambda kind, when: sum(r["kind"] == kind and r[when] == "1" for r in R)
    print(f"echoes that the finder listed as calls: {n('echo', 'before')} before, {n('echo', 'after')} after\ncalls: {n('call', 'before')} before, {n('call', 'after')} after\nnew ones: {n('new', 'after')}")
    at = lambda r: float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3
    for r in R:
        if r["kind"] == "call" and r["after"] == "0": print("   lost:", *r.values())
        if r["after"] == "0" or r["kind"] == "call": continue
        best = (0, 0., "")                                         # the call behind whose clicks most of its clicks stand at one lag
        for q in R:
            if q["kind"] != "call" or (q["deployment"], q["file"]) != (r["deployment"], r["file"]) or abs(float(q["start"]) - float(r["start"])) > 2: continue
            d = 1e3 * (at(r)[:, None] - at(q)[None]).ravel(); d = d[(d > 1) & (d < 1000)]; k = [int((np.abs(d - v) < .75).sum()) for v in d]
            if k and max(k) > best[0]: best = max(k), d[int(np.argmax(k))], q["start"]
        print(f"   {r['kind']}: {r['deployment']} {r['file']} {r['start']} s, {best[0]} of its {len(at(r))} clicks stand {best[1]:.1f} ms behind the call at {best[2]} s")


def draw(table, folder, out, example=None, name=None):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    z = np.load(pathlib.Path(folder) / "levels.npz"); n = int(z["n"]); o = sorted(range(n), key=lambda i: float(z[f"lag{i}"])); fig, ax = plt.subplots(figsize=(13, .3 * n + 1.7), dpi=100); h = .3 * n + 1.7
    for row, i in enumerate(o):
        a, b = z[f"before{i}"], z[f"after{i}"]; m = min(len(a), len(b)) // 3; t = 1e3 * (SPAN[0] + .0015 * np.arange(m)); y = -row; f = lambda v: y + np.clip(v[:3 * m].reshape(m, 3).max(1) - 8, 0, 40) / 46
        ax.fill_between(t, y, f(a), color="#eb6834", lw=0, step="mid"); ax.fill_between(t, y, f(b), color="#2a78d6", lw=0, step="mid"); ax.plot(t[[0, -1]], [y, y], color="#d9d8d3", lw=.6); ax.text(t[0] - 12, y + .3, str(z[f"name{i}"]), fontsize=8, color="#6b6a63", ha="right", va="center"); ax.text(t[-1] + 12, y + .3, f"{1e3 * float(z[f'lag{i}']):.1f} ms", fontsize=8.5, color="#0b0b0b", va="center")
    ax.set_xlim(1e3 * SPAN[0], 1e3 * SPAN[1]); ax.set_ylim(-n + .85, 1.05); ax.set_yticks([]); ax.tick_params(colors="#6b6a63", labelsize=9); ax.set_xlabel("ms after the first click", color="#6b6a63", fontsize=9.5); [s.set_visible(False) for s in ax.spines.values()]; fig.subplots_adjust(left=.225, right=.93, top=1 - 1.1 / h, bottom=.5 / h)
    fig.text(.012, 1 - .3 / h, f"The echoes taken out of the sound: all {n} in the Gulf calls that we knew", fontsize=14, fontweight="bold", color="#0b0b0b", va="center"); fig.text(.012, 1 - .66 / h, "How loud it is, moment by moment.", fontsize=10.5, color="#0b0b0b", va="center"); fig.text(.225, 1 - .66 / h, "▌", fontsize=10.5, color="#2a78d6", va="center"); fig.text(.237, 1 - .66 / h, "what is left", fontsize=10.5, color="#0b0b0b", va="center"); fig.text(.325, 1 - .66 / h, "▌", fontsize=10.5, color="#eb6834", va="center"); fig.text(.337, 1 - .66 / h, "what was taken out: the echo of each click, at the lag on the right", fontsize=10.5, color="#0b0b0b", va="center")
    fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(64).save(out)
    if example:
        i = next(i for i in range(n) if str(z[f"name{i}"]) == name); a, b = z[f"before{i}"], z[f"after{i}"]
        with open(example, "w") as f: f.write(f"# {name}, dB over the noise, the echo {1e3 * float(z[f'lag{i}']):.1f} ms after each click; clicks at " + " ".join(f"{1e3 * v:.1f}" for v in z[f"clicks{i}"]) + " ms\nms,before,after\n" + "".join(f"{1e3 * SPAN[0] + .5 * k:.1f},{a[k]:.1f},{b[k]:.1f}\n" for k in range(min(len(a), len(b)))))


if __name__ == "__main__": {"draw": lambda: draw(*sys.argv[2:]), "count": lambda: count(*sys.argv[2:])}.get(sys.argv[1], lambda: read(*sys.argv[1:]))()
