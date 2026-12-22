"""T-300. Can the one-second Gulf profile check the middle whale's turns?"""
import sys
from pathlib import Path

import numpy as np
import rdata
from pyreadr import read_r

from . import buzz_slowing as slow
from . import buzz_turn as turn
from .buzz_turn_check import recover

START = 10*3600+34*60
FIRST = 37732+2450  # LATTE first local second


def align(tracks, p):
    ix = FIRST-START+3*np.arange(5851)
    best = min((np.median(abs(tracks['C'][:2925]-p[ix[:2925]+s])), abs(s), s)
               for s in range(-60, 61))[2]
    corrections = [(s, 0) for s in sorted({0, best})]
    for shift, bias in corrections + [(-15, -14.76)]:
        valid = True
        z = p[ix+shift]+bias
        for part in [slice(2925), slice(2925, None)]:
            errors = [abs(tracks[k][part]-z[part]) for k in 'CAB']
            med, p90 = np.percentile(errors[0], [50, 90])
            rivals = [np.median(x) for x in errors[1:]]
            print('clock', shift, len(errors[0]), 'C median p90, A B medians',
                  np.round([med, p90, *rivals], 4))
            valid &= med <= 5 and p90 <= 15 and med < min(rivals)
        print('accepted', shift, bias, bool(valid))
        if valid:
            yield shift, bias


def verify(folder, profile):
    # Second PDF and R readers. Index by printed plot times and profile seconds.
    slow.check(folder/'swss.pdf', 'd63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3')
    mid = recover(folder)[0]['mid']
    raw = rdata.read_rda(profile)['depthprof1'].set_index('second').depth
    elapsed = 11*3600+9*60+42 + 3*np.arange(len(mid)) - (10*3600+34*60)

    def errors(s, bias=0):
        return abs(raw.loc[elapsed+s].to_numpy()+bias-mid)

    best = min(range(-60, 61), key=lambda s: (np.median(errors(s)[:2925]), abs(s), s))
    assert best == -32
    for shift, bias in [(0, 0), (best, 0), (-15, -14.76)]:
        d = errors(shift, bias)
        late = np.sort(d[2925:])
        middle = (late[1462]+late[1463])/2
        print('second readers', shift, np.median(d[:2925]), middle)
        assert middle > 5


def main(folder, profile):
    slow.check(profile, '638955234a5a44f64a9b82a1e9a96f3d32e237d8eea2240ab4594a060dfd6d1d')
    g = read_r(str(profile))['depthprof1']
    assert (g.tag == 'sw02_254c').all() and np.array_equal(g.second, np.arange(42289))
    p = g.depth.to_numpy()
    assert np.isfinite(p).all()
    tracks = turn.latte(folder/'latte.pdf')
    if list(align(tracks, p)):
        raise ValueError('Unexpected qualifying clock. Check inputs before scoring.')
    verify(folder, profile)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
