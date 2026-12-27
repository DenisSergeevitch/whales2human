"""Predict a later 64-s epoch's total lag on a separate day."""
from datetime import datetime
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import soundfile as sf


RAW, F = 16000, 8000
BANDS = ((400, 3500), (400, 1500), (1500, 3500))
TIMES = 6*np.arange(8)[:, None] + np.array([0, 110/3600])


def inputs(folder):
    pairs = {}
    for line in Path(__file__).with_name("plan.md").read_text(encoding="utf8").splitlines():
        if not line.startswith("AMAR"):
            continue
        name, digest = line.split()
        path = folder / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("wrong version")
        when = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")
        key = 4*(when.day-11) + when.hour//6
        pairs.setdefault(key, {})[name[4:7]] = path, when
    assert set(pairs) == set(range(8))
    for i in range(8):
        a, ta = pairs[i]["384"]
        b, tb = pairs[i]["705"]
        offset = int((ta-tb).total_seconds())-51
        assert offset in (329, 331)
        yield a, b, offset


def buffer(name, start):
    with sf.SoundFile(name) as f:
        assert f.samplerate == RAW and f.channels == 4
        f.seek(start*RAW)
        x = f.read(84*RAW, dtype="float64")[:, 2].copy()
    if len(x) != 84*RAW or not np.isfinite(x).all():
        raise ValueError("bad buffer")
    return x


