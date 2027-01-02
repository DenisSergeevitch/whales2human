"""Covariance check, smooth alternatives and influential record deletions."""
import itertools
import sys

import numpy as np

from schedules import A, B, Design, original, march, tagged
from scores import rotations, by_date, sign_test, tails, own
from simulate import a_cell, b_cell, N, PIVOT

SEED = 20031566


def dense(s, h, e, smooth):
    """Generate one Gaussian field on each calendar by taking a covariance square root."""
    u = np.empty_like(e)
    K = np.zeros((len(s.z), len(s.z)))
    for day in np.unique(s.group):
        j = np.flatnonzero(s.group == day)
        t = s.t[j]/3600
        gap = np.abs(t[:, None]-t[None, :])/h
        R = np.exp(-gap**(2 if smooth else 1))
        w, V = np.linalg.eigh(R)
        assert w.min() > -1e-9
        # Symmetric square root avoids dependence on eigenvector sign and order.
        root = np.einsum("ik,jk->ij", V*np.sqrt(w.clip(min=0)), V)
        np.testing.assert_allclose(np.einsum("ik,jk->ij", root, root), R, atol=1e-10)
        K[np.ix_(j, j)] = R
        u[:, j] = np.einsum("ik,jk->ij", e[:, j], root)
    return u, K


def schedule_cov(name, s, u, K, f):
    if name == 'A':
        x, y = s.xy.T
        base, lead, weights = [], [], []
        for a, b in s.xy:
            rows = []
            for i, j in [(a,b), (b,a)]:
                if s.ends[i] != -1:
                    rows.append((i-1, j))
                if s.ends[i] != 1:
                    rows.append((i+1, j))
            for i, j in rows:
                base.append(i)
                lead.append(j)
                weights.append(1/len(rows))
        sets = [(x,y,None), (base,lead,weights)]
    else:
        x, y, n, w = [], [], [], []
        for _, a, b, c in s.strata:
            x.extend(a)
            y.extend(b)
            n.extend(c)
            w.extend([(len(a)-1)/len(a)]*len(a))
        sets = [(x,y,w), (x,n,w)]
    for label, (x,y,w) in zip(['same', 'beside'], sets):
        raw = f*np.average(u[:, x]*u[:, y], axis=1, weights=w)
        print('raw common', label, 'theory %.5f measured %.5f MCSE %.5f' %
              (f*np.average(K[x,y], weights=w), raw.mean(), raw.std()/np.sqrt(N)))


def independent_depths(s, u, noise, f, ranked):
    x = np.sqrt(f)*u + np.sqrt(1-f)*noise
    for ix in s.indices.values():
        obs = s.z[ix]
        if ranked:
            order = np.argsort(x[:, ix], axis=1)
            x[np.arange(len(x))[:, None], ix[order]] = np.sort(obs)
        else:
            x[:, ix] = obs.mean() + np.sqrt(np.mean((obs-obs.mean())**2))*x[:, ix]
    return x


def sample_check(name, s, z, lib):
    if name == 'A':
        ref = original(A / 'after.py')
        stats = rotations(lib, s, z[:8], np.zeros((8, 1, len(s.tags)), int))[:, 0]
        for i, row in enumerate(z[:8]):
            v = {k: row[j] for k, j in s.indices.items()}
            np.testing.assert_allclose(stats[i], [ref.score(s.cases, v), ref.together(s.cases, v)], atol=1e-12)
    else:
        b = original(B / 'same_or_next.py')
        matrix = np.vstack((s.z, z[:8]))
        group, w = by_date(s, matrix)
        pairs, p = sign_test(group, w)
        for i, values in enumerate(matrix):
            accum = np.zeros((len(w), 2))
            for day, x, y, n in s.strata:
                for k, target in enumerate((y, n)):
                    accum[day, k] += (len(x)-1) * np.dot(b.c.unit(values[x]), b.c.unit(values[target]))
            np.testing.assert_allclose(group[i], accum, atol=1e-12)
            np.testing.assert_allclose(pairs[i], accum.sum(0)/sum(w), atol=1e-12)
            diff = accum[:, 0]-accum[:, 1]
            count = sum(abs(sum(sign*v for sign, v in zip(signs, diff))) >= abs(sum(diff))-1e-12
                        for signs in itertools.product([1,-1], repeat=len(w)))
            assert count/(2**len(w)) == p[i]


