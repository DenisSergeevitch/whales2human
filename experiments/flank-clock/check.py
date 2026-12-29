"""T-429 on one spent tag. Run from the repository root with the #2946 data layout."""
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat, wavfile
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import heard_call as h
import stillness as s

GRID = np.arange(-3, 4)
FS = 120000
BAD = {52, 129}


def inputs(d):
    lines = (HERE / 'stereo-caller-label.sha256').read_text().splitlines()
    lines += [line for line in (HERE / 'heard-call.sha256').read_text().splitlines()
              if 'sw15_061bprh10.mat' in line]
    if len(lines) != 221:
        raise ValueError('manifest')
    for line in lines:
        digest, name = line.split()
        if hashlib.sha256((d / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    with (d / lines[0].split()[1]).open(newline='') as f:
        rows = {i: r for i, r in enumerate(csv.DictReader(f), 2) if r['Tag'] == 'sw061b'}
    m = loadmat(d / lines[-1].split()[1], squeeze_me=True)
    if m['fs'] != 10:
        raise ValueError('motion rate')
    return rows, m


def flanks(d, rows):
    recs = list(dict.fromkeys(rows[i]['REC'] for i in range(2, 220)))
    order = sorted(range(2, 220), key=lambda i: (recs.index(rows[i]['REC']), int(rows[i]['Whale']), i))
    start = np.array([float(r['TsTo']) for r in rows.values()])
    pad = np.array([.6 if i in BAD else .1 for i in rows])
    stop = start + np.array([float(r['Duration']) for r in rows.values()]) + pad
    start -= pad
    hits, counts = [], Counter()
    clips = [n for n in range(1204, 1423) if n != 1390]
    for i, n in zip(order, clips, strict=True):
        r = rows[i]
        t0 = float(r['TsTo']) - .5
        rate, pcm = wavfile.read(d / f'S07/{n}.wav')
        if (rate != FS or pcm.dtype != np.int16 or pcm.shape[1] != 2 or
                abs(len(pcm) - FS * (1 + float(r['Duration']))) > 2.5):
            raise ValueError(n)
        if i in BAD or t0 < 60 or t0 + len(pcm)/FS > 26678:
            counts['clips omitted'] += 1
            continue
        counts['clips used'] += 1
        for a in (0, len(pcm) - FS//2):
            x = pcm[a:a+FS//2].reshape(50, 1200, 2) / 32768.
            y = (x - x.mean(axis=1, keepdims=True)) * np.hanning(1200)[None, :, None]
            power = abs(np.fft.rfft(y, axis=1))**2
            lo, hi = power[:, 1:10].sum(axis=1), power[:, 20:201].sum(axis=1)
            for b in range(10, 40):
                t = t0 + a/FS + (b+.5)/100
                nb = np.r_[b-10:b, b+1:b+11]
                if ((start <= t+.105) & (stop >= t-.105)).any():
                    counts['veto'] += 1
                elif np.max(abs(x[b-10:b+11])) >= .999:
                    counts['clip'] += 1
                elif not (lo[b] > lo[nb].max(axis=0)).all():
                    counts['peak'] += 1
                else:
                    med = np.median(lo[nb], axis=0)
                    if not ((med > 0) & (lo[b] >= 10*med)).all():
                        counts['ratio'] += 1
                    elif not (lo[b] > hi[b]).all():
                        counts['band'] += 1
                    else:
                        hits.append((-min(lo[b]/med), t, n, r['REC']))
    kept = []
    for _, t, n, rec in sorted(hits):
        if all(abs(t-u) > 1 for u, _, _ in kept):
            kept.append((t, rec, n))
    print('Flanks', dict(counts), 'hits', len(hits), 'spaced', len(kept))
    return sorted(kept)


def clock(events, acc):
    curves, blocks = [], []
    for t, rec, n in events:
        k = np.floor(10*(t + np.array([0, -17, 17])) + .5).astype(int)
        idx = k[:, None] + np.arange(-10, 11)
        mag = np.linalg.norm(acc[idx-1] - 2*acc[idx] + acc[idx+1], axis=2)
        med = np.median(mag, axis=1)
        if np.isfinite(mag).all() and (med > 0).all():
            curves.append(mag[:, GRID+10] / med[:, None])
            blocks.append(rec)
            print('candidate clip', n, rec)
    b, c = np.array(blocks), np.array(curves)
    print('usable', len(c), 'by REC', dict(Counter(blocks)))
    if not len(c):
        print('No alignment')
        return

    def mean(mask):
        return np.mean([c[mask & (b == r)].mean(axis=0) for r in sorted(set(b[mask]))], axis=0)

    scores = mean(np.ones(len(b), dtype=bool))
    print('real, -17, +17', scores.round(4), sep='\n')
    best = scores[0].argmax()
    stable = (len(c) >= 10 and len(set(b)) >= 4 and 0 < best < len(GRID)-1
              and (scores[0] == scores[0, best]).sum() == 1
              and scores[0, best] > scores[1:].max())
    if len(c) >= 2 and len(set(b)) >= 2:
        halves = np.arange(len(c)) < len(c)//2
        checks = [('early', halves), ('late', ~halves)]
        checks.extend(('omit ' + r, b != r) for r in sorted(set(b)))
        for label, mask in checks:
            curve = mean(mask)[0]
            stable &= curve.argmax() == best and (curve == curve[best]).sum() == 1
            print(label, curve.round(4))
    print(f'Candidate lag {GRID[best]} ticks' if stable else 'No alignment')


def select(rows, x, j):
    roles = {'1.0': 'wearer', '0.0': 'other'}
    calls = []
    for i, r in rows.items():
        t, n = float(r['TsTo']), int(r['nClicks'])
        end = t + sum(float(r[f'ICI{k}']) for k in range(1, min(n, 41)))
        calls.append((t, end, roles.get(r['Focal'], 'uncredited'), n, i, r['REC']))
    # Shift the sensor arrays, never the history of call times.
    y = np.roll(x, -j, axis=0)[:266780-j]
    y[:600-j] = np.nan
    args = ('15_061', sorted(calls), y)
    old, tally = h.select({'061b': args})
    tag = s.Tag(*args, {})
    # The parent tests only selected endpoints. Also enforce the stated 6 s left margin.
    base = tag.covered
    tag.covered = lambda t: int(10*t)+j >= 660 and base(t)
    sets, audit = s.select({'061b': tag}, {'061b': [z['s'] for z in old]}, 'fresh')
    print('selection', j, dict(tally), dict(audit))
    return {z['row']: z['at'] for z in sets}


def frame(a, m):
    def unit(v):
        return v / np.linalg.norm(v, axis=-1, keepdims=True)
    u, v = unit(a), unit(np.cross(a, m))
    return np.stack((u, v, np.cross(u, v)), axis=-1)


def scores(at, x, m):
    # All calls and controls in a set, seven offsets, then eight distinct endpoints.
    i = at[:, None, None] + GRID[:, None] + np.array([-50,-40,-30,-20,-10,0,20,40])
    if i.min() < 600 or i.max() >= 266780:
        return
    z = x[i]
    axes = frame(m['A'][i], m['M'][i])
    if not np.isfinite(z).all() or not np.isfinite(axes).all():
        return
    left, right = [0,1,2,3,4,6,1], [1,2,3,4,5,7,3]
    deg = h.turned(z[..., left, :], z[..., right, :])[0]

    def angle(f):
        trace = (f[..., left, :, :] * f[..., right, :, :]).sum(axis=(-1,-2))
        return np.degrees(np.arccos(np.clip((trace-1)/2, -1, 1)))

    # Independent ZYX matrices, signed pitch follows heard_call's quaternion.
    euler = z[..., [3,1,2]] * [1,-1,1]
    direct = Rotation.from_euler('ZYX', euler.reshape(-1,3)).as_matrix()
    other = angle(direct.reshape(axes.shape))

    def rank(d):
        r = np.log1p(d / [1,1,1,1,1,2,2])
        adj = r[..., 5] - r[..., :5].mean(axis=-1)
        return s.share(adj[0], adj[1:])

    np.testing.assert_array_equal(rank(deg), rank(other))
    plain = s.share(deg[0, :, 5:], deg[1:, :, 5:])
    return np.column_stack((rank(deg), plain, rank(angle(axes))))


def replay(rows, m):
    x = np.column_stack([m[k] for k in ('p','pitch','roll','head','A')])
    panels = [select(rows, x, j) for j in GRID]
    fixed = panels[3]
    calc = {i: scores(at, x, m) for i, at in fixed.items()}
    keys = [i for i in fixed if calc[i] is not None]
    recs = np.array([rows[i]['REC'] for i in keys])
    a = np.stack([calc[i] for i in keys])
    print('fixed calls, controls, invalid', len(keys), sum(len(fixed[i])-1 for i in keys),
          len(fixed)-len(keys))
    print('fixed by REC', dict(Counter(recs.tolist())))
    print('lag | adjusted post pre A/M | ties side changes | rematched: n controls common adjusted')
    print('additional columns: common calls with old vs rebuilt controls, strict reversals')
    for k, panel in enumerate(panels):
        moved = {i: scores(at, x, m) for i, at in panel.items()}
        valid = [i for i in moved if moved[i] is not None]
        u = a[:, k, 0]
        changed = np.sign(u-.5) != np.sign(a[:, 3, 0]-.5)
        common = sorted(set(valid) & set(keys))
        old = np.mean([calc[i][k, 0] for i in common])
        new = np.mean([moved[i][k, 0] for i in common])
        print(k-3, a[:, k].mean(axis=0).round(6), sum(u == .5), sum(changed),
              len(valid), sum(len(panel[i])-1 for i in valid), len(common),
              round(np.mean([moved[i][k, 0] for i in valid]), 6),
              round(old, 6), round(new, 6), sum((u-.5)*(a[:, 3, 0]-.5) < 0))
    for rec in sorted(set(recs)):
        print('omit', rec, a[recs != rec, :, 0].mean(axis=0).round(4))
    joined = np.array(keys) <= 219
    print('post hoc: linked crops', joined.sum(), a[joined, :, 0].mean(axis=0).round(6))
    print('CSV line, twice control count, twice adjusted wins at each shift (half win = 1)')
    for i in keys:
        den = 2*(len(fixed[i])-1)
        print(i, den, *np.rint(calc[i][:, 0]*den).astype(int))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    table, motion = inputs(root)
    clock(flanks(root, table), motion['A'])
    replay(table, motion)
