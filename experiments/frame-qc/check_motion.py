"""Independent recount of the 15-degree gate using orthogonal projection and atan2.

python3 -I check_motion.py INPUT_DIR early [files.tsv] > early_check.csv
Switch 'early' to 'later' to verify the reserved panel. INPUT_DIR contains the MAT files.
"""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

STOP = dict(zip("061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
                (26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620)))
K = np.arange(10, 31)


def length(v):
    return np.sqrt((v * v).sum(axis=-1))


def normalize(v):
    return v / np.maximum(1e-30, length(v))[..., None]


def orthogonal(x):
    a, m = x[..., :3], x[..., 3:]
    u = normalize(a)
    w = m - u * (m * u).sum(-1, keepdims=True)
    v = normalize(w)
    ok = (length(a) > 1e-8) & (length(m) > 1e-8) & (length(w) >= .1 * length(m))
    return np.stack([u, v, np.cross(u, v)], -2), ok


def transpose(r):
    return r.swapaxes(-2, -1)


def degrees(a, b):
    m = a @ transpose(b)
    skew = length(m[..., (2, 0, 1), (1, 2, 0)] - m[..., (1, 2, 0), (2, 0, 1)])
    return np.rad2deg(np.arctan2(skew, np.trace(m, axis1=-1, axis2=-2) - 1))


def conversion(x, y):
    a, ok_a = orthogonal(x)
    b, ok_b = orthogonal(y)
    c = transpose(b) @ a
    fit = x.reshape(*c.shape[:-2], 2, 3) @ transpose(c)
    ref = y.reshape(fit.shape)
    return c, ok_a & ok_b & (length(fit - ref) <= 1e-4 * length(ref)).all(-1)


def flags(x):
    def block(i, j):
        return orthogonal(sum(x[:, K+t] for t in range(i, j)) / (j-i))
    a, ok = block(-2, 0)
    b, ok_b = block(0, 2)
    jump = ok & ok_b & (degrees(a, b) >= 15)
    persist = jump.copy()
    sides = []
    for i in (-9, -5, 1, 5):
        f, valid = block(i, i+4)
        sides.append(f)
        persist &= valid
    for i in range(4):
        for j in range(i+1, 4):
            angle = degrees(sides[i], sides[j])
            persist &= (angle <= 6) if i//2 == j//2 else (angle >= 15)
    return np.stack([jump, persist])


def rotate(x, start, tile, axis):
    out = x.copy()
    on = np.arange(40) >= start[:, None]
    sn = np.sin(np.deg2rad(20)) * np.where(tile % 2 == 0, 1., -1.)[:, None]
    cs = np.cos(np.deg2rad(20))
    for offset in (0, 3):
        i, j = offset + (axis+1) % 3, offset + (axis+2) % 3
        u, v = x[..., i], x[..., j]
        out[..., i] = np.where(on, cs*u - sn*v, u)
        out[..., j] = np.where(on, sn*u + cs*v, v)
    return out


def recount(path):
    d = loadmat(path, squeeze_me=True)
    tag, fs = path.name[5:9], d['fs']
    seconds = min(int(len(d['p']) / fs), STOP.get(tag, 10**9)-30)
    x = np.c_[d['A'], d['M']]
    y = np.c_[d['Aw'], d['Mw']]
    ix = np.ceil(np.arange(seconds+1)*fs).astype(int)
    maps, ok = conversion(x[ix[:-1]], y[ix[:-1]])
    turn = degrees(maps[:-1], maps[1:])
    at = np.flatnonzero(turn >= 1) + 1
    steps = 0
    for t in at[(at >= 10) & (at <= seconds-10)]:
        edge = np.r_[np.repeat(t-1, 10), np.repeat(t, 10)]
        if ok[t-10:t+10].all() and np.max(degrees(maps[t-10:t+10], maps[edge])) <= .5:
            steps += 1
    forward = np.c_[np.cos(d['pitch'])*np.cos(d['head']), np.cos(d['pitch'])*np.sin(d['head']),
                    np.sin(d['pitch'])]
    all_data = np.c_[x, y, forward, d['p'], d['roll']]
    counts = np.zeros(19, dtype=int)
    for first in range(1, seconds//40, 50):
        tiles = np.arange(first, min(first+50, seconds//40))
        left, right = first*40, (tiles[-1]+1)*40
        span = slice(ix[left], ix[right])
        native = all_data[span].reshape(len(tiles), -1, all_data.shape[-1])
        c, valid = conversion(native[..., :6], native[..., 6:12])
        good = ((np.isfinite(native).all(-1) & (native[..., 15] >= 10) & valid
                 & (degrees(c, c[:, :1]) <= .5)).all(1))
        bins = ix[left:right+1]
        v = np.add.reduceat(all_data[span], bins[:-1]-bins[0], axis=0) / np.diff(bins)[:, None]
        v = v.reshape(len(tiles), 40, -1)
        tripods, valid = orthogonal(v[..., :6])
        good &= (valid & (length(v[..., 12:15]) > 1e-8)).all(1)
        p = v[good, :, 15]
        f = normalize(v[good, :, 12:15])
        g = tripods[good]
        u = v[good, :, :6]
        sharp = (f[:, K-3] * f[:, K+3]).sum(-1) <= np.cos(np.pi/6)
        prev, post = p[:, K]-p[:, K-5], p[:, K+5]-p[:, K]
        change = np.diff(p)
        reversal = np.zeros_like(sharp)
        for sign in (1, -1):
            before = sum((sign*change[:, K-a] > 0) for a in range(1, 6))
            after = sum((sign*change[:, K+a] < 0) for a in range(5))
            reversal |= ((sign*prev >= 2) & (sign*post <= -2) & (before >= 3) & (after >= 3))
        physical = sharp & reversal
        stable = (~sharp.any(1)) & (degrees(g, g[:, :1]).max(1) <= 8)
        alarms = flags(u)
        any_flag = alarms.any(-1)
        row = [len(u), sharp.any(1).sum(), physical.any(1).sum(), stable.sum()]
        for mask in (np.ones(len(u), bool), sharp.any(1), physical.any(1), stable):
            row.extend(any_flag[:, mask].sum(1))
        num = tiles[good][stable]
        t = 12 + (7*num + int(tag[:3])) % 17
        nearby = np.abs(K-t[:, None]) <= 2
        for axis in range(3):
            alarm = flags(rotate(u[stable], t, num, axis))
            row.extend((alarm & nearby).any(-1).sum(-1))
        counts += [len(tiles)] + row
    return [path.name[:9], steps] + counts.tolist()


if __name__ == '__main__':
    root, split = Path(sys.argv[1]), sys.argv[2]
    manifest = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).with_name('files.tsv')
    assert split in ('early', 'later')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow('tag C_steps tiles eligible sharp reversal stable all_J all_P sharp_J sharp_P '
                    'rev_J rev_P stable_J stable_P x_J x_P y_J y_P z_J z_P'.split())
    for name, digest, *_ in csv.reader(manifest.read_text().splitlines(), delimiter='\t'):
        if (name[:8] <= 'sw15_090') == (split == 'early'):
            file = root/name
            if sha256(file.read_bytes()).hexdigest() != digest:
                raise ValueError(name)
            writer.writerow(recount(file))
            sys.stdout.flush()
