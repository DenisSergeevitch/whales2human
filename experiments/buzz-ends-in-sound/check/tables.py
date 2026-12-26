"""The two sets of table rhythms, written from the words of plan.md and of the pages it links to.
Nothing here touches sound.

Choices the plan leaves open (T = tables):
T1  "all 74 long calls (five dates)": the plan does not say which. Taken from the linked page: the 115 calls that pass
    the opening of W01 on the seven development dates, one view per call, and of these the ones with 16 clicks or more.
T2  "five buzz ends of each of the 20 Dominica whales": the plan does not say from which buzzes nor which five.
    Pool: 60 clicks or more and a pause of 1 s or more after it, as on the linked page (2,836). Five at random, seed below.
T3  "middle third, by the number of clicks": of n clicks the ones from n//3 to n - n//3, and the gaps between them.
"""
import csv, collections, os
import numpy as np

DATA = os.path.join(os.environ.get('DOMINICA', '.'), '')      # folder with sperm-whale-dialogues.csv, buzz_clicks.csv and buzz_events.csv
DEV = {106: '2014-04-16', 114: '2014-04-24', 119: '2014-04-29', 61: '2015-03-02', 78: '2015-03-19', 85: '2015-03-26', 90: '2015-03-31'}


def steady(gaps):
    """each of the last four gaps longer than the one before it: five gaps, six clicks"""
    g = np.asarray(gaps)[-5:]
    return len(g) == 5 and bool(np.all(np.diff(g) > 0))


def call_pace(g):
    """median of the first six gaps, or of the six after the larger of the first two if that one is at least 100 ms"""
    i = 0 if g[0] >= g[1] else 1
    return float(np.median(g[i + 1:i + 7]) if g[i] >= .1 else np.median(g[:6]))


def calls():
    """the calls that W01 can start on: list of (date, gaps in s), one view per call"""
    out = []
    for r in csv.DictReader(open(DATA + 'sperm-whale-dialogues.csv')):
        day = int(r['REC'][2:5])
        n = int(r['nClicks'])
        if day not in DEV or n < 9:
            continue
        g = np.array([float(r[f'ICI{k}']) for k in range(1, min(n, 29))])
        if len(g) != n - 1 or np.any(g <= 0):
            continue
        if np.any(g[:8] < .015) or np.any(g[:2] > .230) or not .030 <= call_pace(g) <= .060:
            continue
        rec = r['REC'].split('_')[0][:6]                      # the tag: sw061b
        if any(d == DEV[day] and rc != rec and len(h) == len(g) and np.all(np.abs(h - g) < .002) for d, h, rc in out):
            continue
        out.append((DEV[day], g, rec))
    return [(d, g) for d, g, _ in out]


def buzz_pace(g):
    n = len(g) + 1                                             # clicks
    a, b = n // 3, n - n // 3
    return float(np.median(g[a:b - 1]))


def buzzes():
    """all Dominica buzzes with 60 clicks or more and 1 s of silence after them: list of (whale, gaps)"""
    ev = {r['event_id']: r for r in csv.DictReader(open(DATA + 'buzz_events.csv'))}
    t = collections.defaultdict(list)
    for r in csv.DictReader(open(DATA + 'buzz_clicks.csv')):
        t[r['event_id']].append((int(r['click_index']), float(r['click_time_from_buzz_start_s'])))
    out, n = [], collections.Counter()
    for e, r in ev.items():
        n['all'] += 1
        x = np.array([b for _, b in sorted(t[e])])
        p = r['post_buzz_pause_s']
        if p in ('', 'nan', 'NaN', 'NA'):
            n['no pause'] += 1; continue
        if len(x) < 60:
            n['short'] += 1; continue
        if float(p) < 1:
            n['goes on'] += 1; continue
        n['used'] += 1
        out.append((r['individual_id'], np.diff(x)))
    return out, n


def five_each(pool, k=5, seed=1):
    rng = np.random.default_rng(seed)
    by = collections.defaultdict(list)
    for w, g in pool:
        by[w].append(g)
    out = []
    for w in sorted(by):
        for i in sorted(rng.choice(len(by[w]), min(k, len(by[w])), replace=False)):
            out.append((w, by[w][i]))
    return out


def equal(groups, values):
    by = collections.defaultdict(list)
    for a, v in zip(groups, values):
        by[a].append(v)
    return float(np.mean([np.mean(v) for v in by.values()]))


if __name__ == '__main__':
    c = calls()
    L = [(d, g) for d, g in c if len(g) >= 15]
    print('calls', len(c), 'long', len(L))
    print({d: (sum(x == d for x, _ in L), sum(steady(g) for x, g in L if x == d)) for d in sorted(set(d for d, _ in L))})
    print('steady long calls', np.mean([steady(g) for _, g in L]), 'dates equal', equal([d for d, _ in L], [steady(g) for _, g in L]))
    fin = [g[-1] >= 2.5 * call_pace(g) for _, g in L]
    print('calls finished', sum(fin), 'steady of the finished', np.mean([steady(g) for (_, g), f in zip(L, fin) if f]),
          'dates equal', equal([d for (d, _), f in zip(L, fin) if f], [steady(g) for (_, g), f in zip(L, fin) if f]))
    lost = []
    for _, g in L:                                             # lose one click two to five places before the last one
        t = np.concatenate([[0], np.cumsum(g)])
        for k in (2, 3, 4, 5):
            lost.append(steady(np.diff(np.delete(t, len(t) - 1 - k))))
    print('one click lost 2 to 5 places before the last: steady', np.mean(lost))
    lost = {}
    for k in range(1, 7):
        lost[k] = np.mean([steady(np.diff(np.delete(np.concatenate([[0], np.cumsum(g)]), len(g) - k))) for _, g in L])
    print('  by place', {k: round(float(v), 3) for k, v in lost.items()})
    b, n = buzzes()
    print(dict(n), 'whales', len(set(w for w, _ in b)))
    print('steady buzzes', np.mean([steady(g) for _, g in b]), 'whales equal', equal([w for w, _ in b], [steady(g) for _, g in b]))
    fin = np.array([g[-1] >= 2.5 * buzz_pace(g) for _, g in b])
    print('buzzes finished', fin.mean(), 'whales equal', equal([w for w, _ in b], fin), 'steady of the finished, whales equal',
          equal([w for (w, _), f in zip(b, fin) if f], [steady(g) for (_, g), f in zip(b, fin) if f]))
    sh = []
    for s in range(1000):
        f = five_each(b, 5, s)
        sh.append(equal([w for w, _ in f], [steady(g) for _, g in f]))
    print('share of steady among five random ends of each whale, 1000 draws: mean %.3f sd %.3f  5%% %.3f  95%% %.3f' % (np.mean(sh), np.std(sh), *np.quantile(sh, [.05, .95])))
    f = five_each(b)
    print('my draw', len(f), equal([w for w, _ in f], [steady(g) for _, g in f]))
