"""Exploratory cross-date comparison after no local i references remained."""
from collections import Counter, defaultdict

import numpy as np

from minimal_vowels import TAGS


def templates(calls, tag, name, isolated):
    groups = defaultdict(list)
    for c in calls:
        if c.tag != tag and c.name != name and (not isolated or c.isolated):
            groups[c.tag, c.label].append(c.spectrum)
    return {t: np.stack([np.mean(groups[t, s], axis=0) for s in 'ai'])
            for t in TAGS if groups[t, 'a'] and groups[t, 'i']}


def predict(c, refs, omit=None):
    use = [v for k, v in refs.items() if k != omit]
    if len(use) < 2:
        return '-', []
    d = np.sqrt(np.mean((np.mean(use, axis=0)-c.spectrum)**2, axis=(1, 2)))
    return ('-' if d[0] == d[1] else 'ai'[np.argmin(d)]), d.round(5).tolist()


def transfer(cues):
    calls = [c for c in cues.values() if c.rhythm == '1+1+3']
    assert all(len(c.gaps) == 4 for c in calls)
    for isolated in (False, True):
        cache = {}
        scores = defaultdict(Counter)
        for c in calls:
            key = c.tag, c.name
            if key not in cache:
                cache[key] = templates(calls, *key, isolated)
            refs = cache[key]
            label, dist = predict(c, refs)
            if c.row in (1691, 1721):
                print('probe', isolated, c.row, label, dist, 'omissions',
                      {t: predict(c, refs, t)[0] for t in refs})
            if c.row not in (1683, 1717, 1691, 1721):
                scores[c.tag][c.label+label] += 1
        for tag in TAGS:
            counts = scores[tag]
            totals = [sum(n for key, n in counts.items() if key[0] == s) for s in 'ai']
            ba = (sum(counts[s+s]/n for s, n in zip('ai', totals))/2
                  if min(totals) and not any(k.endswith('-') for k in counts) else None)
            print('isolated training', isolated, tag, dict(counts), 'BA', ba)
