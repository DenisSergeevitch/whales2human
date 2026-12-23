"""T-1010. Falsify a short-gap proxy and replay the frozen forecasts on two figures."""
import argparse
import csv
import runpy
from collections import defaultdict
from itertools import permutations
from pathlib import Path

import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE / 'buzz_vertical_retreat.py'))
COVER = runpy.run_path(str(HERE / 'buzz_retreat_coverage.py'))
GULF = runpy.run_path(str(HERE / 'gulf_ascent.py'))
Minute = BASE['Minute']
CLICKS = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
PAPER = '01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf'


def gaps(folder, pairs):
    tags = {f'"{COVER["TAGS"][t][:9]}"'.encode(): t for a, b in pairs for t in (a, b)}
    times = defaultdict(list)
    with COVER['checked'](folder / 'clall.txt', CLICKS).open('rb') as f:
        next(f)
        for line in f:
            _, seconds, tag, _ = line.split()
            if tag in tags:
                times[tags[tag]].append(float(seconds))
    print('tags without clicks', sorted(set(tags.values()) - times.keys()))
    print('total entries', sum(map(len, times.values())))
    for tag in sorted(times):
        d = np.diff(times[tag])
        if np.any(~np.isfinite(d)) or np.any(d <= 0):
            raise ValueError(f'Check click order on {tag}')
        for limit in (.05, .1):
            # Each maximal run of qualifying gaps can contribute at most one start.
            edges = np.diff(np.r_[False, d < limit, False].astype(int))
            lengths = np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)
            print(tag, len(d)+1, limit, 'short gaps, runs >=5',
                  (d < limit).sum(), (lengths >= 5).sum())


def forecast(label, tags, train, writer, directions=None):
    cases = []
    for a, b in directions or permutations(tags, 2):
        found, excluded = BASE['select_direction'](label, a, b, tags[a], tags[b])
        if label in ('adult', 'pre', 'full'):
            print(label, a, b, 'cases, B rows, excluded', len(found), len(tags[b]), dict(excluded))
        cases.extend(found)
    if not cases:
        print(label, 'no cases')
        return
    z, q = BASE['fit'](train, cases)
    y = np.array([c.outcome for c in cases])
    m = np.array([c.cue.mark for c in cases])
    updated = z + BASE['CUE_WEIGHT'] * (m-q)
    h, u = (BASE['loss'](y, value).mean() for value in (z, updated))
    print(label, 'cases, unique B times', len(cases),
          len({(c.recipient, c.decision.tick) for c in cases}),
          'marked', int(y @ m), '/', int(m.sum()),
          'blank', int(y @ (1-m)), '/', int((1-m).sum()),
          f'loss {h:.9f} -> {u:.9f} gain {h-u:+.9f}')
    for c, p, r in zip(cases, BASE['sigmoid'](z), BASE['sigmoid'](updated)):
        writer.writerow([label, c.caller, c.recipient, c.decision.tick//10,
                         int(c.cue.mark), c.outcome, p, r])


def adult(folder, train, writer, delta):
    # T-305, Figure 1a,d. The panels have different origins on their tag clocks.
    with pymupdf.open(COVER['checked'](folder / 'calves.pdf', PAPER)) as paper:
        drawings = paper[3].get_drawings()
    circles = [d['rect'] for d in drawings if d['color'] == (0, 0, 0)
               and 265 < d['rect'].y0 < 329 and 7.5 < d['rect'].width < 7.8]
    if len(circles) != 119:
        raise ValueError('Check Figure 1d paths')
    tracks = {t: COVER['track'](folder, t) for t in ('133a', '133b')}
    offsets = {'133a': 0, '133b': delta}
    scale = 21600 / 305.8
    spans = []
    for tag, start, zero, metres in [('133a', 1, 270.185, 400/24.208),
                                     ('133b', 2342, 61.794, 200/26.897)]:
        line, = [d for d in drawings if d['color'] == (0, 0, 0)
                 and abs(d['rect'].y0-zero) < 1 and len(d['items']) > 300]
        x, y = np.array([item[-1] for item in line['items']]).T
        local = start + (x-217.894)*scale
        hz, p = tracks[tag]
        error = abs((y-zero)*metres - p[np.rint(local*hz).astype(int)])
        print(tag, 'panel depth MAE', error.mean())
        if not error.mean() < 2:
            raise ValueError('Check tag to panel calibration')
        spans.append((start+offsets[tag], max(local)+offsets[tag]))
    bounds = max(lo for lo, _ in spans), min(hi for _, hi in spans)
    t, depth = COVER['grid'](tracks, offsets, limits=bounds)
    print('adult-clock span, circles', bounds, len(circles))
    for label, correction in [('adult', .229), ('adult-raw', 0)]:
        x = np.array([(r.x0+r.x1)/2 for r in circles]) + correction
        y = np.array([(r.y0+r.y1)/2 for r in circles]) + correction
        times = 1 + (x-217.894)*scale
        hz, p = tracks['133a']
        diff = abs((y-270.185)*400/24.208 - np.interp(times*hz, np.arange(len(p)), p))
        print(label, 'circle depth MAE', diff.mean())
        marked = set(np.floor(times/60).astype(int)*60)
        tags = {tag: [Minute(int(sec*10), i, value, int(tag == '133a' and sec in marked), True)
                      for i, (sec, value) in enumerate(zip(t, values))]
                for tag, values in depth.items()}
        forecast(label, tags, train, writer, [('133a', '133b')])


def gulf(folder, train, writer):
    for suffix, shift, threshold in [('', 0, 31), ('-early', -1, 31),
                                     ('-late', 1, 31), ('-strict', 0, 36)]:
        traces = GULF['gulf'](folder / 'swss.pdf', offset=shift, threshold=threshold)
        for period in ('pre', 'full'):
            tags = {g.tag: [Minute(int(t*600), int(t), depth, mark, True)
                            for t, depth, mark in zip(g.source, g.depth, g.buzz)
                            if period == 'full' or t <= 736] for g in traces}
            forecast(period + suffix, tags, train, writer)


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('folder', type=Path)
    arg.add_argument('output', type=Path)
    arg.add_argument('--clicks', action='store_true', help='also audit the separate click table')
    args = arg.parse_args()
    train = BASE['select'](BASE['load_tags'](args.folder, False), BASE['EARLY'])
    pairs = {(a, b): d for a, b, d, _ in COVER['clocks'](args.folder)}
    with args.output.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['proxy', 'caller', 'recipient', 'decision_seconds', 'visible',
                         'retreat', 'history_probability', 'updated_probability'])
        adult(args.folder, train, writer, pairs['133a', '133b'])
        gulf(args.folder, train, writer)
    if args.clicks:
        gaps(args.folder, pairs)
