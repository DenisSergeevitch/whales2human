"""Evaluate the fixed restart forecasts, field wearer controls and pressure screen."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import os
import sys

for env in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[env] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from inputs import ref, load, labels, OFF, PAIRS, TAGS, NOR
from detector import Record, train
import recount as qr
from bisect import bisect_left
from math import isfinite
from inputs import norway

PAIR = {'241': TAGS, '248': ('sw19_248a', 'sw19_248b')}
CLOCKS = {'native': (0, 0), 'list-3': (-3000, 0), 'list+3': (3000, 0),
          'both-3': (-3000, -3000), 'both+3': (3000, 3000)}


class History:
    def __init__(self, rows):
        self.rows = rows
        self.times = [r.available for r in rows]

    def at(self, t, limit):
        j = bisect_left(self.times, t)
        if j == len(self.times) or self.times[j] > limit:
            return None
        r = self.rows[j]
        if not r.exposure_known or not isfinite(r.metres):
            return None
        if r.available == t:
            return r.metres
        if not j:
            return None
        l = self.rows[j-1]
        width = r.available-l.available
        if not l.exposure_known or not isfinite(l.metres) or width > 60001:
            return None
        return l.metres+(r.metres-l.metres)*(t-l.available)/width


def separate(left, right, t):
    count = 0
    for lag in (300000, 240000, 180000):
        a, b = [h.at(t-lag, t-80000) for h in (left, right)]
        if a is None or b is None:
            return None
        count += abs(a-b) >= 20
    return count >= 2


def restarts(seq):
    return [s.start for p, s in zip(seq, seq[1:]) if 20000 <= s.start-p.end <= 120000]


def placed(ranges, offset):
    return [ref.Span(a+offset, b+offset, i, i) for i, (a, b) in enumerate(ranges)]


def patterns(ts, at, radius):
    lo, hi = np.searchsorted(ts, [at-radius, at+radius+1])
    for i in range(lo, min(hi, len(ts)-4)):
        gaps = np.diff(ts[i:i+5])
        if min(gaps) >= 200 and max(gaps) <= 2000:
            yield ts[i], gaps


def shared(a, b, start):
    for first, gaps in patterns(a, start, 2000):
        for _, other in patterns(b, first, 3000):
            if np.all(np.abs(gaps-other) < 2):
                return True
    return False


def openings(a, b, bounds, marks, times, histories):
    lo, hi = bounds
    other = restarts(marks[b])
    counts = Counter()
    for start in restarts(marks[a]):
        if not lo <= start <= hi-20000:
            continue
        t = start+20000
        x, y = [times[k][:np.searchsorted(times[k], t, side='right')] for k in (a, b)]
        counts['starts'] += 1
        counts['no5'] += int(not any(True for _ in patterns(x, start, 2000)))
        near = any(abs(s-start) <= 3000 for s in other)
        counts['near'] += int(near)
        if shared(x, y, start):
            counts['shared'] += 1
            continue
        counts['unshared'] += 1
        counts['near_unshared'] += int(near)
        ok = separate(histories[a], histories[b], t)
        counts['missing'] += int(ok is None)
        counts['pass'] += int(ok is True)
    return counts


def prefix(r, records, offsets, full, fresh):
    a, b, t = r['a'], r['b'], r['issue_ms']
    q = t-80000
    times, spans = {}, {}
    for k in (a, b):
        off = offsets[k]
        ts, seq = records[k].before(t-off, fresh)
        times[k] = off+ts
        spans[k] = placed(seq, off)
    right = spans[b]
    assert ref.own_rc_context(right, [s.start for s in right], q) == tuple(r['h'][4:])

    def risk(seq, shift):
        # Moving the query in the opposite direction preserves span IDs.
        state, prev, nxt = ref.classify_risk(seq, [s.start for s in seq], q-shift)
        return state, prev, nxt.start if nxt else None

    for dx in (-1000, 0, 1000):
        assert risk(spans[a], dx) == risk(full[a], dx)
    expected = risk(spans[a], 0)
    state, prev, start = expected
    assert state == r['sound'] and (q-prev.end)/1000 == r['c'][10]
    if state == 'continued':
        return 'pause'
    unstable = any(risk(spans[a], dx) != expected for dx in (-1000, 1000))
    copied = shared(times[a], times[b], start)
    return ('use', 'unstable', 'shared', 'both')[int(unstable)+2*int(copied)]


def replay(group, pair, source, check_source, fit, check_fit):
    ref.GROUPS[group] = pair
    rows = ref.collect_group(source, group, 0, True)
    issued, scored, _, _ = qr.scan_collect_group(check_source, group, pair, 0, True)
    for ours, other in [(rows['issued'], issued), (rows['scored'], scored)]:
        assert len(ours) == len(other)
        for r, s in zip(ours, other):
            assert all(r[k] == s[k] for k in ('key', 'issue_ms', 'sound', 'h', 'c', 'y'))
    ev = ref.score_rows(rows['scored'], fit)
    if scored:
        check = qr.eval_with_qr(scored, check_fit)
        for z, w in zip(ev, check, strict=True):
            assert z['key'] == w['key']
            assert all(abs(z['p'][m]-w['p'][m]) < 1e-10 for m in ref.MODELS)
    return rows['issued'], ev


def panel(group, pair, inputs, records, shift=(0, 0), censor=True, trim=True):
    pressure, exclusions, fit, check_fit = inputs
    offsets, depths, cuts = {}, {}, {}
    for j, k in enumerate(pair):
        offsets[k] = (NOR[k] if k in NOR else OFF[k])+j*shift[0]
        dx = j*shift[1]
        depths[k] = [ref.DepthRow(d.start+dx, d.available+dx, d.metres, d.locator,
                                  d.exposure_known) for d in pressure[k]]
        cuts[k] = [s+dx for s in exclusions[k]] if censor else []
    times = {k: records[k].ts+offsets[k] for k in pair}
    lo, hi = max(int(v[0]) for v in times.values())+180000, min(int(v[-1]) for v in times.values())
    start = max(lo, max(v[0].start for v in depths.values())+180000)
    stop = min(hi, min(v[-1].available for v in depths.values()),
               min((s-20000 for v in cuts.values() for s in v), default=hi))
    histories = {k: History(v) for k, v in depths.items()}
    marks = {k: placed(records[k].spans, offsets[k]) for k in pair}
    op = {a: openings(a, b, (start, stop), marks, times, histories)
          for a, b in (pair, pair[::-1])} if group in PAIR else {}
    raw = {k: [(s.start, s.end, i) for i, s in enumerate(marks[k])] for k in pair}
    depth = {k: [(d.start, d.available, d.metres, d.locator, d.exposure_known)
                 for d in depths[k]] for k in pair}
    issued, ev = replay(group, pair, (marks, depths, cuts), (raw, depth, cuts), fit, check_fit)
    before = len(issued)
    if trim:
        issued = [r for r in issued if lo <= r['issue_ms'] <= hi]
    flags = {}
    counts = Counter(trimmed=before-len(issued))
    for j, r in enumerate(issued):
        a, b, t = r['a'], r['b'], r['issue_ms']
        flag = prefix(r, records, offsets, marks, j == 0)
        ok = separate(histories[a], histories[b], t)
        flags[r['key']] = flag, ok
        counts.update(['issued', flag])
        counts['missingY'] += int(r['y'] is None)
        counts['P'] += int(flag == 'use' and ok is True)
        counts['missingP'] += int(flag == 'use' and ok is None)
    ev = [z for z in ev if z['key'] in flags]
    assert len(ev) == counts['issued']-counts['missingY']
    for z in ev:
        flag, ok = flags[z['key']]
        z['G'] = flag == 'use'
        z['distinct'] = ok is True
        z['P'] = z['G'] and ok is True
        for model in ('G', 'P'):
            src = 'F' if z[model] else 'C'
            z['p'][model] = z['p'][src]
            z['losses'][model] = z['losses'][src]
    return op, counts, ev


def summary(label, ev):
    if not ev:
        print(label, 'empty')
        return {}
    bydate = defaultdict(lambda: defaultdict(list))
    for z in ev:
        a, b = z['row']['a'], z['b']
        bydate[b[:-1]][(a, b)].append(z)

    def loss(m):
        return mean(mean(mean(z['losses'][m] for z in seq) for seq in day.values())
                    for day in bydate.values())

    def changes(m):
        return (sum(z[m] for z in ev), sum(z['p'][m] != z['p']['C'] for z in ev),
                sum((z['p']['C'] >= .5) != (z['p'][m] >= .5) for z in ev))
    metrics = {m: loss(m) for m in (*ref.MODELS, 'G', 'P')}
    metrics['gain'] = metrics['C']-metrics['P']
    print(label, 'dates/dirs/n/R', len(bydate), sum(map(len, bydate.values())),
          len(ev), sum(z['sound'] == 'restart' for z in ev), 'G/P', *changes('G'), *changes('P'),
          ' '.join(f'{k}={v:.8f}' for k, v in metrics.items()))
    return dict(metrics, dates=len(bydate), flip=changes('P')[-1])


def flow(label, counts):
    print(label, 'trim/issued/noY/pause/shared/unstable/both/G/noDepth/P',
          *(counts[k] for k in ('trimmed', 'issued', 'missingY', 'pause', 'shared',
                                'unstable', 'both', 'use', 'missingP', 'P')))


def report_open(label, counts):
    print(label, 'n/no5/near/shared/unshared/nearU/noDepthU/passU',
          *(counts[k] for k in ('starts', 'no5', 'near', 'shared', 'unshared',
                                'near_unshared', 'missing', 'pass')))


def retention(counts, n):
    return counts['use'] >= n and 4*counts['P'] >= 3*counts['use']


def trial(data, parent, records, method):
    nominal, primary, control = {}, {}, []
    print('DETECTOR', method)
    for group, pair in PAIR.items():
        modes = dict(CLOCKS)
        modes['all' if group == '248' else 'parent'] = (0, 0)
        for name, shift in modes.items():
            label = group+' '+name
            op, counts, ev = panel(group, pair, parent if name == 'parent' else data,
                                   records, shift, censor=name != 'all')
            opened = sum(op.values(), Counter())
            report_open(label, opened)
            flow(label, counts)
            scores = summary(label, ev)
            if group == '248':
                control.append((opened, counts))
            if name == 'native':
                nominal[group] = opened
                primary[group] = counts, scores
                for a in pair:
                    report_open('from '+a, op[a])
                    summary('from '+a, [z for z in ev if z['row']['a'] == a])
    cases, total = [], Counter()
    for g, pair in PAIRS.items():
        _, counts, ev = panel(g, pair, data, records, trim=False)
        cases.extend(ev)
        total.update(counts)
    flow('Dominica', total)
    main = summary('Dominica', cases)
    stress = []
    for day in sorted({k[:-1] for k in OFF}):
        summary(day, [z for z in cases if z['b'][:-1] == day])
        stress.append(summary('drop '+day, [z for z in cases if z['b'][:-1] != day]))
    bad = {'sw14_119b', 'sw15_078c'}
    stress.append(summary('omit suspect',
                          [z for z in cases if bad.isdisjoint([z['row']['a'], z['b']])]))
    trimmed = []
    stats = Counter()
    for g, pair in PAIRS.items():
        _, counts, ev = panel(g, pair, data, records)
        trimmed.extend(ev)
        stats.update(counts)
    flow('list trim', stats)
    stress.append(summary('list trim', trimmed))
    assert len(cases) == (57 if method == 'learned' else 56)
    assert round(main['G'], 8) == (.13509047 if method == 'learned' else .13059479)

    def available(c):
        return c['unshared']-c['missing']
    one, two = nominal['248'], nominal['241']
    broad = (min(available(one), available(two)) >= 20 and
             all(not op['pass'] for op, _ in control) and 4*two['pass'] >= 3*available(two))
    screen = (primary['248'][0]['use'] >= 5 and all(not c['P'] for _, c in control) and
              retention(primary['241'][0], 5) and retention(total, 10))
    forecast = (main['dates'] == 4 and main['gain'] >= .005 and main['flip'] >= 5 and
                all(main['P'] < main[m] for m in ('H', 'U', 'mirror', 'persistence')) and
                main['P'] <= min(main['G'], main['F']) and primary['241'][1].get('gain', 0) > 0
                and all(s.get('gain', 0) > 0 for s in stress))
    print('meets opening, issued, forecast criteria', broad, screen, forecast)


def main(folder):
    assert __debug__
    depth, cut, fit, check = norway(folder/'Supplementary_data.Rdata')
    source, _ = ref.load_sources(folder/'Supplementary_data.Rdata')
    rc = labels()
    raw, lists = load(folder, rc)
    clicks = {k: np.asarray(ts, dtype=np.int64) for k, ts in lists.items()}
    earlier = sorted(k for k in rc.keys() & clicks.keys() if int(k[2:4]) <= 16)
    model = train(earlier, rc, clicks)
    for k in OFF:
        depth[k] = [ref.DepthRow(OFF[k]+100*j, OFF[k]+100*j, float(raw[k][j]), j, True)
                    for j in range(0, len(raw[k]), 600)]
        cut[k] = []
    data = depth, cut, fit, check
    parent = depth, source[2], fit, check
    for method, detector in [('rigid', None), ('learned', model)]:
        records = {k: Record(clicks[k], max(int(clicks[k][-1]), depth[k][-1].available-off)+21000,
                             detector) for k, off in {**OFF, **NOR}.items()}
        trial(data, parent, records, method)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
