"""Recount conditional exclusions from #43 at several constant speeds."""
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import sys

import numpy as np

from .vertical import ARRAY, MS, RATE, detect


def ceiling(lags):
    # Reversing the array leaves all pair distances unchanged. For each
    # assignment find the most restrictive pair, then take the best assignment.
    pairs = [(i, j, abs(int(lags[i])-int(lags[j]))-MS)
             for i, j in combinations(range(4), 2)
             if abs(int(lags[i])-int(lags[j])) > MS]
    if not pairs:
        return np.inf
    return max(min(20*abs(s[i]-s[j])*RATE/lag for i, j, lag in pairs)
               for s in permutations(range(5), 4) if s[0] < s[1])


def audit(root):
    counts = Counter()
    rows = []
    manifest = Path(__file__).with_name("vertical.sha256")
    for n, line in enumerate(manifest.read_text().splitlines(), 1):
        digest, name = line.split()
        _, hits, _ = detect(root/name, digest, counts)
        for hit in hits:
            rows.append(hit.lags)
            if (n, hit.t) == (5, 2822088):
                span = int(np.ptp(hit.lags))
                print("005 span samples, ms, span speed limit, geometry limit",
                      span, span/MS, 80*RATE/(span-MS), ceiling(hit.lags))
        print("file, matches", n, len(hits), flush=True)
    lag = np.stack(rows)
    separation = 20*np.abs(ARRAY[:, None, :]-ARRAY[:, :, None])
    limits = np.array([ceiling(x) for x in lag])
    excess = np.abs(lag[:, :, None]-lag[:, None, :])-MS
    print("matches", len(rows), "speed, span vetoes, geometry vetoes")
    for speed in (1400, 1450, 1500, 1536):
        veto = np.ones(len(rows), dtype=bool)
        for distance in separation:
            veto &= (excess*speed > distance*RATE).any(axis=(1, 2))
        span_veto = (np.ptp(lag, axis=1)-MS)*speed > 80*RATE
        assert np.all(veto == (limits < speed))
        assert not np.any(span_veto & ~veto)
        print(speed, span_veto.sum(), veto.sum())
    assert veto.sum() == counts["geometry veto"]


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
