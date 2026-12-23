"""The S01 ratio behind the gate's projection: W01 forecasts split by the click that issues them.

usage: python3 -I s01_ratio.py D      (reads D/sperm-whale-dialogues.csv, SHA-256 checked)

Our own rewrite of the W01 rule (discoveries/closing.md) on the seven S01 development dates,
which W01 itself used and published; it imports no repository code. Equal-length views of one
call on different tags of a date (gaps within 2 ms) count once, as in W01. A forecast is issued
at the click that ends the first gap of at least 100 ms from the gap ending at click nine; it
succeeds if the call ends within two more clicks. Peers: the same date, not yet crossed by that
click, elapsed time within 100 ms and pace within 10 ms; the three nearest by
|elapsed difference| + 4 x |pace difference| give the expectation.
Expect 115 eligible, 74 forecasts, 52/54 matched against 32.67, and at click 12 or later
51 matched (49 successes against 30.00), so 51/115 matched forecasts per eligible opening.
"""
import csv
import hashlib
import os
import sys
from collections import defaultdict
from statistics import mean, median

SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
DATES = {'sw106a': '2014-04-16', 'sw106b': '2014-04-16', 'sw114a': '2014-04-24', 'sw114b': '2014-04-24',
         'sw119a': '2014-04-29', 'sw119b': '2014-04-29', 'sw061b': '2015-03-02', 'sw078a': '2015-03-19',
         'sw078b': '2015-03-19', 'sw078c': '2015-03-19', 'sw085a': '2015-03-26', 'sw090a': '2015-03-31',
         'sw090b': '2015-03-31'}


def opening(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    p = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return p if .03 <= p <= .06 else None


def main(D):
    path = os.path.join(D, 'sperm-whale-dialogues.csv')
    if hashlib.sha256(open(path, 'rb').read()).hexdigest() != SHA:
        raise SystemExit('sperm-whale-dialogues.csv differs from the pinned SHA-256')
    seen = defaultdict(list); byday = defaultdict(list)
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        tag = r['REC'][:6]
        if tag not in DATES or int(r['nClicks']) < 9:
            continue
        n = int(r['nClicks']); g = [float(r[f'ICI{i}']) for i in range(1, n)]; day = DATES[tag]
        if any(tag != o and max(abs(a - b) for a, b in zip(g, old)) < .002 for o, old in seen[day, len(g)]):
            continue
        seen[day, len(g)].append((tag, g))
        p = opening(g)
        if p is not None:
            byday[day].append((g, p))
    elig = sum(map(len, byday.values()))
    st = defaultdict(lambda: dict(issued=0, hits=0, matched=0, matched_hits=0, expected=0.0))
    for grp in byday.values():
        for g, p in grp:
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .1), None)
            if k is None:
                continue
            s = st['>=12' if k + 1 >= 12 else '9-11']; hit = len(g) - k <= 2
            s['issued'] += 1; s['hits'] += hit
            el = sum(g[:k]); peers = []
            for h, op in grp:
                if len(h) < k or max(h[7:k]) >= .1:
                    continue
                dt, dp = abs(sum(h[:k]) - el), abs(op - p)
                if dt <= .1 and dp <= .01:
                    peers.append((dt + 4 * dp, len(h) - k))
            if peers:
                s['matched'] += 1; s['matched_hits'] += hit
                s['expected'] += mean(l <= 2 for _, l in sorted(peers, key=lambda x: x[0])[:3])   # rank by distance only, as closing.py
    print('eligible', elig, 'dates', len(byday))
    for key in ('9-11', '>=12'):
        s = st[key]
        print(f"issued at click {key}: forecasts {s['issued']}, within two {s['hits']}, matched {s['matched']}, "
              f"matched within two {s['matched_hits']} against {s['expected']:.2f}")
    m12 = st['>=12']['matched']
    print(f'ratio: {m12} matched forecasts at click 12 or later per {elig} eligible openings = {m12 / elig:.4f}')


if __name__ == '__main__':
    main(sys.argv[1])
