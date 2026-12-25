"""T-789. Hold out both queried clips when checking a historical duration sequence."""
from collections import Counter
from itertools import accumulate, permutations
from math import fsum, log1p
from pathlib import Path
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_edges import DISPUTED, KNOWN, PIN, SEC, powers, read, ticks, wham

OLDER = {493: 1317, 494: 1318}


def candidates(table):
    historical, calls = {}, {}
    for r in read(table, PIN):
        key, n = int(r['codaNUM2018']), int(r['nClicks'])
        if not 2 <= n <= 10:
            continue
        g = tuple(ticks(r, f'ICI{i}') for i in range(1, n))
        duration = ticks(r, 'Duration')
        if min(g) <= 0 or duration <= 0:
            continue
        calls[key] = g
        if 2005 <= int(r['Date'][-4:]) <= 2012:
            historical[key] = duration, r['Date']
    return historical, calls


def neighbors(days, wav):
    lengths = {}
    for i in range(488, 500):
        with wave.open(str(wav/f'{i}.wav')) as f:
            lengths[i] = f.getnframes(), f.getframerate()

    def fits(i, key):
        n, rate = lengths[i]
        duration = days[key][0]
        result = abs(n*SEC-(SEC+duration)*rate) <= 2*SEC
        assert result == (abs(n-rate*(1+duration/SEC)) <= 2+1e-8)
        return result

    windows = [i for i in lengths if i not in OLDER]
    ranks = Counter()
    alternatives = []
    for sign in (1, -1):
        for k in sorted(days):
            keys = {i: k+sign*(i-493) for i in lengths}
            covered = [i for i in windows if keys[i] in days]
            hits = [i for i in covered if fits(i, keys[i])]
            if all(keys[i] in days and fits(i, keys[i]) for i in OLDER):
                print("central matches", sign, k, len(covered), len(hits), hits)
            if len(covered) == 10:
                ranks[sign, len(hits)] += 1
                if sign == 1 and k == OLDER[493]:
                    print("neighbors", [(i, keys[i], days[keys[i]][1], int(i in hits)) for i in windows])
                else:
                    alternatives.append((len(hits), sign, k))
    print("ten-neighbor counts by direction and score", sorted(ranks.items()))
    print("best other", max(alternatives))


def orders(channel, other, fs, gaps, origin=SEC//2):
    w = round(.002*fs)
    eps = np.finfo(float).eps
    mid, check = np.median(channel)+eps, np.median(other)+eps
    values = []
    for perm in permutations(gaps):
        positions = np.rint((origin+np.cumsum(perm[:-1]))*fs/SEC).astype(int)
        frames = channel[positions[:, None]+np.arange(-w, w+1)]
        score = np.log1p(frames.max(axis=1)/mid).mean()
        independent = [round((origin+t)*fs/SEC) for t in accumulate(perm[:-1])]
        assert independent == list(positions)
        second = fsum(log1p(max(other[k-w:k+w+1])/check) for k in independent)/len(independent)
        if abs(score-second) > 1e-6:
            raise ValueError((score, second))
        values.append((score, second))
    a = np.array(values)
    ranks = np.sum(a >= a[0]-1e-10, axis=0)
    assert ranks[0] == ranks[1]
    return len(values), int(ranks[0]), round(float(a[0, 0]), 7)


def main(table, wav):
    wham.check(wav)
    historical, calls = candidates(table)
    neighbors(historical, wav)
    for panel in (OLDER, DISPUTED, KNOWN):
        for file, key in panel.items():
            rate, data = wham.pcm(wav, file)
            power, alt = powers(data, rate)
            scores = [orders(x, y, rate, calls[key]) for x, y in zip(power.T, alt.T)]
            print(file, key, *scores)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
