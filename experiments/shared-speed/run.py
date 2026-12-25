"""T-2888. Rebuild the parent cases and compare changes on the speed plots."""
import csv
import hashlib
import importlib.util
from pathlib import Path
import sys
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'shared-effort'
spec = importlib.util.spec_from_file_location('effort', PARENT / 'run.py')
effort = importlib.util.module_from_spec(spec)
spec.loader.exec_module(effort)


def paths(page, start, end):
    drawings = page.get_cdrawings()
    grid = [d['rect'] for d in drawings if (c := d.get('color'))
            and min(c) > .86 and max(c) < .88]
    hours = sorted(x for x, y, r, b in grid if 380 < y < 410 and b-y > 120)
    ticks = sorted(y for x, y, r, b in grid if 139 <= y <= 213 and r-x > 240)
    assert len(hours) == 18 and len(ticks) == 4
    tracks = {}
    for idx in range(start, end+1):
        d = drawings[idx]
        assert d['color'] == (0, 0, 1)
        lines = d['items']
        assert all(s[0] == 'l' for s in lines)
        assert all(s[2] == r[1] for s, r in zip(lines, lines[1:]))
        x, y = np.array([lines[0][1]]+[s[2] for s in lines]).T
        time = 39600+(x-hours[0])*61200/(hours[-1]-hours[0])
        assert np.all((np.diff(time) > 0) & (np.diff(time) <= 12))
        tracks[idx] = time, 3*(ticks[-1]-y)/(ticks[-1]-ticks[0])
    return tracks


def average(track, a, b):
    x, y = track
    assert x[0] <= a < b <= x[-1]
    u = np.r_[a, x[(x > a) & (x < b)], b]
    return np.trapezoid(np.interp(u, x, y), u)/(b-a)


def history(track, t, series):
    time, depth = series[:2]
    h = time.searchsorted(t-18, 'right')-1
    assert h >= 1
    v = average(track, t-48, t-18)
    return np.array([v, v-average(track, t-78, t-48), depth[h], depth[h]-depth[h-1]])


def evaluate(track, k, features):
    v, p = features[:2]
    actual = average(track, k, k+60)
    d = actual-v
    return dict(D=d, P=p, gain=abs(d)-abs(actual-max(0, v-.10)))


def analyze(tracks, data, events, runs, marks, paired, offset):
    results = []
    last, block = -np.inf, 0
    for event in events:
        n, b, k = event['run'], 1-event['sender'], event['issue']
        t = marks[b][runs[n-1][0][b]]
        block += int(k-last > 600)
        last = k
        row = dict(clock=offset, run=n, B='ab'[b], block=block, first=event['first'])
        results.append(row)
        s = data[b]
        h = s[0].searchsorted(t-3)-2
        assert h >= 0
        row['fall'] = int(s[2][event['k']] < s[2][h])
        covered = [(i, (x+offset, y)) for i, (x, y) in tracks[b].items()
                   if x[0]+offset <= t-78 and x[-1]+offset >= k+60]
        if not covered:
            row['status'] = 'gap'
            continue
        assert len(covered) == 1
        idx, track = covered[0]
        row['path'] = idx
        x, y = track
        obs = history(track, t, s)
        prefix = (x[x < t], y[x < t])
        assert np.array_equal(obs, history(prefix, t, s))
        for value in (0., 10.):
            altered = np.append(prefix[0], k), np.append(prefix[1], value)
            assert np.array_equal(obs, history(altered, t, s))
        options = []
        for m in range(-20, 21):
            if abs(m) < 4:
                continue
            start, issue = t+60*m, k+60*m
            if x[0] > start-78 or x[-1] < issue+60:
                continue
            blocked = paired[b]
            if blocked.searchsorted(start-78) != blocked.searchsorted(issue+60, 'right'):
                continue
            c = history(track, start, s)
            cost = sum(abs(obs-c)/[.2, .2, 100, 20])
            options.append((cost, abs(m), m))
        row.update(evaluate(track, k, obs))
        if not options:
            row['status'] = 'unmatched'
            continue
        m = min(options)[2]
        c = history(track, t+60*m, s)
        row.update(status='matched', shift=m)
        row.update({'control_'+key: v for key, v in evaluate(track, k+60*m, c).items()})
        row.update(dict(zip(('speed_gap', 'trend_gap', 'depth_gap', 'travel_gap'), abs(obs-c))))
    return results


