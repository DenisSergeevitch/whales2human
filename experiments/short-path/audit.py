"""T-3757. Run with the directory holding original S04 sheets and FLACs."""
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

MS = 60
TAGS = {"140a": [2, 3, 15, 16], "140b": [11, 12, 13, 14, 25],
        "143a": [1, 2, 3, 4, 5, 6, 7, 9]}


@dataclass
class Row:
    tag: str
    clip: int
    line: int
    role: int
    marks: tuple

    @property
    def key(self):
        return f"{self.tag}/{self.clip}/{self.line}"

    @property
    def start(self):
        return self.marks[0]


def spectrum(x):
    if x is None:
        return None
    band = abs(np.fft.rfft(x * np.hanning(240)))[8:81]
    if band.max() == 0:
        return None
    log = np.log(np.maximum(band, .01 * band.max()))
    return log - log.mean()


def load(root, tag, clip):
    stem = f"sw{tag}_Coda_{clip}"
    for ext, manifest in [('xls', 'inputs'), ('flac', 'may-audio')]:
        path = root / f"{stem}.{ext}"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines = Path(__file__).parents[1].joinpath(manifest + '.sha256').read_text()
        if [digest, 'S04/' + path.name] not in [s.split() for s in lines.splitlines()]:
            raise ValueError(path.name)
    audio, rate = sf.read(path)
    assert rate == 60000 and audio.ndim == 1
    sheet = xlrd.open_workbook(str(path.with_suffix('.xls'))).sheet_by_index(0)
    rows, marks = [], []
    for i in range(1, sheet.nrows):
        cells = sheet.row_values(i)
        times = tuple(sorted(round(x * rate) for x in cells[4:] if x != ''))
        marks.extend(times)
        if cells[1] in (0, 1) and times:
            rows.append(Row(tag, clip, i + 1, int(cells[1]), times))
    marks = np.array(marks)
    faults = Counter()

    def cut(t, pulse):
        x = audio[max(0, t-120):t+120]
        if len(x) != 240 or not np.any(x):
            why = 'edge/zero'
        elif np.max(abs(x)) >= .999:
            why = 'clip'
        elif np.count_nonzero(abs(marks-t) <= 240) > int(pulse):
            why = 'close'
        else:
            return x.copy()
        if pulse:
            faults[why] += 1
        return None

    for r in rows:
        r.pulse = [cut(t, True) for t in r.marks]
        r.spec = [spectrum(x) for x in r.pulse]
        r.noise = [cut(t-600, False) for t in r.marks]
    print(stem, sheet.nrows-1, len(rows), len(marks), dict(faults))
    return rows


def feasible(a, b, error=2, cap=800):
    lag = [y-x for x, y in zip(a, b)]
    if min(lag) < 5*MS or max(lag) > cap*MS:
        return False
    lo, hi = -.0125, .0125
    for i, j in combinations(range(len(b)), 2):
        span, delta = a[j]-a[i], lag[j]-lag[i]
        if span == 0:
            if abs(delta) > 2*MS*error:
                return False
            continue
        lo = max(lo, (delta-2*MS*error)/span)
        hi = min(hi, (delta+2*MS*error)/span)
    return lo <= hi


def screen(a, times, specs):
    counts = Counter()
    best = np.inf
    for idx in combinations(range(len(a.marks)), len(times)):
        source = [a.marks[i] for i in idx]
        for name, e, cap in [('tight', 1, 800), ('wide', 4, 800), ('near', 2, 150)]:
            if feasible(source, times, e, cap):
                counts[name] += 1
        if not feasible(source, times):
            continue
        counts['fit'] += 1
        left = [a.spec[i] for i in idx]
        if any(s is None for s in left + specs):
            continue
        counts['usable'] += 1
        d = np.subtract(specs, left)
        best = min(best, np.sqrt(np.mean((d - d.mean(axis=0))**2)))
    return {k: counts[k] > 0 for k in ('tight', 'near', 'fit', 'wide', 'usable')} | {
        'multiple': counts['fit'] > 1, 'flag': best <= .35, 'best': best}


def issue(rows, role, t):
    """Only onset, role and strictly earlier marks are exposed."""
    past = [(m[0], -line, m, f) for line, f, marks in rows
            if len(m := [x for x in marks if t-1800000 <= x < t]) >= 2
            and min(marks) >= t-1800000]
    past.sort(reverse=True)
    other = [(line, m) for _, line, m, f in past if f != role]
    if not other or other[0][1][0] < t-120000:
        return None
    line, m = other[0]
    own = next((p[1]-p[0] for _, _, p, f in past if f == role), None)
    old = other[1][1] if len(other) > 1 else None
    return -line, m[-1]-m[-2], own, old[-1]-old[-2] if old else None


