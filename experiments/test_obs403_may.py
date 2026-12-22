"""Boundary tests and direct source locators for the #890 S04 observation."""
import sys
from pathlib import Path
from decimal import Decimal as D

sys.path.insert(0, str(Path(__file__).resolve().parent))
import obs403_may as audit


def test_edges():
    assert audit.starts([D(0),D('.0003'),D('.0004')]) == [D('.00015'),D('.0004')]
    assert audit.coverage([(1,3),(3,5)],1,4)
    assert not audit.coverage([(1,3),(3,5)],1,5)
    assert not audit.coverage([(1,2),(3,5)],1,4)
    meta = dict(stem='test',duration_s=D(40),n_codas=2)
    first = dict(t0_s=D(0),truth_starts_s=[D('0.2'),D('1.2')],
                 pred_starts_s=[D('.245')])
    second = dict(t0_s=D('2.5'),truth_starts_s=[],pred_starts_s=[D('.7')])
    def anchor():
        return next(audit.targets(meta,[first,second]))
    assert anchor()['cue'] and anchor()['predicted'] and not anchor()['proxy']
    second['pred_starts_s'] = [D('.7001')]
    assert anchor()['strict'] and anchor()['full']
    meta['duration_s'] = D('3.2')
    assert anchor()['file_end'] and not anchor()['full']


def integer_check(meta, crops, decimal_rows):
    """Rebuild eight flags from the pinned crops in integer microseconds."""
    from bisect import bisect_left, bisect_right

    def us(seconds):
        value = seconds * 1_000_000
        assert value == int(value)
        return int(value)

    def times(key):
        return sorted(us(w['t0_s']) + us(d) for w in crops for d in w[key])

    raw = times('truth_starts_s')
    ref = []
    i = 0
    while i < len(raw):
        j = bisect_right(raw, raw[i] + 300)
        total = raw[i] + raw[j-1]
        assert total % 2 == 0
        ref.append(total // 2)
        i = j
    assert len(ref) == meta['n_codas'] == len(decimal_rows)

    hits = times('pred_starts_s')
    starts = [us(w['t0_s']) for w in crops]
    ends = [s + 3_000_000 for s in starts]
    flags = ('cue', 'reference', 'predicted', 'proxy', 'file_end', 'full',
             'contradicted', 'strict')

    def count(series, left, right):
        return bisect_right(series, right) - bisect_right(series, left)

    def matched(t):
        return bisect_right(hits, t+45_000) > bisect_left(hits, t-45_000)

    for t, row in zip(ref, decimal_rows, strict=True):
        assert us(row['t']) == t and meta['stem'] == row['stem']
        left, right = t + 45_000, t + 3_000_000
        cue = matched(t)
        actual = bool(count(ref, left, right))
        found = bool(count(hits, left, right))
        later = bool(count(hits, right, right + 30_000_000))
        proxy = later and not found
        ended = us(meta['duration_s']) <= right
        # Coverage can drop only at a right edge of a half-open crop.
        probes = [left, right] + [e for e in ends if left < e < right]
        full = not ended and all(any(s <= q < e for s, e in zip(starts, ends))
                                 for q in probes)
        strict = proxy and any(left + 45_000 < r < right - 45_000 and
                               not matched(r) for r in ref)
        result = (cue, actual, found, proxy, ended, full, proxy and actual, strict)
        assert tuple(row[k] for k in flags) == result, (meta['stem'], t)


def check_clicks(manifest, windows, rows):
    """Check every reported onset and both crop offsets in integer microseconds."""
    by_id = {w['win_id']: w for w in windows}
    groups = {w['stem']: [] for w in windows}
    for w in windows:
        groups[w['stem']].append(w)
    seen = {}
    for stem, anchor, start, crop, nearest, match, pred, ref in audit.click_views(manifest, groups, rows):
        def us(t):
            assert t * 1000000 == int(t * 1000000)
            return int(t * 1000000)
        w = by_id[crop]
        def absolute(key):
            return sorted(us(w['t0_s']) + us(x) for x in w[key])
        t = us(start)
        assert t in absolute('truth_starts_s') and t in absolute('truth_clicks_s')
        clicks = absolute('pred_clicks_s')
        delta = min(clicks, key=lambda x: abs(x - t)) - t
        assert t + delta == us(nearest) and match == (abs(delta) <= 15000)
        assert [1000 * x for x in pred] == [p - t for p in clicks]
        assert [1000 * x for x in ref] == [p - t for p in absolute('truth_clicks_s')]
        if not match:
            later = [x for x in clicks if x > t]
            marks = [x for x in absolute('truth_clicks_s') if x > t]
            assert len(later) == len(marks) == 4
            assert max(abs(x - y) for x, y in zip(later, marks)) <= 2100
        seen.setdefault((stem, us(anchor), t), []).append(delta)
    assert [seen[k] for k in sorted(seen)] == [
        [-400, -100], [-39200, -39400], [0, 100],
        [-400, -500], [700, 700], [-100, 0]]
    print('Verified six May 23 starts in twelve crop views')


def check(folder):
    data = audit.checked(folder,audit.PRIMARY)
    source = {x['win_id']:x for x in data}
    pair = [source['sw143a_Coda_3_c0'+k+'_r0'] for k in ('08','09')]
    t = D('47.1432')
    s = D('47.4914')
    assert all(s-w['t0_s'] in w['truth_starts_s'] for w in pair)
    assert t-pair[0]['t0_s'] in pair[0]['truth_starts_s']
    a,b = [x['t0_s'] for x in pair]
    assert a < t < b < a+3 and b+3 > t+3
    times = [x['t0_s']+v for x in data if x['stem']=='sw143a_Coda_3'
             for v in x['pred_starts_s']]
    assert D('47.1434') in times
    assert min(v for v in times if v > t+D('.045')) == D('52.6398')
    assert t+D('.090') < s < t+3-D('.045')
    for name,expected in [(audit.PRIMARY,(145,87,6,34,8,1)),(audit.CONTROL,(63,38,6,8,2,0))]:
        windows = audit.checked(folder,name)
        total = 0
        stats = audit.checked(folder,audit.MANIFEST)['s04_files']
        rows = []
        for m in stats:
            group = [w for w in windows if w['stem']==m['stem']]
            if group:
                source_rows = list(audit.targets(m, group))
                integer_check(m, group, source_rows)
                total += len(source_rows)
                rows.extend(r for r in source_rows if r['cue'])
        assert total == (172 if name == audit.PRIMARY else 88)
        print('Eight source indicators agreed on', total, 'anchors in', name)
        full = [r for r in rows if r['full']]
        totals = (len(rows),sum(x['proxy'] for x in rows),sum(x['contradicted'] for x in rows),
                  len(full),sum(x['proxy'] for x in full),sum(x['strict'] for x in full))
        assert totals == expected
        if name == audit.PRIMARY:
            check_clicks(audit.checked(folder, audit.MANIFEST), windows, rows)
            assert sum(x['reference'] for x in full)==sum(x['predicted'] for x in full)==26
            assert [(x['stem'],x['t']) for x in full if x['reference']!=x['predicted']] == [
                ('sw143a_Coda_3',t),('sw143a_Coda_7',D('139.78525'))]


if __name__=='__main__':
    if len(sys.argv)!=2 or not __debug__:
        raise SystemExit('python3 -I experiments/test_obs403_may.py INPUT')
    test_edges()
    check(Path(sys.argv[1]))
    print('Boundary, source-locator and both date checks passed')
