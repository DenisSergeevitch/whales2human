"""Rebuild T-300 short-bin outcomes, held-out scores and matched comparisons."""
import csv
from bisect import bisect_left, bisect_right
from collections import defaultdict
import io
import itertools
import math
from pathlib import Path
import sys
import zipfile

import numpy as np
import pandas as pd

from . import buzz_mean_check as replay


def depths(archive):
    replay.check(archive, replay.BUZZ)
    by_tag = defaultdict(list)
    with zipfile.ZipFile(archive) as z, z.open('IsojunnoMiller_2018_ltab.csv') as f:
        for r in csv.DictReader(io.TextIOWrapper(f)):
            if not math.isclose(float(r['duration']), .5, abs_tol=1e-8):
                continue
            if r['depth'] != 'NA' and math.isfinite(float(r['depth'])):
                by_tag[r['ind']].append((round(float(r['sfromtot'])*1000), float(r['depth'])))
    index = {k: list(zip(*sorted(rows))) for k, rows in by_tag.items()}

    def window(row):
        t, d = index[row.tag]
        start = round(row.sfromtot*1000)
        return d[bisect_left(t, start):bisect_right(t, start+59500)]
    return window


def audit(m, scores):
    # Recalculate events and conditional errors without reusing the edge list.
    for col in ['B_only_loss', 'history_loss', 'cue_loss']:
        print(col, scores.groupby(['pair', 'B'])[col].mean().groupby(level=0).mean().mean())
    # Reconstruct the within-hour controls with direct odds and log scores.
    weights = 1/(6*scores.groupby('B').B.transform('size').to_numpy())
    rng = np.random.default_rng(321)
    null = np.zeros(1999)
    for _, g in scores.groupby(['B', 'hour']):
        k = rng.integers(len(g), size=1999)
        shifted = g.z.to_numpy()[(np.arange(len(g)) - k[:, None]) % len(g)]
        p = g.history.to_numpy()
        odds = p/(1-p)*1.5**(shifted-g.q.to_numpy())
        null += (np.log1p(odds)-g.y.to_numpy()*np.log(odds)) @ weights[g.index]
    print('controls as good', int(np.sum(null <= weights @ scores.cue_loss+1e-12)))
    for covered in (False, True):
        rows = scores.loc[scores.bins > 0] if covered else scores
        for day, group in rows.groupby('pair'):
            pairs = []
            for u, v in itertools.product(group[group.y == 1].itertuples(), group[group.y == 0].itertuples()):
                if u.B != v.B or u.z == v.z or abs(u.b_row-v.b_row) < 6:
                    continue

                def motion(r):
                    i = r.b_row-1
                    a, b, c = m.depth_first.iloc[i-2:i+1]
                    return c-b, abs((c-b)/(b-a)), np.sign(c-b)*(2*m.depth_mean.iloc[i-1]-b-c)

                du, ru, su = motion(u)
                dv, rv, sv = motion(v)
                if du*dv <= 0:
                    continue
                p = .6 if ru < rv and su > sv else .4 if ru > rv and su < sv else .5
                odds = p/(1-p) * 1.5**(2*u.z-1)
                pairs.append((u.b_row, u.z, (1-p)**2, 1/(1+odds)**2))
            df = pd.DataFrame(pairs, columns=['positive', 'flag', 'history', 'cue'])
            errors = df[['history', 'cue']]
            print('covered', covered, day, len(df), df.flag.sum(), 'pair vs retreat',
                  errors.mean().to_numpy(), errors.groupby(df.positive).mean().mean().to_numpy())


if __name__ == '__main__':
    minute, folder, log = map(Path, sys.argv[1:])
    text = log.read_text().split('HELD OUT\n')[1]
    bins = depths(folder/'sheets.zip')
    m, events = replay.verify(minute, text, short_bins=bins)
    scores = pd.read_csv(io.StringIO(text.split('CASES\n')[1]))
    lengths = [len(bins(m.iloc[i-1])) for i in scores.b_row]
    np.testing.assert_array_equal(lengths, scores.bins)
    audit(m, scores)
    replay.detail(folder, m, events)
