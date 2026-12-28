"""Independent recount of caller-click-ascent (separately written: no import of common.py or score.py).
Reads clall.txt with the csv module, the S06 prh files through tools/s06.py and the pitch repair (the same inputs the
scorer reads), finds dives, builds the risk set, fits ridge logistic models by Newton steps and recomputes the cue
choice, the held-out gain, the per-date signs, the two-stage bootstrap and the verdict. The last lines, added after the
two reviews, recount the per-date gains, the split by climbing and the run with sw16_134a put back.

python3 -I experiments/caller-click-ascent/recount.py --data "$D" --out experiments/caller-click-ascent/recount.txt
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "experiments" / "nose-axis")]
import s06  # noqa: E402
from frame import put_right  # noqa: E402

DEV = {"sw14_106", "sw14_114", "sw14_119", "sw15_061", "sw15_078", "sw15_085", "sw15_090"}
HELD = {"sw15_091", "sw15_097", "sw15_100", "sw16_103", "sw16_133"}
SKIP = {"sw16_115b", "sw16_134a"}
LISTED = {"sw16_134a": "sw16_134ad"}  # name in clall.txt where it differs


def per_second(x, fs):
    n = int(len(x) // fs)
    out = np.empty(n)
    for i in range(n):
        a, b = int(i * fs), int(i * fs) + int(round(fs))
        v = x[a:min(b, len(x))]
        v = v[np.isfinite(v)]
        out[i] = v.mean() if len(v) else np.nan
    return out


def clicks(data, names):
    got = {n: [] for n in names}
    with open(Path(data) / "S429C" / "clall.txt") as f:
        r = csv.reader(f, delimiter=" ")
        next(r)
        for row in r:
            if row[2] in got:
                got[row[2]].append(float(row[1]))
    return {k: np.sort(np.array(v)) for k, v in got.items()}


def feats(z, th, cl, t, s):
    vz = (z[t] - z[t - 30]) / 30.0
    m = th[t - 29:t + 1].mean()
    hs = min(abs(vz) * abs(np.cos(m)) / max(abs(np.sin(m)), np.sin(np.pi / 9)), 4.0)
    mx = z[s:t + 1].max()
    k1 = np.searchsorted(cl, t + 1, side="left")
    k0 = np.searchsorted(cl, t + 1 - 30, side="right")
    last = cl[k1 - 1] if k1 > 0 else None
    sil = np.log1p(min(t + 1 - last, 600.0)) if last is not None else np.log1p(600.0)
    w = cl[k0:k1]
    d = np.diff(w)
    d = d[(d >= 0.2) & (d <= 2.5)]
    pc = np.log(np.median(d)) if d.size >= 3 else np.nan
    return [z[t], vz, m, hs, np.log1p(t - s), mx, z[t] / mx], [sil, pc, np.log1p(len(w))]


def build(data, only=None):
    tags = sorted(p.name[:9] for p in (Path(data) / "S06").glob("sw*prh*.mat"))
    tags = only or [t for t in tags if t[:8] in DEV | HELD and t not in SKIP]
    cls = clicks(data, {LISTED.get(t, t) for t in tags})
    R = []
    for tag in tags:
        f = sorted((Path(data) / "S06").glob(f"{tag}prh*.mat"))[0]
        m = s06.loadmat(str(f))
        fs = float(np.asarray(m["fs"]).item())
        m = put_right(m, tag)
        p = np.asarray(m["p"], float).ravel().copy()
        p[p > 2500] = np.nan
        z = per_second(p, fs)
        th = per_second(np.asarray(m["pitch"], float).ravel(), fs)
        if tag in s06.END:
            z[int(s06.END[tag]):] = np.nan
        cl = cls[LISTED.get(tag, tag)]
        below = np.where(np.isfinite(z), z > 10, False)
        i = 1
        while i < len(z):
            if below[i] and not below[i - 1] and np.isfinite(z[i - 1]):
                j = i
                while j < len(z) and below[j]:
                    j += 1
                if j < len(z) and np.isfinite(z[j]) and np.isfinite(z[i:j]).all() and z[i:j].max() >= 300:
                    s, e = i, j
                    seg = z[s:e]
                    A = s + np.flatnonzero(seg >= 0.8 * seg.max())[-1]
                    c = cl[(cl >= s) & (cl < e)]
                    if c.size:
                        for t in range(max(s + 30, int(np.ceil(c[0]))), A, 10):
                            if z[t] < 200 or not np.isfinite(th[t - 29:t + 1]).all():
                                continue
                            rv, cu = feats(z, th, c, t, s)
                            R.append((tag[:8], f"{tag}:{s}", int(A - t <= 60), rv, cu))
                i = j
            else:
                i += 1
    return R


def newton(X, y, w, lam=1.0):
    X1 = np.column_stack([np.ones(len(X)), X])
    b = np.zeros(X1.shape[1])
    P = np.eye(X1.shape[1]) * 2 * lam
    P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-(X1 @ b)))
        g = X1.T @ (w * (p - y)) + P @ b
        H = X1.T @ (X1 * (w * p * (1 - p))[:, None]) + P
        step = np.linalg.solve(H, g)
        b -= step
        if np.abs(step).max() < 1e-10:
            break
    return b


def loss_by_dive(b, X, y, ids):
    e = b[0] + X @ b[1:]
    ll = np.logaddexp(0, e) - y * e
    u, inv = np.unique(ids, return_inverse=True)
    return dict(zip(u, np.bincount(inv, ll) / np.bincount(inv)))


def gain(tr, te, cue_j, fill):
    def mats(rows, with_cue):
        X = np.array([r[3] + ([fill if np.isnan(r[4][cue_j]) else r[4][cue_j]] if with_cue else []) for r in rows])
        return X
    ytr = np.array([r[2] for r in tr], float)
    yte = np.array([r[2] for r in te], float)
    ids_tr = np.array([r[1] for r in tr])
    u, inv, cnt = np.unique(ids_tr, return_inverse=True, return_counts=True)
    w = 1.0 / cnt[inv]
    out = []
    for wc in (False, True):
        Xtr, Xte = mats(tr, wc), mats(te, wc)
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd[sd == 0] = 1
        b = newton((Xtr - mu) / sd, ytr, w)
        out.append(loss_by_dive(b, (Xte - mu) / sd, yte, np.array([r[1] for r in te])))
    return {d: out[0][d] - out[1][d] for d in out[0]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    R = build(Path(a.data).expanduser())
    dev = [r for r in R if r[0] in DEV]
    held = [r for r in R if r[0] in HELD]
    L = [f"recount: dev {len(dev)} grid times / {len({r[1] for r in dev})} dives; held {len(held)} / {len({r[1] for r in held})} dives; "
         f"events dev {sum(r[2] for r in dev)}, held {sum(r[2] for r in held)}"]
    names = ["C1_silence", "C2_pace", "C3_count"]
    fill = float(np.nanmedian([r[4][1] for r in dev]))
    lodo = []
    for j, n in enumerate(names):
        gs = []
        for d in sorted(DEV):
            g = gain([r for r in dev if r[0] != d], [r for r in dev if r[0] == d], j, fill)
            gs.append(np.mean(list(g.values())))
        lodo.append(np.mean(gs))
        L.append(f"{n}: dev LODO mean gain {lodo[-1]:+.5f}")
    j = int(np.argmax(lodo))
    L.append(f"chosen: {names[j]}")
    g = gain(dev, held, j, fill)
    dv = sorted(g)
    G = float(np.mean([g[d] for d in dv]))
    dates = sorted(HELD)
    pos = sum(np.mean([g[d] for d in dv if d[:8] == x]) > 0 for x in dates)
    rng = np.random.default_rng(12345)
    bs = []
    for _ in range(2000):
        pick = []
        for x in rng.choice(dates, len(dates)):
            ds = [d for d in dv if d[:8] == x]
            pick += [g[d] for d in rng.choice(ds, len(ds))]
        bs.append(np.mean(pick))
    lo = np.percentile(bs, 2.5)
    L.append(f"held-out gain {G:+.5f} over {len(dv)} dives; positive dates {pos}/5; two-stage bootstrap 2.5% {lo:+.5f} (seed 12345)")
    ok = lodo[j] > 0 and G > 0 and lo > 0 and pos >= 3
    L.append("recount verdict: " + ("HELD" if ok else ("FAILED" if G <= 0 else "NOT HELD")))
    # POST HOC after review: the per-date gains, dives helped and the single-tag-date subset, recomputed here too
    L.append("post hoc after review: " + "; ".join(f"{x} {np.mean([g[d] for d in dv if d[:8] == x]):+.5f}" for x in dates)
             + f"; dives helped {sum(g[d] > 0 for d in dv)} of {len(dv)}")
    single = [d for d in dv if d[:8] not in ("sw15_091", "sw15_100")]
    L.append(f"post hoc after review: single-tag dates gain {np.mean([g[d] for d in single]):+.5f} over {len(single)} dives")
    # POST HOC after the second review: rows already climbing (30 s vertical speed below -0.35 m/s) and sw16_134a put back
    climbing = lambda r: r[3][1] < -0.35  # noqa: E731
    for name, rs in (("development", dev), ("held out", held)):
        ev = [climbing(r) for r in rs if r[2]]
        L.append(f"post hoc after second review: {name} event rows already climbing {sum(ev)} of {len(ev)}")

    def summary(tr, te, seed=12345):
        h = gain(tr, te, 1, float(np.nanmedian([r[4][1] for r in tr])))
        days = sorted({d[:8] for d in h})
        group = {x: np.array([h[d] for d in sorted(h) if d[:8] == x]) for x in days}
        rr = np.random.default_rng(seed)
        b = []
        for _ in range(2000):
            b.append(np.concatenate([rr.choice(group[days[i]], len(group[days[i]])) for i in rr.integers(0, len(days), len(days))]).mean())
        lo_, hi_ = np.percentile(b, [2.5, 97.5])
        return f"{np.mean(list(h.values())):+.5f} ({lo_:+.5f} to {hi_:+.5f}, seed {seed}) over {len(h)} dives", lo_
    L.append("post hoc after second review: refitted on rows not yet climbing, gain "
             + summary([r for r in dev if not climbing(r)], [r for r in held if not climbing(r)])[0])
    L.append("post hoc after second review: refitted on rows already climbing, gain "
             + summary([r for r in dev if climbing(r)], [r for r in held if climbing(r)])[0])
    extra = build(Path(a.data).expanduser(), only=["sw16_134a"])
    text, lo6 = summary(dev, held + extra)
    L.append(f"post hoc after second review: sw16_134a put back, gain {text}; bootstrap criterion met: {bool(lo6 > 0)}")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
