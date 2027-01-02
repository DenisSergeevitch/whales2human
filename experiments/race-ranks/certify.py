"""Outward-rounded lower certificate for *all* symmetric rank pairings.

The inputs to this mathematical check are the fitted binary64 partition
times and two rate arrays. All feasibility tests use integer inequalities.
"""

from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extra import potentials
from ranks import rank_times
from score import P, rates

N = 4096
S = 10**14
Q = 10**9


def fixed(x):
    a, b = float(x).as_integer_ratio()
    return a*S//b


def cdf(h, upper):
    # h is an integer integrated hazard in units 1/S^2. Convert exactly.
    # Decimal.exp rounds correctly to 40 significant digits. Survival is
    # in [0,1]. Two whole units at 1/S dominate arithmetic and truncation.
    assert 0 <= h < 10000*S*S
    survival = (-Decimal(h)/(S*S)).exp()
    p = int(S*(1-survival))
    return min(S, p+2) if upper else max(0, p-2)


def add(delta, times, hz):
    # Enclose each constant-rate segment using integer endpoints.
    ticks = [fixed(x) for x in times]
    envelopes = []
    for curve in hz:
        speeds = [fixed(x) for x in curve]
        low, high = [0], [0]
        for start, end, r in zip(ticks, ticks[1:], speeds):
            low.append(low[-1] + max(0, end-start-1)*r)
            high.append(high[-1] + (end-start+1)*(r+1))
        envelopes.append((speeds, low, high))
    (rw, _, hw), (rc, hc, _) = envelopes
    w, c = [cdf(lo[-1], False) for _, lo, _ in envelopes]
    W, C = [cdf(hi[-1], True) for _, _, hi in envelopes]
    d = S*(W+C)-W*C
    assert w > 0 and c > 0
    delta[:, 0] += Q*c*(S-W)//d
    weight = Q*w*c//d
    # The float curve only proposes times. For row i take one t early
    # enough that every W rank in it must start later than t. Count C
    # columns that must already have started then.
    cumulative = np.r_[0., np.cumsum(np.diff(times)*hz[0])]
    guess = rank_times(N, times, hz[0], cumulative, -np.expm1(-cumulative[-1]))
    guess = np.maximum(0., guess - 1e-7)
    indices = np.searchsorted(times, guess, side='right') - 1
    missed = 0
    for i, (t, k) in enumerate(zip(guess, indices.tolist()), 1):
        offset = fixed(t)-ticks[k]
        upper_w = cdf(hw[k] + (offset+1)*(rw[k]+1), True)
        if upper_w*N > i*w:
            missed += 1
            continue
        lower_c = cdf(hc[k] + max(0, offset-1)*rc[k], False)
        stop = lower_c*N//C
        delta[i, 0] += weight
        delta[i, stop] -= weight
    return missed


def certify(directory):
    codas, _ = P.read_s19a(directory)
    P.mark_disputed(codas)
    study = P.Study([c for c in codas if c.tag in P.FIRST])
    joined = [k for k in study.cases if k.cue]
    assert (len(joined), sum(k.y for k in joined)) == (262, 98)
    delta = np.zeros((N, N+1), dtype=np.int64)
    with localcontext() as ctx:
        ctx.prec = 40
        missed = sum(add(delta, *rates(k, study.clocks(k.date))) for k in joined)
    print('joined windows', len(joined), 'unused internal edges', missed, flush=True)
    cost = delta[:, :-1].cumsum(axis=1)
    del delta
    cost += cost.T.copy()
    scale = 2*len(joined)*Q
    # Use real prices as suggestions. Round column potentials, then take
    # exact row minima. No assumption about solver accuracy is needed.
    _, _, price = potentials(cost/scale)
    assert abs(price).max() < 100
    columns = np.floor(price*scale).astype(np.int64)
    rows = [int((row-columns).min()) for row in cost]
    for u, row in zip(rows, cost):
        assert np.all(u + columns <= row)
    value = Fraction(sum(rows) + sum(columns.tolist()), N*scale)
    gap = value-Fraction(98, 262)
    print('lower C fraction', value, '%.10f' % value)
    print('lower gap', gap, '%.10f' % gap)


if __name__ == '__main__':
    certify(Path(sys.argv[1]))