def audit(rows, totals):
    raw = [(r.line, r.role, r.marks) for r in rows]
    for b in rows:
        t = b.start
        pred = issue(raw, b.role, t)
        masked = [(i, f, [x for x in m if x < t] + [t]) for i, f, m in raw]
        assert pred == issue(masked, b.role, t)
        if pred is None:
            totals['no cue'] += 1
            continue
        line, cue, own, old = pred
        a = next(r for r in rows if r.line == line)
        if len(b.marks) < 2 or not 0 < (gap := b.marks[1]-t) <= 60000:
            totals['no outcome'] += 1
            continue
        totals['no history' if own is None else 'scored'] += 1
        errors = None if own is None else np.abs(np.array(
            [own, cue, (cue+own)/2, (old+own)/2 if old is not None else np.nan]
        ) - gap) / MS
        shared = any(abs(x-y) <= MS for x in a.marks for y in b.marks)
        active = any(r.role == b.role and r.start < t <= r.marks[-1] for r in rows)
        for k in range(2, min(len(b.marks), 3)+1):
            s = screen(a, b.marks[:k], b.spec[:k])
            poor = any(x is None for x in a.spec + b.spec[:k])
            yield dict(a=a, b=b, k=k, short=k == len(b.marks), errors=errors,
                       shared=shared, active=active, poor=poor, **s)


def rms(x):
    return np.sqrt(np.mean(x*x))


def plant(a, donor, k, distorted):
    times, spectra = [], []
    for i in [0, 2, 3][:k]:
        x, noise = donor.pulse[i], a.noise[i]
        if distorted:
            x = -x - .7*np.pad(x[:-18], (18, 0))
        mix = noise + x*(3*rms(noise)/rms(x))
        spectra.append(spectrum(.5*mix/max(abs(mix))))
        times.append(a.marks[i] + 3600 + round(.006*(a.marks[i]-a.start)))
    return screen(a, times, spectra)['flag']


def calibrate(rows):
    eligible = [r for r in rows if len(r.marks) >= 4
                and all(s is not None for s in r.spec[:4])
                and all(r.noise[i] is not None for i in (0, 2, 3))]
    print('targets', len(eligible))
    for local in [True, False]:
        pairs = []
        for a in eligible:
            pool = [d for d in eligible if d.tag == a.tag and d.role == a.role]
            if local:
                choices = [d for d in pool if a.clip == d.clip and abs(a.start-d.start) >= 300000
                           and (a.marks[-1] < d.start or d.marks[-1] < a.start)]
                donor = min(choices, key=lambda d: (abs(a.start-d.start), d.line), default=None)
            else:
                donor = min((d for d in pool if d.clip != a.clip),
                            key=lambda d: (abs(d.clip-a.clip), d.clip, d.line), default=None)
            if donor:
                pairs.append((a, donor))
        print('same clip' if local else 'other clip', len(pairs),
              'distinct donors', len({d.key for _, d in pairs}))
        for k in (2, 3):
            for distorted in [False, True]:
                hits = sum(plant(a, a, k, distorted) for a, _ in pairs)
                false = sum(plant(a, d, k, distorted) for a, d in pairs)
                print(k, 'distorted' if distorted else 'plain', hits, false, '/', len(pairs))


def scores(panel):
    if not panel:
        return '0'
    e = np.stack([r['errors'] for r in panel])
    older = e[~np.isnan(e[:, 3])]
    main = e[:, :3]
    return (len(e), main.mean(axis=0).round(3).tolist(), (main <= 5).sum(axis=0).tolist(),
            len(older), older.mean(axis=0).round(3).tolist() if len(older) else [])


def report(rows, cases):
    print('lengths', sorted(Counter(len(r.marks) for r in rows).items()))
    print('all history/cue/mid, hits, common with older midpoint',
          scores([r for r in cases if r['k'] == 2 and r['errors'] is not None]))
    long = [r for r in cases if len(r['a'].marks) >= 4]
    keys = 'shared active poor tight near fit wide multiple usable flag'.split()
    print('N', *keys)
    for name, panel in [('short', [r for r in long if r['short']]),
                        ('two', [r for r in long if r['k'] == 2]),
                        ('three', [r for r in long if r['k'] == 3])]:
        print(name, len(panel), *[sum(r[key] for r in panel) for key in keys])
        test = [r for r in panel if r['errors'] is not None]
        print('raw', scores(test))
        for mode in ('flag', 'fit', 'strict'):
            test = [r for r in test if not (r['poor'] or r['shared']
                    if mode == 'strict' else r[mode])]
            print('drop', mode, scores(test))
    print('B line, role, A line, prefix, short, screens, RMS, absolute errors ms')
    for r in long:
        b = r['b']
        e = r['errors']
        print(b.key, b.role, r['a'].line, r['k'], int(r['short']),
              ','.join(key for key in keys if r[key]) or '-', round(r['best'], 4),
              '-' if e is None else e.round(3).tolist())


if __name__ == '__main__':
    for day in ('140', '143'):
        print('DAY', day, 'sheet/retained/marks/failed pulses')
        groups = [load(Path(sys.argv[1]), tag, clip) for tag in TAGS
                  if tag.startswith(day) for clip in TAGS[tag]]
        rows = sum(groups, [])
        totals = Counter()
        cases = [r for group in groups for r in audit(group, totals)]
        print(totals)
        report(rows, cases)
        calibrate(rows)
