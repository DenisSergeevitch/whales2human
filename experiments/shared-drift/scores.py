"""A compiled loop over permutations and a vectorised date sign test."""
import ctypes
from itertools import product

import numpy as np
from schedules import A, original


def rotations(lib, s, z, offsets):
    f = ctypes.CDLL(str(lib)).rotated
    i = np.ctypeslib.ndpointer(np.int32, flags='C_CONTIGUOUS')
    v = np.ctypeslib.ndpointer(np.float64, flags='C_CONTIGUOUS')
    f.argtypes = [ctypes.c_int]*5 + [i, i, v, i, v]
    f.restype = None
    runs, m, k = offsets.shape
    assert k == len(s.tags) and z.shape == (runs, sum(s.n))
    assert ((offsets >= 0) & (offsets < s.n)).all() and s.n.min() >= 3
    assert s.xy.shape == (len(s.cases), 2) and s.xy.min() >= 0 and s.xy.max() < z.shape[1]
    out = np.empty((runs, m, 2))
    f(runs, m, k, z.shape[1], len(s.xy), np.ascontiguousarray(s.n, np.int32),
      np.ascontiguousarray(s.xy, np.int32), np.ascontiguousarray(z, float),
      np.ascontiguousarray(offsets, np.int32), out)
    assert np.isfinite(out).all()
    return out


def tails(observed, perm):
    a = (1 + (perm[:, :, 0] <= observed[:, 0, None]+1e-12).sum(1))/(1+perm.shape[1])
    b = (1 + (perm[:, :, 1] >= observed[:, 1, None]).sum(1))/(1+perm.shape[1])
    return np.c_[a, b]


def corr(x, y):
    u, v = x-x.mean(1, keepdims=True), y-y.mean(1, keepdims=True)
    return (u*v).sum(1)/np.sqrt((u*u).sum(1)*(v*v).sum(1))


def own(s, z):
    got = [(len(i)-2, corr(z[:, i[1:]], z[:, i[:-1]])) for i in s.indices.values() if len(i) >= 4]
    w, r = map(np.array, zip(*got))
    return np.nansum(w[:, None]*r, axis=0)/(w[:, None]*np.isfinite(r)).sum(axis=0)


def by_date(s, z, reference=False):
    out = np.zeros((len(z), len(s.days), 2))
    weight = np.zeros(len(s.days))
    for pos, (day, x, y, n) in enumerate(s.strata):
        r = np.c_[corr(z[:, x], z[:, y]), corr(z[:, x], z[:, n])]
        if reference:
            row = s.reference[pos]
            assert s.days[day] == row[0] and row[2] == len(x)-1
            np.testing.assert_allclose(r[0], row[3:5], atol=1e-12)
        out[:, day] += (len(x)-1)*r
        weight[day] += len(x)-1
    return out, weight


def sign_test(data, w):
    d = data[:, :, 0]-data[:, :, 1]
    patterns = np.array(list(product([-1., 1.], repeat=len(w))))
    # Flipping all signs preserves the absolute value.
    null = np.einsum("ij,kj->ik", d, patterns[:len(patterns)//2])
    p = (np.abs(null) >= np.abs(d.sum(1)[:, None])-1e-12).mean(1)
    return data.sum(1)/w.sum(), p


def check_a(s, lib):
    a = original(A / 'after.py')
    raw = s.z[None]
    real = rotations(lib, s, raw, np.zeros((1, 1, len(s.tags)), int))[:, 0]
    print("A tags/dive counts", list(zip(s.tags, s.n.tolist())), "matches", len(s.cases),
          "both neighbours", sum((s.ends[s.xy] == 0).all(axis=1)))
    print("A score, cosine, own lag", *[f"{x:.8f}" for x in [*real[0], own(s, raw)[0]]])
    for col, seed, m, expected in [(0, 20261222, 9999, .0001), (1, 8, 4999, .0004)]:
        rng = np.random.default_rng(seed)
        off = np.array([[rng.integers(n) for n in s.n] for _ in range(m)])
        null = rotations(lib, s, raw, off[None])
        for i in [-1, *range(25)]:
            u = np.zeros_like(s.n) if i == -1 else off[i]
            z = {k: np.roll(s.z[idx], h) for (k, idx), h in zip(s.indices.items(), u)}
            np.testing.assert_allclose(real[0] if i == -1 else null[0, i],
                                       [a.score(s.cases, z), a.together(s.cases, z)], atol=1e-12)
        p = tails(real, null)[0, col]
        print("A column", col, "p", p, "null", np.quantile(null[0, :, col], [.025, .975]))
        assert p == expected
    assert [round(x, 3) for x in real[0]] == [-.048, .270]
    return np.r_[real[0], own(s, raw)]


def check_b(s):
    print("B dates", ' '.join(s.days))
    print("B tags, retained hunts, pairs, comparisons", len(s.tags), len(s.z), len(s.pairs), len(s.strata))
    by, w = by_date(s, s.z[None], True)
    for name, mask, target in [('first', ~s.new, (.50,.36,.14,.141)),
                               ('new', s.new, (.79,.32,.47,.125)),
                               ('all', w>0, (.63,.34,.28,.013))]:
        pair, p = sign_test(by[:, mask], w[mask])
        x, y = pair[0]
        print("B", name, "same adjacent difference p", *(f"{v:.8f}" for v in (x, y, x-y, p[0])))
        assert tuple(np.round([x, y, x-y], 2)) + (round(float(p[0]), 3),) == target
    print("B median minutes, own lag", np.median([row[-1] for row in s.reference]), own(s, s.z[None]))
    return np.r_[pair[0], own(s, s.z[None])]


if __name__ == "__main__":
    import sys
    from schedules import march, tagged
    check_a(march(sys.argv[1]), sys.argv[3])
    check_b(tagged(sys.argv[2]))
