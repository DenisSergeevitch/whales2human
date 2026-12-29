"""Recount from private mark tables, then revisit the flanked case in raw sound."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
FS = 16000
DEV = np.array([384, 705])


def independent(m):
    t, level = m[:, :2].T
    strong = level >= 18
    out = {}
    for i in np.flatnonzero(strong):
        inside = ((m[:, 2:]-m[i, 2:])**2).sum(axis=1) <= 4
        past = np.flatnonzero(strong & inside & (t <= t[i]))[-4:]
        if len(past) != 4:
            continue
        gaps = np.diff(t[past])
        p = np.sort(gaps)[1]
        if gaps.min() < 4800 or gaps.max() > 19200 or max(abs(gaps-p))*25 > 3*p:
            continue
        dt = t-t[i]
        hits = dt[inside & strong]
        first = hits[(hits*20 >= p*17) & (hits*20 <= p*23)]
        second = hits[(hits*10 >= p*17) & (hits*10 <= p*23)]
        l, r = level[past[[0, -1]]]
        out[int(t[i])] = (dt[past[:3]], [4*r-l, 3*r, 2*r+l],
                          int(first[np.argmin(abs(first-p))]) if first.size else 0,
                          second, dt[inside & ~strong], dt[~inside & strong])
    return out


def raw_check(path, a, b, c):
    buf = path.read_bytes()
    assert f'{sha256(buf).hexdigest()}  {path.name}' in (HERE/'pcm.sha256').read_text()
    raw = np.frombuffer(buf, '<i4').reshape(-1, 4)/2**31
    d = raw[1:] - raw[:-1]
    print(path.stem, 'file samples', a, b, c)
    if path.name.startswith('AMAR705.'):
        a, b, c = (i-325*FS for i in (a, b, c))

    def wave(i):
        assert np.max(abs(raw[i-17:i+32])) < .999
        v = d[i-17:i+31].ravel()
        return v/np.linalg.norm(v) if np.any(v) else v

    def power(i):
        k = (i//FS-1)*FS
        e = np.sum(d[i-5:i+3]**2)
        bg = np.median((d[k+3:k+FS-5]**2).reshape(-1, 32).sum(axis=1))
        return np.array([e, bg, e/bg])

    print('level dB', *(f'{10*np.log10(power(i)[2]):.6f}' for i in (a, b, c)))
    print('change peak background level', *(f'{z:+.6f}' for z in 10*np.log10(power(b)/power(a))))
    for label, ref in [('anchor', a), ('flank', c)]:
        template = wave(ref)
        vals = [max(abs(template @ wave(b+shift+j)) for j in range(-16, 17))
                for shift in (0, -1920, 1920)]
        print('template', label, 'real early late', *(f'{v:.4f}' for v in vals))


def main(data, out):
    with (out/'decisions.csv').open() as f:
        rows = list(csv.DictReader(f))
    lookup = {(r['day'], int(r['t384']), int(r['t705'])): r for r in rows}
    assert len(lookup) == len(rows)
    repeated = [Counter((day, t[i]) for day, *t in lookup) for i in (0, 1)]
    losses, recovered = set(), set()
    seen, groups, scores = set(), Counter(), []
    for path in sorted(out.glob('AMAR384.*.csv')):
        date = path.name.split('.')[1][:8]
        day = f'{date[:4]}-{date[4:6]}-{date[6:]}'
        other, = out.glob('AMAR705.'+date+'*.csv')
        left, right = [np.loadtxt(p, delimiter=',') for p in (path, other)]
        right[:, 0] += 325*FS
        a, b = independent(left), independent(right)
        daily = []
        offset = (331 if other.stem.endswith('56Z') else 329)*FS
        for x, u in a.items():
            for y, v in b.items():
                if not (160000 <= x < 2800000 and abs(y-x-offset) <= 32000 and
                        max(abs(u[0]-v[0])) <= 128):
                    continue
                key = day, x, y
                seen.add(key)
                r = lookup[key]
                guess = DEV[np.argmin([u[1], v[1]], axis=0)]
                assert list(guess) == [int(r[k]) for k in ('trend', 'last', 'reverse')]
                assert (u[2], v[2]) == (int(r['dt384'] or 0), int(r['dt705'] or 0))
                group = 'reused' if repeated[0][day, x]>1 or repeated[1][day, y]>1 else 'unique'
                groups[group, 'total'] += 1
                if bool(u[2]) == bool(v[2]):
                    assert r['loss'] == ('neither' if u[2] else 'both')
                    daily.append(np.zeros(3))
                    continue
                i = int(u[2] > 0)
                assert int(r['loss']) == DEV[i]
                daily.append(np.where(guess == DEV[i], 1, -1))
                groups[group, 'single'] += 1
                for rule, win in zip(('trend', 'last', 'reverse'), guess == DEV[i]):
                    groups[group, rule] += int(win)
                lost, interval, origin = (v, u[2], y) if i else (u, v[2], x)
                losses.add((day, i, origin))
                assert int(r['collision']) == np.any(abs(lost[5]-interval) <= 128)
                flanks = [(int(s), int(t)) for s in u[3] for t in v[3] if abs(s-t)<=128]
                assert int(r['flank']) == bool(flanks)
                for k, shift in [('early', -1920), ('late', 1920), ('weak', 0)]:
                    delta = lost[4]-interval-shift
                    ok = delta[abs(delta)<=96]
                    err = int(ok[np.argmin(abs(ok))]) if ok.size else None
                    assert r[k] == (str(err) if ok.size else '')
                    if not shift and ok.size:
                        recovered.add((day, i, origin+interval+err))
                        groups[group, 'recoveries'] += 1
                        if flanks:
                            for j, p in enumerate([path, other]):
                                t = [x, y][j]
                                raw_check(data/(p.stem+'.pcm'), t, t+interval+(err if i==j else 0),
                                          t+min(flanks)[j])
        if daily:
            scores.append(np.mean(daily, axis=0))
    assert seen == set(lookup)
    print('verified', len(rows), 'rows, means', *(f'{v:+.6f}' for v in np.mean(scores, axis=0)))
    print('distinct missed anchors, recovered peaks', len(losses), len(recovered))
    for group in ('unique', 'reused'):
        print(group, 'total single trend last reverse recoveries',
              *(groups[group, k] for k in ('total', 'single', 'trend', 'last', 'reverse', 'recoveries')))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
