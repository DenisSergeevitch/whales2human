"""Summarize strict timing scores and acoustic checks by recording date."""
from ast import literal_eval
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np

from .late_clicks import day
from .late_audio import CC_USED


def summarize(root, sample):
    totals, count = defaultdict(Counter), Counter()
    bounds = {}
    for line in (root/(sample+'.log')).read_text().splitlines():
        p = line.split()
        if p[:2] == ['date', '1']:
            bounds[int(p[2])] = [float(x) for x in p[-2:]]
        if p[0] == 'audio':
            q = totals[day(p[1])]
            q.update(files=1, peaks=int(p[4]), stereo=int(p[5]))
        elif p[:2] == ['file', '1']:
            stats = literal_eval(line.split(' ', 3)[-1])
            totals[day(p[2])].update(stats)
            count.update(stats)
            if stats.get('scored'):
                count['files with scores'] += 1
        elif p[:2] == ['trial', '1'] and p[3] == 'scored':
            totals[day(p[2])]['warnings'] += int(p[4])
    print(sample, dict(count))
    for date, data in sorted(totals.items()):
        print('coverage', date, *[data[k] for k in ('files', 'peaks', 'stereo', 'regular',
            'edge', 'returned', 'no A', 'moving', 'underway', 'missing', 'competing',
            'polarity', 'scored', 'warnings')])
    rows = []
    raw = Counter()
    for line in (root/(sample+'-audit.log')).read_text().splitlines():
        p = line.split()
        if p[0] == 'clock':
            raw.update(clocks=1, fit_total=int(p[3]), fit=int(p[4]), test=int(p[5]),
                       literal=int(p[6]), aligned=int(p[7]), best_decoy=max(map(int, p[8:])))
        elif p[0] == 'lag':
            raw.update(distinct=int(p[2]), confirmed=int(p[3]))
        elif p[0] == 'audit':
            rows.append(p)
    assert raw['clocks'] == sum(x['files'] for x in totals.values())
    print('acoustic', dict(raw))
    assert len(rows) == count['scored']
    if not rows:
        return
    # #279 included 12 November on a different drift in the pilot.
    used = {day(f) for f in CC_USED} | {20181011, 20181019, 20181112}
    supported = {t for t, r in totals.items() if 10 <= r['warnings'] <= r['scored']-10}
    if supported:
        print('supported dates, bounds from printed endpoints', sorted(supported),
              np.round(np.mean([bounds[d] for d in sorted(supported)], axis=0), 4))
    print('events pooled', np.mean([[float(p[i]) for i in [13, 14, 15, 16]]
                                     for p in rows], axis=0).round(6))
    tested = {
        'all': lambda p: True,
        'supported': lambda p: day(p[1]) in supported,
        'native': lambda p: int(p[4]),
        'strong': lambda p: int(p[5]),
        'cue': lambda p: int(p[6]),
        'return': lambda p: int(p[7]),
        'both': lambda p: p[6:8] == ['1', '1'],
        'nine': lambda p: int(p[8]),
        'rival': lambda p: int(p[9]) > 0,
    }
    if sample == 'cces':
        tested['steep'] = lambda p: int(p[17])
        tested['steep native both'] = lambda p: all(int(p[k]) for k in (4, 6, 7, 17))
        tested['other dates on drifts 4 and 17'] = lambda p: day(p[1]) not in {day(f) for f in CC_USED}
        tested['other dates'] = lambda p: day(p[1]) not in used
    for label, yes in tested.items():
        subset = [p for p in rows if yes(p)]
        ds = sorted({day(p[1]) for p in subset})
        scores = []
        for d in ds:
            # Last, own, shared, adjustment, saved ms and rival limits
            scores.append(np.mean([[float(p[i]) for i in [13, 14, 15, 16, 10, 11, 12]]
                                   for p in subset if day(p[1]) == d], axis=0))
        print(label, len(subset), len(ds), sum(int(p[3]) for p in subset),
              np.round(np.mean(scores, axis=0), 5) if scores else '-')
    wins = [float(p[10]) for p in rows if int(p[3])]
    print('wins losses ties', sum(g > 0 for g in wins), sum(g < 0 for g in wins), wins.count(0))
    for w in (-1, 1):
        p = next((p for p in rows if float(p[10])*w > 0 and p[4] == '1' and p[9] == '0'), None)
        if p:
            print('example', p[1], p[2], *p[15:17])


if __name__ == '__main__':
    for s in sys.argv[2:]:
        summarize(Path(sys.argv[1]), s)
