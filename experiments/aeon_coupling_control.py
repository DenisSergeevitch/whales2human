"""Usage: python3 -s -E experiments/aeon_coupling_control.py CLICKS_DIR FILES.csv --out ROWS.npz [--files-used N] [--procs N] | --report ROWS.npz

Does the detector make or lose a 2 ms push at AEON's recorder? This is adeon_coupling_control.py (#1545) with the pair rules
of aeon_coupling.py. Development files only; audio is streamed and only numbers stay.

added:   a file added to the one an hour later goes through the unchanged detector. Whales of the two halves never heard
         each other, so a beat between them is made by the method (the control of T-1171).
planted: the loud clicks of a file's whales are cut out and laid into the file an hour later, at times pushed by the
         clicks of the whales there. The detector must return the push. The same clicks give the error of a click's time.
"""

import argparse
import csv
import multiprocessing
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aeon_coupling as ac
import beat_pace as bp

LATER = 3  # files, one hour
EACH = (0.001, 4.0)  # s and degrees within which a click of a sum is a known one
MATCH, ALIEN = 0.7, 0.1  # least share of a track's clicks from one half, largest from the other (T-1171)
LOUD = 20.0  # dB over the noise, median level of a whale whose clicks are planted
CUT = (0.006, 0.020)  # s kept before and after a click, with 2 ms of fade
SIZES = (0.0, 2.2, 4.0)  # ms


def start(row, later=0):
    """Recorder and start of a file, to the nearest 20 minutes, because starts wander by a second or two."""
    name, at = Path(row["path"]).name.split(".")[:2]
    return name, round((datetime.strptime(at, "%Y%m%dT%H%M%SZ") - datetime(2022, 1, 1)).total_seconds() / 1200 + later / 1200)


def known(c, c0):
    """Which rows of c are also in c0, and by how much their times differ (s)."""
    out, off = np.zeros(len(c), bool), np.full(len(c), np.nan)
    for i, r in enumerate(c):
        lo, hi = np.searchsorted(c0[:, 0], [r[0] - 0.010, r[0] + 0.010])
        near = [j for j in range(lo, hi) if ac.angle(c0[j, 4:], r[4:]) < EACH[1]]
        if near:
            d = min((r[0] - c0[j, 0] for j in near), key=abs)
            off[i], out[i] = d, abs(d) <= EACH[0]
    return out, off


def rows(tag, x, mem, seconds, half=None):
    """Pairs at the same moment (turn 0) and turned, as (tag, turn, excess, information, spread)."""
    out = []
    bins, able = ac.moves(seconds)
    turns = [0, *np.random.default_rng(len(x)).permutation(able)[:8]]
    for by in turns:
        for A in x:
            T = ac.turned(A, int(by), bins) if by else A
            for B in x:
                if T is None or A is B or (half and not (half[A.name] and half[B.name] and half[A.name] != half[B.name])):
                    continue
                units = {w[0]: w[3] for w in B.windows}
                for r in bp.beat_terms(T, B, mem, 0):
                    if ac.usable(T, B, r[6]):
                        out.append((tag, by, r[0] - r[1], r[2], units[r[6]]))
    return out


def lay(x, y, t, new):
    """y with the clicks of x at times t laid at times new."""
    y, a, b, fade = y.copy(), int(CUT[0] * ac.FS), int(CUT[1] * ac.FS), int(0.002 * ac.FS)
    w = np.ones(a + b)
    w[:fade], w[-fade:] = np.linspace(0, 1, fade), np.linspace(1, 0, fade)
    for p, q in zip(np.rint(t * ac.FS).astype(int), np.rint(new * ac.FS).astype(int), strict=True):
        if a <= p < len(x) - b and a <= q < len(y) - b:
            y[q - a : q + b] += (x[p - a : p + b] * w[:, None]).astype("f4")
    return y


