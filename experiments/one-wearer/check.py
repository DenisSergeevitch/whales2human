"""Recount with a separate guard implementation. See CHECK.md for secondary comparisons."""
from collections import Counter
from itertools import chain
from math import fsum
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from score import qr, ref, Record, labels, load, train, PAIR, PAIRS, OFF, NOR, norway
import numpy as np


def blocks(ts):
    windows = np.lib.stride_tricks.sliding_window_view(ts, 5)
    gaps = np.diff(windows)
    return windows[((gaps >= 200) & (gaps <= 2000)).all(axis=1)]


def local(windows, start, radius):
    lo, hi = np.searchsorted(windows[:, 0], [start-radius, start+radius+1])
    return windows[lo:hi]


def evidence(all_blocks, a, b, start):
    # Return signed lag of the b-suffix list relative to the a-suffix list.
    x = local(all_blocks[a], start, 2000)
    y = local(all_blocks[b], start, 8000)
    if not len(x) or not len(y):
        return len(x), np.empty(0, dtype=np.int64)
    close = np.abs(np.diff(x)[:, None]-np.diff(y)[None, :]).max(axis=2) <= 1
    i, j = np.nonzero(close)
    lag = (y[j, 0]-x[i, 0])*(1 if b.endswith('b') else -1)
    return len(x), lag[abs(lag) <= 6000]


def envelope(label, lags):
    # For |lag + delta| <= 3 s each witness admits a closed shift interval.
    # OR witnesses for each opening before checking if any flag changed.
    grid = np.arange(-3000, 3001)
    masks = []
    for lag in lags:
        changes = np.zeros(6002, dtype=int)
        for offset in lag:
            changes[max(0, -offset)] += 1
            changes[min(6000, 6000-offset)+1] -= 1
        masks.append(changes.cumsum()[:-1] > 0)
    table = np.array(masks)
    changes = np.flatnonzero((table != table[:, 3000, None]).any(axis=0))
    left = max([0]+[int(i+1) for i in changes if i < 3000])
    right = min([6000]+[int(i-1) for i in changes if i > 3000])
    for i in {0, 6000, left, right, max(0, left-1), min(6000, right+1)}:
        direct = [np.any(abs(lag+grid[i]) <= 3000) for lag in lags]
        assert direct == table[:, i].tolist()
    print(label, 'fixed openings', len(lags), 'same flags ms', grid[left], grid[right],
          'matches -3/left/0/right/+3', *table[:, [0, left, 3000, right, 6000]].sum(axis=0))


def pressure(rows, t):
    ts = np.array([t-300000, t-240000, t-180000])
    values = []
    for r in rows.values():
        valid = [(time, z if ok else np.nan) for _, time, z, _, ok in r if time <= t-80000]
        if not valid:
            return None
        times, z = np.array(valid).T
        assert np.all(np.diff(times) <= 60001)
        values.append(np.interp(ts, times, z, left=np.nan, right=np.nan))
    if not np.isfinite(values).all():
        return None
    return bool(np.median(np.abs(values[0]-values[1])) >= 20)


def readout(lines, label, fields):
    prefix = label+' '+fields+' '
    single, = (l[len(prefix):] for l in lines if l.startswith(prefix))
    return single.split()


