"""Post-result check. Reselect after moving one timeline. See paired-span-stream.md."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_span as m
from paired_span_check import anchors


def shifts(rows):
    """Rotate the first n-1 role 1 codas with their following pauses."""
    track = sorted((r for r in rows if r.role == 1), key=lambda r: (r.start, r.line))
    size = len(track)-1
    if size < 2:
        return
    static = [r for r in rows if r.role != 1] + [track[-1]]
    for k in range(size):
        shifted = static.copy()
        t = track[0].start
        for i in range(k, k+size):
            j = i % size
            r = track[j]
            shifted.append(m.Row(r.line, r.role, tuple(t+(z-r.start) for z in r.marks)))
            t += track[j+1].start-r.start
        if t != track[-1].start:
            raise ValueError('Changed recording span')
        yield shifted


def gaps(rows):
    return dict(period=mean(abs(r['drift']) for r in rows),
                length=mean(abs(r['diff']) for r in rows),
                span=mean(abs(r['diff']+r['drift']) for r in rows))


def summarize(records):
    """Keep weights from offset zero. Draw one common shift for all three gaps."""
    counts = Counter()
    for rec, (n, values) in records.items():
        counts[m.DATES[rec[:6]]] += n
    rng = np.random.default_rng(10520)
    draws = {rec: rng.integers(len(values), size=19999)
             for rec, (_, values) in sorted(records.items())}
    out = dict(n=sum(counts.values()), recs=len(records), counts=counts, results={})
    if not records:
        return out
    for name in ('period', 'length', 'span'):
        samples = np.zeros(19999)
        sums = defaultdict(Counter)
        for rec, (n, values) in sorted(records.items()):
            day = m.DATES[rec[:6]]
            totals = [g[name]*n for g in values]
            sums[day].update(m.record(totals))
            samples += np.array(totals, float)[draws[rec]]/counts[day]/len(counts)
        days = {d: {k: F(x, counts[d]) for k, x in s.items()} for d, s in sorted(sums.items())}
        equal = m.avg(days.values())
        pooled = {k: sum(s[k] for s in sums.values())/out['n'] for k in equal}
        omit = {d: m.avg(v for other, v in days.items() if other != d) for d in days}
        hits = int((samples <= float(equal['observed'])+1e-9).sum())
        out['results'][name] = dict(days=days, equal=equal, pooled=pooled, omit=omit,
                                    hits=hits, tail=(hits+1)/(len(samples)+1))
    return out


def panel(path, digest):
    groups, bad, _ = m.load(path, digest, 30)
    variants = dict(main=lambda z: z, disjoint=lambda z: list(m.disjoint(z)),
                    different=lambda z: [r for r in z if r['na'] != r['nb']])
    records = {k: {} for k in variants}
    for rec, seq in sorted(groups.items()):
        for k, shifted in enumerate(shifts(seq)):
            cases, _ = anchors({rec: shifted}, bad)
            for key, select in variants.items():
                rows = select(cases)
                if rows and k == 0:
                    records[key][rec] = (len(rows), [])
                if rows and rec in records[key]:
                    records[key][rec][1].append(gaps(rows))
    return {key: summarize({r: v for r, v in by_rec.items() if len(v[1]) >= 2})
            for key, by_rec in records.items()}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    print(json.dumps(dict(s01=panel(args.s01, m.S01), s19a=panel(args.s19a, m.S19A)),
                     indent=2, sort_keys=True, default=float, allow_nan=False))