def one(job):
    folder, row, later, mem = job
    try:
        x, y = ac.audio(row), ac.audio(later)
    except Exception as e:
        return repr(e), [], []
    n = min(len(x), len(y))
    x, y = x[:n], y[:n]
    cx, cy = (np.load(folder / f"{Path(r['path']).stem}.npz")["c"] for r in (row, later))
    out, off = [], []
    # added
    c = ac.clicks(x + y)
    (one_, d1), (two, d2) = known(c, cx), known(c, cy)
    off += [("added", v, lev) for v, lev in zip(np.r_[d1, d2], np.r_[c[:, 1], c[:, 1]]) if v == v]
    half, got = {}, ac.tracks(c)
    for t in got:
        i = np.searchsorted(c[:, 0], t.t - 1e-9)
        a, b = (one_[i] & ~two[i]).mean(), (two[i] & ~one_[i]).mean()
        half[t.name] = 1 if a >= MATCH and b <= ALIEN else 2 if b >= MATCH and a <= ALIEN else 0
    out += rows("added", got, mem, n / ac.FS, half)
    # planted
    there = ac.tracks(cy)
    rng = np.random.default_rng(len(cx))
    for B in [t for t in ac.tracks(cx) if t.level >= LOUD][:3]:
        heard = [A for A in there if A.t[0] < B.t[-1] and A.t[-1] > B.t[0]]
        if not heard:
            continue
        for size in SIZES:
            C = bp.couple("beat", B, heard, 0, size, rng) if size else B
            c = ac.clicks(lay(x, y, B.t, C.t))
            want = np.median(np.array(list(B.way.values())), 0)
            i = np.searchsorted(c[:, 0], C.t)
            for t in C.t:
                lo, hi = np.searchsorted(c[:, 0], [t - 0.010, t + 0.010])
                near = [c[j, 0] - t for j in range(lo, hi) if ac.angle(c[j, 4:], want / np.linalg.norm(want)) < 12]
                off.append((f"planted {size}", min(near, key=abs) if near else np.nan, B.level))
            for D in ac.tracks(c):
                if (np.abs(C.t[np.clip(np.searchsorted(C.t, D.t), 1, len(C.t) - 1)] - D.t) < 0.002).mean() + (
                    np.abs(C.t[np.clip(np.searchsorted(C.t, D.t), 1, len(C.t) - 1) - 1] - D.t) < 0.002
                ).mean() < MATCH:
                    continue
                for label, who in ((f"ideal {size}", C), (f"planted {size}", D)):
                    units = {w[0]: w[3] for w in who.windows}
                    for A in heard:
                        if ac.gap(A, D, int(D.t[0] // bp.BIN), 54, 0) < bp.APART:
                            continue
                        for r in bp.beat_terms(A, who, mem, 0):
                            if ac.usable(A, who, r[6]):
                                out.append((label, 0, r[0] - r[1], r[2], units[r[6]]))
    return "", out, off


def amplitude(r, floor=8.0, cap=6.0):
    """The scorer's beat of rows (any, excess, information, spread)."""
    w = np.minimum(1, (r[:, 3] / floor) ** 4)
    return 2 * (w * np.minimum(r[:, 1], cap * np.sqrt(r[:, 2]))).sum() / (w * r[:, 2]).sum()


def report(path):
    z, rng = np.load(path), np.random.default_rng(0)
    tag, rows_, kind, off = z["tag"], z["rows"], z["otag"], z["off"]
    a = rows_[tag == "added"]
    real, by = a[a[:, 1] == 0], {}
    for f in np.unique(a[:, 0]):
        m = a[(a[:, 0] == f) & (a[:, 1] > 0)]
        if len(m):
            by[f] = [m[m[:, 1] == k] for k in np.unique(m[:, 1])]  # only turns that exist
    base = np.array([amplitude(np.concatenate([d[rng.integers(len(d))] for d in by.values()])[:, 1:]) for _ in range(999)])
    seen = amplitude(real[:, 1:])
    print(f"added files: {len(real)} pair-minutes of whales from two files in {len(np.unique(real[:, 0]))} sums; beat {seen:+.2f}, turned {base.mean():+.2f} ({base.std():.2f}) ms2, p {(1 + (base >= seen).sum()) / 1000:.3f}")
    for size in SIZES[1:]:
        for name in ("ideal", "planted"):
            x, y = rows_[tag == f"{name} {size}"], rows_[tag == f"{name} 0.0"]
            some, gain = np.unique(np.r_[x[:, 0], y[:, 0]]), []
            fx, fy = ({f: q[q[:, 0] == f] for f in some} for q in (x, y))
            for _ in range(400):
                g = rng.choice(some, len(some))
                gain.append(amplitude(np.concatenate([fx[f] for f in g])[:, 1:]) - amplitude(np.concatenate([fy[f] for f in g])[:, 1:]))
            print(f"push of {size} ms laid into the sound, {'exact click times' if name == 'ideal' else 'times from the detector'}: beat above the unpushed copy {amplitude(x[:, 1:]) - amplitude(y[:, 1:]):+.1f} ({np.std(gain):.1f}) ms2")
    d = 1000 * off[np.char.startswith(kind, "planted"), 0]
    g = np.abs(d[~np.isnan(d)])
    print(f"laid clicks: {len(d)}, found {len(g) / len(d):.3f}; within 0.3 ms {(g <= 0.3).mean():.3f}, off by more than 1 ms {(g > 1).mean():.3f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path, nargs="?")
    ap.add_argument("files", type=Path, nargs="?")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--report", type=Path, metavar="ROWS")
    ap.add_argument("--files-used", type=int, default=150)
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    if a.report:
        return report(a.report)
    with a.files.open(newline="") as f:
        table = [r for r in csv.DictReader(f) if r["split"] == "dev"]
    at = {start(r): r for r in table}
    pairs = [(r, at[k]) for r in table if (k := start(r, 3600)) in at]
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        count = pool.map(whales, [(a.folder, r) for r, _ in pairs], chunksize=4)
        many = dict(zip((r["path"] for r, _ in pairs), count, strict=True))
        good = [(r, s) for r, s in pairs if many[r["path"]] and many.get(s["path"], 1)]
        good = [good[i] for i in np.random.default_rng(bp.SEED).permutation(len(good))[: a.files_used]]
        days = sorted({ac.date(r) for r, _ in good})
        total = defaultdict(lambda: np.zeros((2, bp.LAGS + 1)))
        todo = [(a.folder / f"{Path(r['path']).stem}.npz", days.index(ac.date(r))) for r, _ in good]
        for d, x in pool.imap_unordered(ac.alone, todo):
            total[d] += x
        jobs = [(a.folder, r, s, total[d][0] / np.maximum(total[d][1], 1)) for (r, s), (_, d) in zip(good, todo, strict=True)]
        print(f"{len(good)} of {len(pairs)} pairs of files", flush=True)
        rows_, offs, failed = [], [], 0
        for n, (bad, o, f) in enumerate(pool.imap(one, jobs)):
            failed += bool(bad)
            rows_ += [(n, *r) for r in o]
            offs += f
    tag = np.array([r[1] for r in rows_])
    np.savez_compressed(a.out, tag=tag, rows=np.array([(r[0], *r[2:]) for r in rows_], float),
                        otag=np.array([o[0] for o in offs]), off=np.array([o[1:] for o in offs], float))
    print(f"failed {failed}; {len(rows_)} rows")


def whales(job):
    folder, r = job
    return len(ac.tracks(np.load(folder / f"{Path(r['path']).stem}.npz")["c"]))


if __name__ == "__main__":
    main()
