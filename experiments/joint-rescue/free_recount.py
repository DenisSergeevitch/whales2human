"""Recount T-4992 from the adjacent public free.txt only. Standard Python."""
from math import exp, lgamma, log, log1p
from pathlib import Path

ARMS = ('free', 'linked')
STRESS = ('side', 'same', 'double', 'silent')
MODELS = ('Track', 'Refit', 'Wide', 'Last82')


def upper(k, n):
    """Solve Pr[Bin(n,p) <= k] = 0.05/8 by summing masses and bisecting p."""
    if k == n:
        return 1.
    left, right = k/n, 1.
    c = lgamma(n+1) - lgamma(k+1) - lgamma(n-k+1)
    for _ in range(50):
        p = (left+right)/2
        term = exp(c + k*log(p) + (n-k)*log1p(-p))
        total = term
        for j in range(k, 0, -1):
            term *= j/(n-j+1) * (1-p)/p
            total += term
            if term < 1e-20:
                break  # Downward ratios below one for p >= k/n.
        if total > .05/8:
            left = p
        else:
            right = p
    return (left+right)/2


def check_pair(fields, a, b, both_limits):
    g, l, n = map(int, fields[:3])
    assert n == 5000 and min(g, l, a-g, n-a-l) >= 0 and a-g == b-l
    # Lower limit on successes equals one minus the upper limit on failures.
    delta = 100*(a-b)/n
    lo = 100*(1-upper(n-g, n)-upper(l, n))
    hi = 100*(upper(g, n)+upper(n-l, n)-1)
    expected = [delta, lo, hi] if both_limits else [delta, lo]
    assert len(fields) == 3+len(expected)
    assert all(abs(float(z)-v) <= .00000501 for z, v in zip(fields[3:], expected))
    return lo > -2 and hi < 2 if both_limits else lo > 0


def recount(lines):
    rows, gains, gaps, replacement = {}, {}, {}, {}
    for line in lines:
        t = line.split()
        if not t or t[0] not in ('ROW', 'GAIN', 'GAP'):
            continue
        if t[:3] == ['ROW', 'panel', 'arm']:
            continue
        tag = t[1]
        assert tag in ('N', 'V')
        if t[0] == 'GAP':
            assert tag not in gaps
            gaps[tag] = t[2:]
            continue
        arm = t[2]
        if t[0] == 'GAIN':
            assert arm in ARMS and (tag, arm) not in gains
            gains[tag, arm] = t[3:]
            continue
        assert arm in ARMS + STRESS
        model = t[3]
        assert model in MODELS and (tag, arm, model) not in rows
        p, f, w, a, b, r, u, v, z = map(int, t[4:])
        assert p == (10000 if arm in ARMS else 2000)
        assert 0 <= u <= r <= p and 0 <= f-u <= p-r
        assert replacement.setdefault((tag, p), r) == r
        for alarms, hits, wins in ((w, a, v), (f-w, b, z)):
            assert all(0 <= k <= p//2 for k in (alarms, hits, wins))
            # Target-only alerts imply ranking wins. Background-only alerts cannot win.
            assert hits-alarms <= wins <= p//2+hits-alarms
        rows[tag, arm, model] = a, b, f <= p//100 and w <= p//200
    assert len(rows) == 2*len(MODELS)*(len(ARMS)+len(STRESS))
    assert len(gains) == 4 and len(gaps) == 2
    tests, timing = [], []
    for tag in 'NV':
        for arm in ARMS:
            refit, wide = rows[tag, arm, 'Refit'], rows[tag, arm, 'Wide']
            gain = check_pair(gains[tag, arm], wide[0], refit[0], False)
            tests.append(wide[2] and gain)
            print(tag, arm, 'Wide minus Refit, weak/strong hits',
                  wide[0]-refit[0], wide[1]-refit[1], 'caps', wide[2],
                  'positive lower limit', gain, 'half weak found', wide[0] >= 2500)
        linked, free = [rows[tag, arm, 'Wide'][0] for arm in ('linked', 'free')]
        timing.append(check_pair(gaps[tag], linked, free, True))
        print(tag, 'Wide timing interval strictly inside +/-2 pp', timing[-1])
        g, l = map(int, gaps[tag][:2])
        print(tag, 'descriptive weak overlap: both, either, changed',
              linked-g, free+g, g+l)
        print(tag, 'stress arms over a Wide alarm cap',
              [a for a in STRESS if not rows[tag, a, 'Wide'][2]])
    print('All four operational tests', all(tests), 'both timing tests', all(timing))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    recount(Path(__file__).with_name('free.txt').read_text(encoding='utf-8').splitlines())