def summary(rows):
    a = [r for r in rows if r['status'] == 'matched']
    print('clock', rows[0]['clock'], 'matched', len(a), 'excluded',
          [(r['run'], r['status']) for r in rows if r not in a])
    if not a:
        return
    d = np.array([r['D']-r['control_D'] for r in a])
    for arm in ['', 'control_']:
        delta, p, gain = [np.array([r[arm+key] for r in a]) for key in ('D','P','gain')]
        print(arm or 'real', 'mean D P gain MAE adjusted', np.round([
            delta.mean(), p.mean(), gain.mean(), abs(delta).mean(), (abs(delta)-gain).mean()], 6),
            'falls, gain W/T/L', int(sum(delta < 0)), int(sum(gain > 0)),
            int(sum(gain == 0)), int(sum(gain < 0)))
    print('D contrast', d.mean(), 'lower', int(sum(d < 0)), 'net of P',
          d.mean()-np.mean([r['P']-r['control_P'] for r in a]))
    for key, v in [('B','a'), ('B','b'), ('first',1), ('fall',1), ('fall',0)]:
        keep = np.array([r[key] == v for r in a])
        if keep.any():
            u = np.array([r['D'] for r in a])[keep]
            print(key, v, len(u), 'D, contrast, falls', u.mean(), d[keep].mean(), int(sum(u < 0)))
    blocks = {r['block'] for r in a}
    if len(blocks) > 1:
        omit = [d[[r['block'] != b for r in a]].mean() for b in blocks]
        print('blocks', len(blocks), min(omit), max(omit))
    print('median mismatches', np.median([[r[key+'_gap'] for key in
          ('speed','trend','depth','travel')] for r in a], axis=0))


def main(clicks, minutes, appendix):
    with open(appendix, 'rb') as f:
        if not __debug__ or hashlib.file_digest(f, 'sha256').hexdigest() != (
                '2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19'):
            raise ValueError('Check Appendix B and enable assertions')
    x, y, data = effort.read(clicks, minutes)
    for shift in (-120, -60, 60, 120, 0):
        _, matches = effort.templates(x, y+shift)
        runs = effort.groups(x, y+shift, matches)
        print('b shift, matches, trains', shift, len(matches), len(runs))
    events, audit = effort.select(data, x, y, matches, runs)
    print({v: list(audit.values()).count(v) for v in sorted(set(audit.values()))})
    with (PARENT / 'cases.csv').open() as f:
        assert [(e['run'], e['row'], 'ab'[e['sender']]) for e in events] == [
            (int(r['run']), int(r['B_row']), r['A']) for r in csv.DictReader(f)]
    marks = [t+effort.ORIGIN for t in (x, y)]
    paired = [np.unique([t[m[b]+j] for m in matches for j in range(5)])
              for b, t in enumerate(marks)]
    with pymupdf.open(appendix) as doc:
        traces = [paths(doc[181], 165, 195), paths(doc[194], 173, 194)]
    all_rows = []
    for shift in (0, -5, 5):
        rows = analyze(traces, data, events, runs, marks, paired, shift)
        summary(rows)
        all_rows.extend(rows)
    with (HERE/'cases.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in all_rows for k in r),
                           lineterminator='\n')
        w.writeheader()
        for row in all_rows:
            w.writerow({k: round(float(v), 7) if isinstance(v, np.floating) else v
                        for k, v in row.items()})


if __name__ == '__main__':
    main(*sys.argv[1:])