def group_check(records, name, pair, inputs, delta, move, uncensored, trim, opening):
    rows, cuts, fit = inputs
    a, b = pair
    shift = {a: 0, b: delta}
    clock = OFF if a in OFF else NOR
    stamps = {k: records[k].ts+clock[k]+shift[k] for k in pair}
    quint = {k: blocks(v) for k, v in stamps.items()}
    rc, depth, cut = {}, {}, {}
    for k in pair:
        start = clock[k]+shift[k]
        rc[k] = [(int(x+start), int(y+start), i) for i, (x, y) in enumerate(records[k].spans)]
        dx = shift[k] if move else 0
        depth[k] = [(t+dx, t+dx, z, j, ok) for t, z, j, ok in rows[k]]
        cut[k] = [] if uncensored else [c+dx for c in cuts[k]]
    left = max(v[0] for v in stamps.values())+180000
    right = min(v[-1] for v in stamps.values())
    counts, lags = np.zeros(8, dtype=int), []
    if opening:
        start = max(left, max(v[0][0] for v in depth.values())+180000)
        end = min(right, min(v[-1][0] for v in depth.values()),
                  min((c-20000 for c in chain(*cut.values())), default=right))
        def events(seq):
            return [r[0] for p, r in zip(seq, seq[1:]) if 20000 <= r[0]-p[1] <= 120000]
        for x, y in (pair, pair[::-1]):
            other = events(rc[y])
            for s in events(rc[x]):
                if not start <= s <= end-20000:
                    continue
                n, lag = evidence(quint, x, y, s)
                lags.append(lag)
                seen = bool(np.any(abs(lag) <= 3000))
                near = any(abs(v-s) <= 3000 for v in other)
                distant = pressure(depth, s+20000)
                counts += np.array([1, n == 0, near, seen, not seen, near and not seen,
                                    not seen and distant is None, not seen and distant is True])

    issued, _, _, _ = qr.scan_collect_group((rc, depth, cut), name, pair, 0, True)
    tally = np.zeros(10, dtype=int)
    flags = {}
    keep = []
    for r in issued:
        t, y = r['issue_ms'], r['b']
        if trim and not left <= t <= right:
            tally[0] += 1
            continue
        x = a if y == b else b
        q = t-80000
        flag, prior, nxt = qr.scan_cue(rc[x], q)
        assert flag == r['sound']
        use = seen = unstable = False
        kind = 'pause'
        if nxt:
            _, lag = evidence(quint, x, y, nxt[0])
            seen = bool(np.any(abs(lag) <= 3000))
            unstable = any(qr.scan_cue(rc[x], q+off) != (flag, prior, nxt) for off in (-1000, 1000))
            use = not (seen or unstable)
        ok = pressure(depth, t)
        tally += np.array([0, 1, r['y'] is None, nxt is None,
                           seen and not unstable, unstable and not seen, seen and unstable,
                           use, use and ok is None, use and ok is True])
        if r['y'] is not None:
            keep.append(r)
            flags[r['key']] = use, use and ok is True, (nxt[0] if use else None), (bool(len(lag)) if use else False)
    scores = qr.eval_with_qr(keep, fit) if keep else []
    for z in scores:
        g, p, onset, wider = flags[z['key']]
        z.update(G=g, P=p, start=onset, wider=wider)
        for rule in ('G', 'P'):
            z['losses'][rule] = z['losses']['F' if z[rule] else 'C']
            prob = z['p']['C']
            if z[rule]:
                prob = qr.odds_shift(prob, ref.sign(z['row']['h'][1]))
            z['losses'][rule+'B'] = (prob-z['y'])**2
    return counts, lags, tally, scores


