"""Usage: python3 -s -E experiments/aeon_coupling_control.py CLICKS_DIR FILES.csv --out ROWS.npz [--files-used N] [--part K/N] [--procs N]
       python3 -I experiments/aeon_coupling_control.py --report ROWS.npz ...

How much of a push does the sound keep at AEON's recorder, and does the detector make one? A whale of one development file is
cut out click by click and laid into another file of its encounter, an hour or more away, at times pushed by the whales there.
The unchanged detector and tracker run on the sum. The same whale, callers and push are also compared in click tables. Whales
of two files never heard each other. The design is that of #1545's overlay. Audio is streamed and only numbers stay.
"""

import argparse
import csv
import multiprocessing
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

SIZES = (0.0, 5.0)  # ms
CUT, FADE = (0.006, 0.020), 0.002  # s kept before and after a click, and faded at both ends
HIT = 32  # samples (2 ms) within which a found click is a laid one


def start(row):
    at = Path(row["path"]).name.split(".")[1]
    return round((datetime.strptime(at, "%Y%m%dT%H%M%SZ") - datetime(2022, 1, 1)).total_seconds() / 1200)


def floors(x):
    """The detector's own noise, one value a quarter of a second."""
    from scipy.signal import butter, sosfilt

    h = np.abs(sosfilt(butter(3, [1900, 7400], fs=16000, btype="bandpass", output="sos"), x[:, 0]))
    return np.median(h[: len(h) // 4000 * 4000 : 8].reshape(-1, 500), 1) / 0.67449 + 1e-10


def lay(x, y, t, new, every, gain):
    """y with the clicks of x at samples t laid at samples new. A piece ends 3 ms before the next click of any whale in x."""
    y, a, f = y.copy(), int(CUT[0] * 16000), int(FADE * 16000)
    after = every[np.minimum(np.searchsorted(every, t + 1), len(every) - 1)]
    for p, q, n in zip(t, new, np.where(after > t, after - t, 10**6), strict=True):
        b = int(min(CUT[1] * 16000, max(80, n - 48)))
        w = np.ones(a + b)
        w[:f], w[-f:] = np.linspace(0, 1, f), np.linspace(1, 0, f)
        if a <= p < len(x) - b and a <= q < len(y) - b:
            y[q - a : q + b] += (gain * x[p - a : p + b] * w[:, None]).astype("f4")
    return y


def hits(t, of):
    j = np.clip(np.searchsorted(of, t), 1, len(of) - 1)
    return np.minimum(abs(t - of[j - 1]), abs(of[j] - t)) <= HIT


def one(job):
    import aeon_coupling as ac
    import aeon_coupling_lag as lag

    n, folder, two, mem, day = job
    out, facts = [], []
    try:
        sound = [ac.audio(r) for r in two]
    except Exception as e:
        return repr(e), out, facts
    paths = [folder / f"{Path(r['path']).stem}.npz" for r in two]
    m = min(map(len, sound))
    for i in (0, 1):
        x, y = sound[i][:m], sound[1 - i][:m]
        X, Y = lag.whales(paths[i])[0], lag.whales(paths[1 - i])[0]
        every, fx, fy = np.rint(np.load(paths[i])["c"][:, 0] * ac.FS).astype(int), floors(x), floors(y)
        for B in X:
            heard = [A for A in Y if A.t[0] < B.t[-1] and A.t[-1] > B.t[0]]
            if not heard:
                continue
            k = slice(int(B.t[0] // 4000), int(B.t[-1] // 4000) + 1)
            gain = np.median(fy[k]) / np.median(fx[k])  # as far over the noise as at home
            for size in SIZES:
                C = lag.pushed(B, [lag.seconds(A) for A in heard], size, lambda A, b, t: np.zeros(len(t)))
                c = ac.clicks(lay(x, y, B.t, C.t, every, gain))
                T = lag.whales(c)[0]
                laid = {q.name: hits(q.t, C.t).mean() for q in T}
                found = hits(C.t, np.rint(c[:, 0] * ac.FS).astype(int)).sum() if len(c) > 1 else 0
                for tag, As, Bs in ((0, Y, [C]), (1, [q for q in T if laid[q.name] <= 0.5], [q for q in T if laid[q.name] > 0.5])):
                    s = np.zeros(6)
                    for A in As:
                        for D in Bs:
                            lag.pair(A.t, A.level, -1, A.way, 0, D.t, D.level, D.way, mem, lag.VAR, lag.POWERS, s)
                    out.append((n, day, i, B.name, size, tag, *s))
                facts.append((n, size, len(C.t), found))
    return "", out, facts


def report(paths):
    z = [np.load(p) for p in paths]
    r, f = (np.concatenate([q[k] for q in z]) for k in ("rows", "facts"))
    rng, days = np.random.default_rng(0), np.unique(r[:, 1])

    def beat(w, size, tag):
        q = r[(r[:, 4] == size) & (r[:, 5] == tag)]
        u = w[np.searchsorted(days, q[:, 1])]
        return (u * q[:, 7]).sum() / (u * q[:, 8]).sum()

    def line(w):
        a = [[beat(w, s, tag) for s in SIZES] for tag in (0, 1)]
        return a[0][0], a[1][0], a[0][1] - a[0][0], a[1][1] - a[1][0], (a[1][1] - a[1][0]) / (a[0][1] - a[0][0])

    seen = line(np.ones(len(days)))
    many = np.array([line(np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days))) for _ in range(2000)])
    print(f"{sum(int(q['used']) for q in z)} pairs of files, {len(days)} dates, {len(r) // (2 * len(SIZES))} whales laid at each size")
    for name, v, q in zip(("beat without a push, tables", "the same in sound", f"added by {SIZES[1]} ms, tables", "the same in sound", "sound over tables"), seen, many.T, strict=True):
        print(f"  {name}: {v:+.2f} (95% {np.quantile(q, 0.025):+.2f} to {np.quantile(q, 0.975):+.2f}, dates redrawn)")
    print(f"  sound less tables without a push: {seen[1] - seen[0]:+.2f} (SE {(many[:, 1] - many[:, 0]).std():.2f}) ms2; laid clicks found {f[:, 3].sum() / f[:, 2].sum():.3f} of {f[:, 2].sum():.0f}")
    for tag in (0, 1):
        q = r[(r[:, 5] == tag) & (r[:, 4] == 0)]
        print(f"  {'sound' if tag else 'tables'}: {q[:, 9].sum():.0f} pair-minutes, information {q[:, 8].sum():.1f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path, nargs="?")
    ap.add_argument("files", type=Path, nargs="?")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--report", type=Path, nargs="+", metavar="ROWS")
    ap.add_argument("--files-used", type=int, default=300, help="pairs of files")
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    if a.report:
        return report(a.report)
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import aeon_coupling as ac
    import aeon_coupling_lag as lag
    from aeon_coupling_score import encounters

    with a.files.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == "dev"]
    ac.scanned(a.folder, rows)
    names = sorted({ac.date(r) for r in rows})
    met = dict(zip(names, encounters(names), strict=True))
    total = defaultdict(lambda: np.zeros((2, 7)))
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        for r, (t, _) in zip(rows, pool.imap(lag.memory, [a.folder / f"{Path(r['path']).stem}.npz" for r in rows], 8), strict=True):
            total[ac.date(r)] += t
    rng = np.random.default_rng(20261226)
    good, pairs, used = [r for r in rows if int(r["ordered_pairs"]) >= 2], [], set()
    for i in rng.permutation(len(good)):
        r = good[i]
        near = [j for j, q in enumerate(good) if j not in used and j != i and met[ac.date(q)] == met[ac.date(r)] and abs(start(q) - start(r)) >= 3 and abs(int(q["size"]) / int(r["size"]) - 1) < 0.35]
        if i not in used and near:
            j = int(rng.choice(near))
            used |= {i, j}
            pairs.append((r, good[j]))
    k, m = map(int, a.part.split("/"))
    jobs = [(n, a.folder, p, total[ac.date(p[0])][0] / np.maximum(total[ac.date(p[0])][1], 1), names.index(ac.date(p[0]))) for n, p in enumerate(pairs[: a.files_used])][k::m]
    print(f"{len(jobs)} of {len(pairs)} pairs of files", flush=True)
    done, facts, bad = [], [], 0
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        for n, (e, o, f) in enumerate(pool.imap_unordered(one, jobs), 1):
            bad, done, facts = bad + bool(e), done + o, facts + f
            if n % 20 == 0 or n == len(jobs):  # what is there so far; only the last one counts
                np.savez_compressed(a.out, rows=np.array(done), facts=np.array(facts), used=n - bad)
                print(n, bad, flush=True)
    if bad:
        raise SystemExit(f"{bad} of {len(jobs)} pairs of files failed, so {a.out} is not the result; run again")


if __name__ == "__main__":
    main()
