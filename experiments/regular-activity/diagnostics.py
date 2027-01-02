"""Descriptive only. Added after the planned measurements were known."""
from bisect import bisect_left
from collections import Counter

from detector import overlap


def unmatched(a, b, bounds):
    def events(seq):
        return [s for (_, e), (s, _) in zip(seq, seq[1:])
                if bounds[0] <= s <= bounds[1] and 20000 <= s-e <= 120000]

    def nearby(t, seq):
        i = bisect_left(seq, t-2000)
        return i < len(seq) and seq[i] <= t+2000

    eligible = events(b)
    starts = [s for s, _ in b]
    counts = Counter()
    for t in events(a):
        if nearby(t, eligible):
            counts['hit'] += 1
        elif nearby(t, starts):
            counts['other start'] += 1
        elif any(s <= t < e for s, e in b):
            counts['inside'] += 1
        else:
            counts['outside'] += 1
    return counts


def errors(tags, rc, clicks, spans):
    print('Post-score diagnostics, comparison against the other list of spans')
    for m, runs in spans.items():
        for name, a, b in [('RC', rc, runs), ('detected', runs, rc)]:
            counts = Counter()
            for k in tags:
                counts.update(unmatched(a[k], b[k], overlap(rc[k], clicks[k])))
            print(m, name, sorted(counts.items()))


def influence(panels):
    rows = panels['Dominica0']
    both = set.intersection(*({z['key'] for z in v} for v in rows.values()))
    for name, ev in rows.items():
        # Stored key is (unordered pair ID, B tag, native row), hence fixes A too.
        size = Counter(z['key'][:2] for z in ev)
        dirs = Counter(b[:-1] for g, b in size)
        delta = 0
        for z in ev:
            g, b = z['key'][:2]
            gain = z['losses']['C']-z['losses']['G']
            weight = 1/(len(dirs)*dirs[b[:-1]]*size[g, b])
            delta += weight*gain
            if z['key'] not in both:
                print('extra', name, b[:-1], z['flag'], 'direction n', size[g, b],
                      'weight', f'{weight:.8f}', 'raw gain', f'{gain:+.8f}',
                      'weighted gain', f'{weight*gain:+.8f}')
        print(name, 'reweighted total', f'{delta:+.8f}')


def gaps(tags, rc, clicks, spans):
    # Nearest RC start, earlier in a tie. Inspect starts lacking an eligible RC match.
    summary = Counter()
    for k in tags:
        lo, hi = overlap(rc[k], clicks[k])
        ranges = rc[k]
        for (_, end), (t, _) in zip(spans[k], spans[k][1:]):
            if not (lo <= t <= hi and 20000 <= t-end <= 120000):
                continue
            near = [i for i, (s, _) in enumerate(ranges) if abs(s-t) <= 2000]
            if not near or any(i and lo <= ranges[i][0] <= hi and
                               20000 <= ranges[i][0]-ranges[i-1][1] <= 120000 for i in near):
                continue
            idx = min(near, key=lambda i: abs(ranges[i][0]-t))
            if not idx or not lo <= ranges[idx][0] <= hi:
                summary['first or edge'] += 1
                continue
            delta = ranges[idx][0]-ranges[idx-1][1]
            kind = 'short' if delta < 20000 else 'long'
            assert kind == 'short' or delta > 120000
            # The interval of feasible lengths if both RC endpoints can move up to 2 s.
            close = delta+4000 >= 20000 and delta-4000 <= 120000
            summary[kind+' near limit' if close else kind+' far'] += 1
    print('learned near ineligible RC start', sorted(summary.items()))
