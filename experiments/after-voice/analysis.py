"""Which of the remote matches in #2686 can each group read on its own?"""
from collections import defaultdict
import csv
from datetime import datetime, timezone
from fractions import Fraction
import gzip
from hashlib import sha256
from pathlib import Path
from statistics import median, mean
from typing import NamedTuple

FILE = Path(__file__).resolve().parents[1] / 'who-clicks' / 'voices.csv.gz'
HASH = 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1'


class Train(NamedTuple):
    time: int
    pooled: float
    line: int
    separate: float | None


class End(NamedTuple):
    night: str
    site: str
    line: int
    time: int
    label: float | None
    window: list
    original: bool
    distinct: bool
    readable: bool
    hit: bool
    same: bool


def group_trains():
    assert sha256(FILE.read_bytes()).hexdigest() == HASH
    groups = defaultdict(list)
    with gzip.open(FILE, 'rt') as source:
        for line, r in enumerate(csv.DictReader(source), 2):
            t, site = int(r['time']), r['site']
            evening = datetime.fromtimestamp(t - 20*3600, timezone.utc).date()
            # At 20:00 the time 20 hours earlier is midnight of that evening.
            assert site in ('A', 'B') and t % 60 == 30
            key = (evening.isoformat(), site)
            groups[key]  # keep nights with no qualifying rows
            pooled = float(r['voice'])
            if not (float(r['share']) < .3 and float(r['quality']) >= 2 and pooled > 5.75):
                continue
            local = float(r['voice'+site])
            if not (float(r['quality'+site]) >= 2 and local > 5.75):
                local = None
            groups[key].append(Train(t, pooled, line, local))
    assert line - 1 == 14632 and sum(map(len, groups.values())) == 5270
    for group in groups.values():
        group.sort()
    return groups


def gap(x, y):
    return round(abs(x-y), 6)


def visits(group):
    tracks = []
    for x in group:
        options = []
        for k, track in enumerate(tracks):
            if x.time - track[-1].time <= 2700:
                d = gap(x.pooled, median(v.pooled for v in track[-9:]))
                if d <= .12:
                    options.append((d, k))
        if not options:
            tracks.append([x])
        else:
            track = tracks[min(options)[1]]
            if track[-1].time < x.time:
                track.append(x)
    return [track for track in tracks if len(track) >= 4]


def matched(label, window):
    return len({x.time for x in window if gap(label, x.separate) <= .12}) >= 2


def score(groups):
    total, ends = 0, []
    for (night, site), group in sorted(groups.items()):
        opposite = groups.get((night, 'B' if site == 'A' else 'A'), [])
        for track in visits(group):
            total += 1
            t = track[-1].time
            if 195*60 <= t % 86400 < 20*3600:
                continue
            later = [x for x in opposite if t < x.time <= t + 2700]
            pooled = median(x.pooled for x in track)
            original = [x for x in later if gap(x.pooled, pooled) <= .12]
            local = [x.separate for x in track if x.separate is not None]
            label = median(local) if len(local) >= 4 else None
            window = [x for x in later if x.separate is not None]
            enough = len({x.time for x in window}) >= 2
            hit = label is not None and matched(label, window)
            same = label is not None and matched(label, [x for x in original if x.separate is not None])
            ends.append(End(night, site, track[-1].line, t, label, window,
                            len(original) >= 2, len({x.time for x in original}) >= 2,
                            enough, hit, same))
    assert (total, len(ends), sum(e.original for e in ends)) == (223, 153, 35)
    print('visits, excluded late, eligible', total, total-len(ends), len(ends))
    return ends


def assess(e):
    return e.label is not None and e.readable


def report(ends):
    print('scope N pooled distinct adequate hit same-row')
    panels = [('all', ends)] + [(s, [e for e in ends if e.site == s]) for s in 'AB']
    panels += [(n, [e for e in ends if e.night == n]) for n in sorted({e.night for e in ends})]
    for label, panel in panels:
        print(label, len(panel), sum(e.original for e in panel), sum(e.distinct for e in panel),
              sum(assess(e) for e in panel), sum(e.hit for e in panel), sum(e.same for e in panel))
    print('pooled | separate hit, no hit, abstain (visit, window, both)')
    for original in (True, False):
        panel = [e for e in ends if e.original == original]
        print(original, sum(e.hit for e in panel), sum(assess(e) and not e.hit for e in panel),
              sum(e.label is None and e.readable for e in panel),
              sum(e.label is not None and not e.readable for e in panel),
              sum(e.label is None and not e.readable for e in panel))
    print('pooled or separate hit, visit last row, line numbers include header')
    print('night site line | pooled distinct visit-readable window-readable hit same-row')
    for e in ends:
        if e.original or e.hit:
            print(e.night, e.site, e.line, '|', *map(int, (e.original, e.distinct,
                  e.label is not None, e.readable, e.hit, e.same)))


def control(ends, earlier=False):
    cells = defaultdict(list)
    for e in ends:
        if assess(e):
            cells[e.night, e.site].append(e)
    scores = []
    for cell in cells.values():
        if len(cell) < 2:
            continue
        for e in cell:
            donors = [x for x in cell if x is not e and (not earlier or x.time <= e.time)]
            if donors:
                total = sum(matched(x.label, e.window) for x in donors)
                scores.append((e.night, e.site, Fraction(e.hit), Fraction(total, len(donors))))
    print('control: excluded without alternative', sum(map(len,cells.values()))-len(scores))
    print('actual hits', sum(r[2] for r in scores))
    print('night or site N actual expected difference (per ending)')
    def stats(name, sub):
        if not sub:
            print(name, 0)
            return
        actual, expected = map(mean, list(zip(*sub))[2:])
        print(name, len(sub), *(f'{float(x):.6f}' for x in (actual, expected, actual-expected)))
        return actual, expected
    for site in 'AB':
        stats(site, [x for x in scores if x[1] == site])
    nights = {k: stats(k, [x for x in scores if x[0] == k]) for k in sorted({x[0] for x in scores})}
    if nights:
        a, b = map(mean, zip(*nights.values()))
        print('N, nights, equal-night actual expected difference', len(scores), len(nights),
              *(f'{float(x):.6f}' for x in (a, b, a-b)))
        gains = {k: x-y for k, (x,y) in nights.items()}
        print('positive tied negative', sum(x > 0 for x in gains.values()),
              sum(x == 0 for x in gains.values()), sum(x < 0 for x in gains.values()))
        for name in gains:
            if len(gains) > 1:
                print('omit', name, f'{float(mean(x for k,x in gains.items() if k != name)):.6f}')


if __name__ == '__main__':
    events = score(group_trains())
    report(events)
    control(events)
    print('After scoring: alternative visits must have ended no later than this one.')
    control(events, earlier=True)