def whiten(x, band):
    z = np.fft.rfft(x)
    lo, hi = band[0]*84, band[1]*84
    out = np.zeros(84*F//2+1, complex)
    y = z[lo:hi].reshape(-1, 84)
    norm = np.sqrt(np.mean(abs(y)**2, axis=1))
    good = norm > 0
    out[lo:hi].reshape(-1, 84)[good] = y[good]/norm[good, None]
    x = np.fft.irfft(out, n=84*F)
    rms = np.sqrt(np.mean(x*x))
    if not rms > 0:
        raise ValueError("silent buffer")
    return np.clip(x/rms, -4, 4)


def peaks(a, b):
    # 20 s contains every 4-s comparison starting in the first 16 s.
    # Keep only the valid shifts of the FFT dot products.
    best, indices = [], []
    for i, x in enumerate(a.reshape(16, 4*F)):
        y = b[(2+4*i)*F:(22+4*i)*F]
        c = np.fft.rfft(x, n=len(y)).conj()*np.fft.rfft(y)
        dots = np.fft.irfft(c)[:16*F]
        p = np.r_[0., np.cumsum(y*y)]
        norms = np.sqrt((p[4*F:-1]-p[:-4*F-1])*np.sum(x*x))
        if not np.all(norms > 0):
            raise ValueError("silent block")
        score = (np.abs(dots)/norms).reshape(128, F//8)
        ind = np.argmax(score, axis=1)
        best.append(score[np.arange(128), ind])
        indices.append(ind + np.arange(128)*(F//8))
    return np.array(best), np.array(indices)


def winner(p, rows=slice(None)):
    score, index = (v[rows] for v in p)
    medians = np.median(np.maximum(score[:, :-1], score[:, 1:]), axis=0)
    if not np.isfinite(medians).all():
        raise ValueError("invalid score")
    k = np.argmax(medians)
    runner = medians[abs(np.arange(len(medians))-k) >= 2].max()
    picks = k + (score[:, k+1] > score[:, k]).astype(int)
    lag = np.median(index[np.arange(len(picks)), picks])/F - 8
    return lag, medians[k], runner


def inject(a, decoy, time, jump):
    d = -1.27 + 0.07*time + jump
    r = 0.07/3600
    u = (np.arange(len(decoy)) - (10+d)*F)/(1+r)
    y = decoy.copy()
    mask = (u >= 0) & (u < len(a))
    y[mask] += .12*np.interp(u[mask], np.arange(len(a)), a)
    return y, d + 32*r


def forecast(z, ok):
    train = np.flatnonzero(ok[:4])
    test = 4 + np.flatnonzero(ok[4:])
    if len(train) < 2:
        print("no fit")
        return {}
    y, t = z[train].mean(axis=1), TIMES[train].mean(axis=1)
    slope = np.median([(y[j]-y[i])/(t[j]-t[i]) for i, j in combinations(range(len(y)), 2)])
    intercept = np.median(z[train]-slope*TIMES[train])
    constant = np.median(z[train])
    print("constant %.6f slope_s_per_h %.6f intercept %.6f" % (constant, slope, intercept))
    if not len(test):
        print("no held-out files")
        return {}
    errors = {}
    for name, pred in (("zero", 0), ("constant", constant),
                       ("line", intercept+slope*TIMES[test, 1]), ("reset", z[test, 0])):
        err = abs(pred-z[test, 1])
        errors[name] = np.median(err), max(err)
        loo = [np.median(np.delete(err, i)) for i in range(len(err))] if len(err)>1 else []
        bounds = "%.5f %.5f" % (min(loo), max(loo)) if loo else "-"
        print(name, *(f"{e:.5f}" for e in err), "median max %.5f %.5f" % errors[name],
              "omit-one", bounds)
    return errors


def report(label, data):
    print("\n"+label)
    print("day hour part lag_s S R C decoy_R accepted decoy_accepted abs_injection_error")
    accepted, decoys, values, delta = [], [], [], []
    for j, (s, c, target) in enumerate(data):
        lag, score, runner = s
        _, control, other = c
        accepted.append(score >= 1.10*max(runner, control))
        decoys.append(control >= 1.10*max(other, score))
        values.append(lag)
        if target is not None:
            delta.append(abs(lag-target))
        print(11+j//8, 6*((j//2)%4), "EL"[j%2],
              *(f"{v:.6f}" for v in (lag, score, runner, control, other)),
              int(accepted[-1]), int(decoys[-1]), f"{delta[-1]:.6f}" if delta else "-")
    good = np.array(accepted).reshape(8, 2).all(axis=1)
    print("accepted train test", sum(accepted[:8]), sum(accepted[8:]),
          "decoys", sum(decoys[:8]), sum(decoys[8:]),
          "eligible file indices", *np.flatnonzero(good))
    e = forecast(np.array(values).reshape(8, 2), good)
    if delta:
        a, b = ("constant", "line") if label == "drift" else ("line", "reset")
        ok = all(accepted) and max(delta) <= .25 and e[a][0]-e[b][0] >= .125
        print("max injection error %.6f" % max(delta), "control passes", bool(ok))
    else:
        ok = (min(sum(good[:4]), sum(good[4:])) >= 3 and not any(decoys)
              and e["constant"][1] <= .25
              and all(e["constant"][0]-e[k][0] < .125 for k in ("line", "reset")))
        print("natural criteria", bool(ok))
    return bool(ok)


def main(folder):
    pairs = list(inputs(folder))
    names = ("primary", "lower", "upper", "steady", "variable", "drift", "jumps")
    results = {s: [] for s in names}
    for i, (a, b, d) in enumerate(pairs):
        _, decoy, d2 = pairs[i ^ 2]
        for j, start in enumerate((0, 110)):
            x, y, z = buffer(a, start), buffer(b, start+d), buffer(decoy, start+d2)
            rms = np.sqrt(np.mean(x[10*RAW:-10*RAW].reshape(16, 4, RAW)**2, axis=2))
            ratio = np.full(16, np.inf)
            np.divide(rms.max(axis=1), rms.min(axis=1), out=ratio, where=rms.min(axis=1)>0)
            groups = np.argsort(ratio, kind="stable")
            for name, band in zip(names, BANDS):
                aa, bb, cc = (whiten(v, band) for v in (x, y, z))
                core = aa[10*F:-10*F]
                p, q = peaks(core, bb), peaks(core, cc)
                c = winner(q)
                results[name].append((winner(p), c, None))
                if name != "primary":
                    continue
                for key, rows in zip(("steady", "variable"), np.split(groups, 2)):
                    results[key].append((winner(p, rows), winner(q, rows), None))
                for key, step in [("drift", 0.), ("jumps", .75*(-1)**i)]:
                    stim, target = inject(core, cc, TIMES[i, j], step)
                    results[key].append((winner(peaks(core, stim)), c, target))
    passed = {name: report(name, rows) for name, rows in results.items()}
    print("constant transfer supported", passed["primary"] and passed["drift"] and passed["jumps"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