def omit_a(s, z, lib, shifts):
    missing = '4405843'
    s2 = Design({k: ("March", s.t[i], s.start[i], s.z[i]) for k, i in s.indices.items() if k != missing})
    s2.cases = [(x,i,y,j) for x,i,y,j in s.cases if missing not in (x,y)]
    s2.xy = np.array([(s2.indices[x][i],s2.indices[y][j]) for x,i,y,j in s2.cases])
    z2 = np.column_stack([z[:, s.indices[k]] for k in s2.tags])
    off = shifts[:, :, [s.tags.index(k) for k in s2.tags]]
    obs = rotations(lib, s2, s2.z[None], np.zeros((1,1,len(s2.tags)), int))[0,0]
    out = a_cell(s2, z2, np.r_[obs, own(s2, s2.z[None])], lib, off, False)
    print('omit', missing, 'cases', len(s2.xy), 'observed %.5f %.5f joint yes %.4f' % (*obs, out['yes']))


def omit_b(s, z):
    series, w = by_date(s, np.vstack((s.z, z)))
    out = []
    for day in s.days:
        ok = np.array(s.days) != day
        pair, p = sign_test(series[:, ok], w[ok])
        d = pair[:, 0]-pair[:, 1]
        out.append([*pair[0], d[0], p[0], ((d[1:]>0) & (p[1:]<=.05)).mean()])
    for key, v in zip(['same', 'adjacent', 'difference', 'p', 'yes'], np.array(out).T):
        print('omit', key, '%.5f' % v.min(), s.days[v.argmin()], 'to', '%.5f' % v.max(), s.days[v.argmax()])


def run(s, name, lib, selected):
    rng = np.random.default_rng([SEED, int(name=='B')])
    e, noise = rng.normal(size=(2, N, len(s.z)))
    if name == 'A':
        shifts = rng.integers(s.n, size=(N, 399, len(s.n)))
        pair = rotations(lib, s, s.z[None], np.zeros((1,1,len(s.tags)), int))[0,0]
    else:
        pair = sign_test(*by_date(s, s.z[None]))[0][0]
    real = np.r_[pair, own(s,s.z[None])]
    for h, f in [PIVOT, selected]:
        for mode in ['exponential', 'smooth'] + (['rank'] if (h,f)==selected else []):
            print(name, h, f, mode)
            u, K = dense(s, h, e, mode == 'smooth')
            if mode != 'rank':
                schedule_cov(name, s, u, K, f)
            z = independent_depths(s, u, noise, f, mode == 'rank')
            sample_check(name, s, z, lib)
            if name == 'A':
                out = a_cell(s, z, real, lib, shifts, False)
                keys = ['dist','cos','own','dist_yes','cos_yes','yes','both_as','tail2','tail3']
            else:
                out = b_cell(s, z, real)
                keys = ['same','near','diff','own','yes','diff_as','tail2','tail3']
            print(' '.join('%s %.5f'%(k, out[k]) for k in keys))
            if mode == 'exponential' and (h,f) == selected:
                if name == 'A':
                    omit_a(s, z, lib, shifts)
                else:
                    omit_b(s, z)
    print('Reference score checks passed for 8 simulations per setting.')


if __name__ == '__main__':
    folder, path, lib = sys.argv[1:]
    print('ideal simultaneous and 57 min, 1.5 h, 63%%: %.6f %.6f' % (.63, .63*np.exp(-.95/1.5)))
    run(march(folder), 'A', lib, (1.5,.75))
    run(tagged(path), 'B', lib, (4.,.9))
