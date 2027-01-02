"""Independent score check using the parent filter and trees per type and date."""
import csv
from collections import defaultdict
import math
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.spatial import cKDTree


def groups(path):
    parent = runpy.run_path(str(Path(__file__).parents[1] / 'type-refusal/check.py'))
    if parent['sha256'](path.read_bytes()).hexdigest() != parent['PINS']['pacific']:
        raise ValueError('S02 v2 required')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        raw = list(csv.DictReader(stream))
    # Carry the clan through the original exact-interval collapse.
    missing = ('', 'NA', '#N/A')
    for row in raw:
        if row['coda_type'] not in missing:
            row['coda_type'] += '@' + row['clan_name']
    clans = defaultdict(list)
    for d, n, v, name in parent['panel'](raw, 'pacific', 'primary'):
        label, clan = name.split('@')
        if clan not in missing:
            clans[clan].append((d, n, label, v))
    for clan, rows in clans.items():
        blocks = []
        last = None
        for d, n, t, v in sorted(rows):
            if last is None or (d.year != last.year and (d-last).days > 7):
                blocks.append([])
            blocks[-1].append((d, n, t, v))
            last = d
        for i in range(2, len(blocks)):
            for size in range(3, 11):
                def select(seq):
                    return [(d, t, v) for b in seq for d, n, t, v in b if n == size]
                train = select(blocks[:i-1])
                known = {t for d, t, v in train}
                cal = select([blocks[i-1]])
                seen = known | {t for d, t, v in cal}
                familiar = [v for d, t, v in cal if t in known]
                test = select([blocks[i]])
                if len(familiar) >= 10 and test:
                    first = {}
                    for d, t, v in test:
                        if t not in seen:
                            first.setdefault(t, d)
                    yield clan, train, familiar, test, first


def distances(train, probes):
    ref = defaultdict(list)
    for d, t, v in train:
        ref[t].append((d, v))
    names = sorted(ref)
    matrix, within, dates = [], [], []
    for name in names:
        days, raw = zip(*ref[name])
        x = np.log(raw)
        matrix.append(cKDTree(x).query(np.log(probes))[0])
        vals = []
        dates.append(len(set(days)))
        if dates[-1] > 1:
            for d in sorted(set(days)):
                mask = np.array([a == d for a in days])
                vals.extend(cKDTree(x[~mask]).query(x[mask])[0])
        within.append(vals)
    pool = [a for w in within for a in w]
    fallback = np.quantile(pool, .9) if pool else 1
    scales = [(np.quantile(w, .9) if count >= 3 else 0) or fallback or 1
              for count, w in zip(dates, within)]
    best = np.argmin(matrix, axis=0)
    raw = np.min(matrix, axis=0)
    return np.array(names)[best], np.c_[raw, raw / np.array(scales)[best]]


def main(path):
    panels = list(groups(path))
    events = [(g, d.year) for g, _, _, _, first in panels for d in first.values()]
    print('events, years, clans', len(events), len(set(y for g,y in events)),
          len(set(g for g,y in events)))
    if len(events)<20 or len(set(y for g,y in events))<5 or len(set(g for g,y in events))<3:
        return
    novel = defaultdict(list)
    familiar, hits = [], []
    for g, train, cal, test, first in panels:
        labels, scores = distances(train, cal + [v for d,t,v in test])
        m = len(cal)
        cutoff = np.sort(scores[:m], axis=0)[math.ceil(.8*m)-1]
        known = {t for d,t,v in train}
        for (d,t,v), label, accept in zip(test, labels[m:], scores[m:] <= cutoff):
            if first.get(t) == d:
                novel[g,d,t,len(v)].append(accept)
            elif t in known:
                familiar.append(accept)
                hits.append(accept & (label == t))
    assert len(novel) == len(events)
    years = defaultdict(list)
    for (_, d, _, _), accept in novel.items():
        years[d.year].append(np.mean(accept, axis=0))
    for year, vals in sorted(years.items()):
        print(year, len(vals), *np.round(np.mean(vals, axis=0), 7))
    print('debut mean', *np.mean([a for v in years.values() for a in v], axis=0))
    print('familiar, accepted, correct', len(hits), *np.sum(familiar, axis=0), *np.sum(hits, axis=0))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