def verify(lines, label, scores, tally=None, detail=False):
    if tally is not None:
        vals = readout(lines, label, 'trim/issued/noY/pause/shared/unstable/both/G/noDepth/P')
        assert list(map(int, vals)) == tally.tolist()
    vals = readout(lines, label, 'dates/dirs/n/R')
    sides = Counter(z['key'][:2] for z in scores)
    dates = Counter(b[:-1] for g, b in sides)
    assert list(map(int, vals[:4])) == [len(dates), len(sides), len(scores),
                                       sum(z['sound'] == 'restart' for z in scores)]

    def metric(m):
        return fsum(z['losses'][m]/(len(dates)*dates[z['b'][:-1]]*sides[z['key'][:2]]) for z in scores)
    for entry in vals[11:]:
        key, value = entry.split('=')
        exact = metric('C')-metric('P') if key == 'gain' else metric(key)
        assert abs(float(value)-exact) < 5.01e-9, (label, key, value, exact)
    for i, rule in enumerate(('G', 'P')):
        active = [z for z in scores if z[rule]]
        changes = sum(z['direction'] != 0 for z in active)
        flips = sum((z['p']['F'] >= .5) != (z['p']['C'] >= .5) for z in active)
        assert [len(active), changes, flips] == list(map(int, vals[5+3*i:8+3*i]))
        if detail:
            disagree = sum(z['direction'] != ref.sign(z['row']['h'][1]) for z in active)
            print(label, rule, 'updates/opposing or flat differences', len(active), disagree,
                  'gain A/B', *(f"{metric('C')-metric(m):+.8f}" for m in (rule, rule+'B')))
            if label != 'Dominica' and rule == 'G':
                both = sum(any(w['b'] != z['b'] and abs(w['start']-z['start']) <= 3000
                               for w in active) for z in active)
                print(label, 'opposite updates within 3s, shared at 6s', both,
                      sum(z['wider'] for z in active))


def main(folder):
    assert __debug__
    depth, cut, _, fit = norway(folder/'Supplementary_data.Rdata')
    source, _ = ref.load_sources(folder/'Supplementary_data.Rdata')
    rows = {k: [(r.available, r.metres, r.locator, r.exposure_known) for r in v]
            for k, v in depth.items()}
    rc = labels()
    raw, lists = load(folder, rc)
    for k in OFF:
        rows[k] = [(OFF[k]+100*i, float(d), i, True)
                   for i, d in enumerate(raw[k]) if i % 600 == 0]
        cut[k] = []
    clicks = {k: np.asarray(ts, dtype=np.int64) for k, ts in lists.items()}
    earlier = sorted(k for k in rc if k in clicks and k[:4] <= 'sw16')
    model = train(earlier, rc, clicks)
    data = rows, cut, fit
    text = (HERE/'results.txt').read_text()
    for method, detector in [('rigid', None), ('learned', model)]:
        lines = text.split('DETECTOR '+method)[1].split('DETECTOR')[0].splitlines()
        records = {k: Record(clicks[k], max(int(clicks[k][-1]), rows[k][-1][0]-offset)+21000,
                             detector) for k, offset in {**OFF, **NOR}.items()}
        print(method)
        for group, pair in PAIR.items():
            for mode in ('native', 'list-3', 'list+3', 'both-3', 'both+3',
                         'all' if group == '248' else 'parent'):
                inputs = (rows, source[2], fit) if mode == 'parent' else data
                dx = int(mode[-2:])*1000 if mode.endswith('3') else 0
                counts, lags, tally, ev = group_check(records, group, pair, inputs, dx,
                                                     mode.startswith('both'), mode == 'all', True, True)
                label = group+' '+mode
                fields = readout(lines, label, 'n/no5/near/shared/unshared/nearU/noDepthU/passU')
                assert list(map(int, fields)) == counts.tolist()
                detail = mode in ('native', 'all')
                verify(lines, label, ev, tally, detail)
                if detail:
                    envelope(label, lags)
        for trim in (False, True):
            ev, tally = [], np.zeros(10, dtype=int)
            for name, pair in PAIRS.items():
                _, _, cnt, scores = group_check(records, name, pair, data, 0, False, False, trim, False)
                tally += cnt
                ev.extend(scores)
            verify(lines, 'list trim' if trim else 'Dominica', ev, tally, not trim)
            if trim:
                continue
            for day in sorted({k[:-1] for k in OFF}):
                verify(lines, day, [z for z in ev if z['b'][:-1] == day])
                verify(lines, 'drop '+day, [z for z in ev if z['b'][:-1] != day])
            verify(lines, 'omit suspect', [z for z in ev if '119b' not in z['key'][0]
                                           and '078c' not in z['key'][0]])
    print('24 opening tables, 28 issue flows and 46 scores checked.')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
