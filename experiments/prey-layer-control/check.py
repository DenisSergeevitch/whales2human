"""Sample proxy depths on one tag and score synthetic pairs only."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

PINS = {
    "data": ("whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    "dive": ("diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    "echo": ("echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf")
}
NTRAIN = 32768
NTEST = 16384
FINE = np.arange(162.5, 900, 25)
BAND = np.arange(187.5, 900, 75)


def load(root):
    tables = []
    for label, (key, pin) in PINS.items():
        path = root/f"sw17_196a_{label}.mat"
        assert sha256(path.read_bytes()).hexdigest() == pin
        x = loadmat(path, squeeze_me=False, struct_as_record=False)[key].ravel()
        assert x.size == 27
        tables.append(x)
    return tables


def finite(a):
    a = np.asarray(a, float).ravel()
    return a[np.isfinite(a)]


def profile(tables):
    starts = np.zeros((27, 30), int)
    distinct = np.zeros_like(starts)
    regular = np.zeros_like(starts)
    reasons = Counter()
    for i, (w, d, e) in enumerate(zip(*tables)):
        assert w.dive_no.item() == e.dive_no.item() == i+1 and d.depth_fs.item() == 25.
        clean, reg = finite(w.CLclean), finite(w.CLreg)
        assert np.array_equal(clean, finite(e.CLclean)) and (np.diff(clean) > 0).all()
        assert (np.diff(reg) > 0).all()
        y = d.depth_data.ravel()
        t = d.dive_start.item()+np.arange(len(y))/25
        g = np.isfinite(y)
        z = np.interp(reg, t[g], y[g], left=np.nan, right=np.nan)
        where = dict(zip(reg, z))
        keep = (150 <= z) & (z < 900)
        regular[i] = np.bincount(((z[keep]-150)//25).astype(int), minlength=30)
        seen = set()
        for cell in e.prey.flat:
            if np.ndim(cell) != 2 or cell.shape[1] != 3 or not len(cell):
                reasons["empty_or_shape"] += 1
                continue
            u, delay = cell[0, :2]
            if not (np.isfinite(u) and np.isfinite(delay) and delay > 0):
                reasons["time_or_delay"] += 1
                continue
            j, end = np.searchsorted(clean, u-.001), np.searchsorted(clean, u+.001, side="right")
            if end != j+1:
                reasons["match"] += 1
                continue
            if clean[j] not in where:
                reasons["nonregular"] += 1
                continue
            if j+1 == len(clean) or not clean[j]+.001 < u+delay < clean[j+1]-.001:
                reasons["arrival"] += 1
                continue
            depth = where[clean[j]]
            if not 150 <= depth < 900:
                reasons["depth"] += 1
                continue
            b = int((depth-150)//25)
            starts[i, b] += 1
            if j not in seen:
                distinct[i, b] += 1
                seen.add(j)
            reasons["accepted"] += 1
    return starts, distinct, regular, reasons


def weights(starts, regular):
    m, r = [x.sum(0).reshape(10, 3) for x in (starts, regular)]
    ok = (m.sum(1) >= 10) & ((m > 0).sum(1) >= 2)
    spaced = (np.abs(BAND[:, None]-BAND) >= 150)
    keep = ok & (spaced & ok).any(1)
    a = (m*keep[:, None]).ravel()
    b = np.divide(a, r.ravel(), out=np.zeros(30), where=r.ravel() > 0)
    if not keep.any():
        return keep, []
    assert np.all((a == 0) | (r.ravel() > 0))
    return keep, [a/a.sum(), b/b.sum()]


def draw(rng, p, n):
    fine = rng.choice(30, n, p=p)
    z = fine//3
    layer = fine % 3
    direction = rng.integers(0, 2, n)
    phase = rng.integers(0, 2, n)
    sign = 2*direction-1
    q = 45+15*phase
    # Conditional resampling given only the coarse band.
    near = np.empty(n, int)
    far = np.empty(n, int)
    for k in np.unique(z):
        ix = z == k
        for out, mask in ((near, np.arange(30)//3 == k), (far, abs(np.arange(30)//3-k) >= 2)):
            mass = p*mask
            out[ix] = rng.choice(30, ix.sum(), p=mass/mass.sum())
    assert (near//3 == z).all() and (abs(far//3-z) >= 2).all()
    noisy = np.where(rng.random(n) < .25, near % 3, layer)
    coin = rng.random(n)
    cue = [coin < (.45-.30*sign*(ix % 3-1)) for ix in (fine, far)]
    base = (z*2+direction)*2+phase
    cells = [base, base*3+layer, base*3+noisy]
    wait = (q+sign*(FINE[fine]-BAND[z]))/1.5+rng.uniform(-3, 3, n)
    depth = FINE[fine]+sign*rng.uniform(-4.5, 4.5, n)
    return cells, cue, np.stack([wait, depth]), sign


def outcomes(y, sign, x, reaction):
    return y-reaction*np.stack([4*x, 6*sign*x])


def forecasts(cells, x, y, ntrain):
    # Coarse fallback is kept separate from either fine stratification.
    train, test = slice(ntrain), slice(ntrain, None)
    coarse = None
    for group in cells:
        size = group.max()+1
        test_key = group[test]
        train_key = group[train]
        counts = np.bincount(train_key, minlength=size)
        split_key = 2*train_key+x[train]
        split_counts = np.bincount(split_key, minlength=size*2)
        use = (split_counts.reshape(-1, 2).min(1) >= 5)[test_key]
        plain, extra = [], []
        for j, values in enumerate(y[:, train]):
            sums = np.bincount(train_key, weights=values, minlength=size)
            fallback = values.mean() if coarse is None else coarse[j]
            naive = np.where(counts[test_key] == 0, fallback,
                             (sums/np.maximum(counts, 1))[test_key])
            split_sums = np.bincount(split_key, weights=values, minlength=size*2)
            estimate = (split_sums/np.maximum(split_counts, 1))[2*test_key+x[test]]
            plain.append(naive)
            extra.append(np.where(use, estimate, naive))
        if coarse is None:
            coarse = plain
        yield np.array(plain), np.array(extra), counts[test_key] == 0, ~use


def score(p, weighting, rep):
    rng = np.random.default_rng(np.random.SeedSequence([13500, weighting, rep]))
    cells, cues, y, sign = draw(rng, p, NTRAIN+NTEST)
    rows = []
    for x in cues:
        for reaction in (0, 1):
            truth = outcomes(y, sign, x, reaction)
            assert (truth[0] > 0).all()
            for plain, extra, miss, fallback in forecasts(cells, x, truth, NTRAIN):
                err = np.sqrt(np.mean((np.array([plain, extra])-truth[:, NTRAIN:])**2, axis=2))
                rows.append([*err.ravel(), *(err[0]-err[1]), miss.mean(), fallback.mean()])
    return rows


def report(s):
    print("scene response control | time,depth baseline added median gain p05 p95 | positive reps | mean empty,split-fallback")
    gates = []
    for ix, (a, y, c) in enumerate((a, y, c) for a in ("shared", "separate")
                                   for y in (0, 1) for c in ("coarse", "exact", "noisy")):
        t = s[:, ix]
        gains = t[:, 4:6]
        positive = (gains > 0).sum(0)
        median = np.median(t[:, :6], axis=0)
        percentiles = np.percentile(gains, [5, 95], axis=0)
        print(a, y, c, *(f"{v:.4f}" for v in [*median, *percentiles.ravel()]), *positive,
              *(f"{v:.6f}" for v in t[:, 6:].mean(0)))
        gates.append(bool(np.all(median[4:] >= [.25, .375]) and np.all(positive >= 90)))
    ok = gates[0] and not gates[6] and not gates[1] and not gates[7] and gates[4] and gates[10]
    print("signal in table order", *map(int, gates))
    print("demonstration passes", ok)


def main(root):
    starts, distinct, regular, reasons = profile(load(root))
    keep, masses = weights(starts, regular)
    print("cells", sum(reasons.values()), "stages", dict(sorted(reasons.items())))
    print("band start | trace starts by thirds | distinct starts | regular | dives | keep")
    for i in range(10):
        b = slice(3*i, 3*i+3)
        print(150+75*i, *starts[:, b].sum(0), *distinct[:, b].sum(0),
              *regular[:, b].sum(0), (starts[:, b].sum(1) > 0).sum(), int(keep[i]))
    used = starts[:, np.repeat(keep, 3)]
    print("distinct, regular in range", distinct.sum(), regular.sum())
    print("used starts, dives", used.sum(), (used.sum(1) > 0).sum())
    if not masses:
        print("stop, no eligible pair")
    for j, p in enumerate(masses):
        print("weighting", "trace starts" if not j else "starts per regular click")
        report(np.array([score(p, j, k) for k in range(100)]))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main(Path(sys.argv[1]))
