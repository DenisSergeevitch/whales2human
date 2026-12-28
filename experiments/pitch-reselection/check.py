"""Independent calculation from audit.load's calibrated traces and covered anchors."""
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import lstsq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import load


def basis(ticks, hz):
    t = ticks * .1
    wave = np.exp(2j*np.pi*hz*t)
    return np.stack([np.ones(len(t)), t, wave.real, wave.imag], axis=1)


def reconstruct(x, meta):
    """Residualize the waves against the line, then maximize explained energy."""
    _, date, k, _, lag = meta[:, :5].astype(int).T
    t = np.arange(-160, 0)
    y = x[k + t[:, None]]
    line = basis(t, 0)[:, :2]
    resid = y - line @ lstsq(line, y)[0]
    total = np.sum(resid**2, axis=0)
    energies = []
    for j in range(12, 36):
        wave = basis(t, j/100)[:, 2:]
        q, _ = np.linalg.qr(wave - line @ lstsq(line, wave)[0])
        energies.append(np.sum((q.T @ resid)**2, axis=0))
    hz = (np.argmax(energies, axis=0)+12)/100
    before, after = np.empty((2, 4, len(k)))
    later = np.arange(10, 70)
    for f in np.unique(hz):
        mask = hz == f
        before[:, mask] = lstsq(basis(t, f), y[:, mask])[0]
        after[:, mask] = lstsq(basis(later, f), x[k[mask] + later[:, None]])[0]
    _, slope, cos, sin = before
    z = cos - 1j*sin
    w = after[2] - 1j*after[3]
    saved = np.max(energies, axis=0)
    use = (abs(z) >= 1) & (total > 0) & (saved >= .2*total)
    for d in set(date):
        if min(np.sum(use & (date == d) & (lag == l)) for l in [0, 30]) < 5:
            use[date == d] = False
    actual = np.flatnonzero(use & (lag == 0))
    keep = []
    for d in sorted(set(date)):
        remaining = actual[date[actual] == d]
        while remaining.size:
            i = remaining[k[remaining].argmin()]
            keep.append(i)
            remaining = remaining[k[remaining] >= k[i]+230]
    ix = np.array(keep)
    scale = abs(z) + 1
    h = np.column_stack((abs(z)/scale, hz, cos/scale, -sin/scale, hz*cos/scale,
                         -hz*sin/scale, y.mean(0), slope/scale,
                         np.sqrt(np.maximum(0, total-saved)/160)/scale, meta[:, 5:]))
    return ix, actual, hz, h[ix], z[ix], w[ix]


def losses(meta, h, z, targets):
    """Simultaneous right-hand sides, explicit unpenalized intercept."""
    groups, days = meta[:, :2].T
    extra = abs(z)*np.exp(2j*np.angle(z))/(1+abs(z))
    out = []
    for design in (h, np.column_stack((h, extra))):
        errors = np.empty_like(targets, float)
        for group in np.unique(groups):
            test = groups == group
            train = np.flatnonzero(~test)
            w = np.zeros(len(groups))
            others = set(groups[train])
            for other in others:
                dates = set(days[groups == other])
                for day in dates:
                    ix = days == day
                    w[ix] = 1/(len(others)*len(dates)*sum(ix))
            centered = design - np.average(design, weights=w, axis=0)
            std = np.sqrt(np.average(abs(centered)**2, weights=w, axis=0))
            X = np.column_stack((np.ones(len(groups)), centered/np.where(std < 1e-10, 1, std)))
            penalties = np.diag([0.] + [np.sqrt(.05)]*design.shape[1])
            a = np.vstack((X[train]*np.sqrt(w[train, None]), penalties))
            b = np.vstack((targets[train]*np.sqrt(w[train, None]),
                           np.zeros((X.shape[1], targets.shape[1]))))
            errors[test] = abs(X[test] @ lstsq(a, b, lapack_driver="gelsy")[0] - targets[test])**2
        means = [np.mean([errors[days == d].mean(0) for d in set(days[groups == group])],
                         axis=0) for group in set(groups)]
        out.append(np.mean(means, axis=0))
    return np.array(out)


def main(root):
    x, meta = load(root)
    ix, all_rows, freq, h, z, w = reconstruct(x, meta)
    print("actual, disjoint", len(all_rows), len(ix))
    targets = [(w-z)/(1+abs(z))]
    for d in (.5, .8):
        for phi in np.arange(4)*np.pi/2:
            sine = d*np.sin(phi-np.angle(z))
            u = z*(np.sqrt(1-sine**2) + 1j*sine)/(1+d)
            targets.append(u/(1+abs(z)))
            changed = x.copy()
            for i, delta in zip(ix, u-z):
                k = int(meta[i, 2])
                changed[k+10:k+70] += basis(np.arange(10, 70), freq[i])[:, 2:] @ [delta.real, -delta.imag]
            new, rows, f, features, prior, future = reconstruct(changed, meta)
            np.testing.assert_array_equal(new, ix)
            for a, b in [(h, features), (z, prior), (w+u-z, future)]:
                np.testing.assert_allclose(a, b, atol=1e-8, rtol=0)
            common = np.intersect1d(rows, all_rows)
            print("n in out freq", len(rows), len(rows)-len(common), len(all_rows)-len(common),
                  sum(f[common] != freq[common]))
    b, *ideal = targets
    matrix = np.column_stack(targets + [a+b for a in ideal])
    group = meta[ix, 0]
    for omit in [-1, *range(6)]:
        use = group != omit
        H, M = losses(meta[ix[use]], h[use], z[use], matrix[use])
        c = M - .98*H
        adv = -c[1:9]
        print("omit", omit, "n", sum(use), "margin, extra, min/max advantage",
              np.round([.02*H[0], M[0]-H[0], min(adv), max(adv)], 7),
              "margin alone / combined above advantage", sum(.02*H[0] > adv), sum(c[0] > adv))
        if omit == -1:
            print("fixed gains %", np.round(100*(1-M[9:]/H[9:]), 5))
            print("ideal contrasts", np.round(c[1:9], 7))
            print("cross", np.round(c[9:]-c[1:9]-c[0], 7))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
