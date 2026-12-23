"""Check the #517 signal screen on other files. See background-transfer-plan.md."""
import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd


def files(folder):
    paths = defaultdict(dict)
    for manifest in ('inputs.sha256', 'may-audio.sha256'):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            digest, rel = line.split()
            if not rel.startswith(('S04/sw140b_', 'S04/sw143a_')):
                continue
            path = folder / Path(rel).name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(path.name)
            paths[path.stem][path.suffix] = path
    if len(paths) != 23:
        raise ValueError('wrong inventory')
    return paths


def stamps(path):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    return sorted((round(v*60_000), i+1, j)
                  for i in range(1, sheet.nrows)
                  for j, v in enumerate(sheet.row_values(i)[4:], 1)
                  if isinstance(v, (float, int)))


@dataclass
class Target:
    clip: str
    row: int
    click: int
    t: int
    digest: bytes
    passes: bool
    other: tuple | None
    results: np.ndarray | None

    @property
    def date(self):
        return self.clip[2:5]


def passes(peak, sd):
    return (sd > 0) & (peak >= 3*sd)


def omit(z, peak):
    """All 780 contiguous deletions. Each SD uses the 779 retained samples."""
    def remaining(x):
        s = np.r_[0., x.cumsum()]
        return (s[-1]-(s[121:]-s[:-121]))/779
    variance = remaining(z*z) - remaining(z)**2
    return passes(peak, np.sqrt(np.maximum(0., variance)))


def read(folder):
    candidates = []
    counts = defaultdict(Counter)
    for clip, pair in sorted(files(folder).items()):
        x, fs = sf.read(pair['.flac'])
        if fs != 60_000 or x.ndim != 1:
            raise ValueError(clip)
        times = stamps(pair['.xls'])
        c = counts[clip]
        c['marks'] = len(times)
        for i, (t, row, click) in enumerate(times):
            if t < 1200 or t+300 > len(x):
                c['edge'] += 1
                continue
            if ((i and t-times[i-1][0] <= 120)
                    or (i+1 < len(times) and times[i+1][0]-t <= 120)):
                c['near'] += 1
                continue
            y = x[t-120:t+121]
            peak = abs(y-y.mean()).max()
            z = x[t-1200:t-300]
            valid = bool(passes(peak, z.std()))
            neighbors = [(u-(t-1200), r, k) for u, r, k in times if t-1200 <= u < t-300]
            other, results = None, None
            if len(neighbors) == 1:
                j, r, k = neighbors[0]
                if r != row and 60 <= j < 840:
                    other, results = (j-60, r, k), omit(z, peak)
            key = hashlib.sha256(x[t-1200:t+300].tobytes()).digest()
            candidates.append(Target(clip, row, click, t, key, valid, other, results))
    multiplicity = Counter(a.digest for a in candidates)
    exposed = defaultdict(list)
    for a in candidates:
        c = counts[a.clip]
        if multiplicity[a.digest] > 1:
            c['reused'] += 1
            continue
        c['eligible'] += 1
        c['pass' if a.passes else 'fail'] += 1
        if a.other:
            c['exposed'] += 1
            exposed[a.date].append(a)
    for key, counts_here in counts.items():
        print('flow', key, dict(counts_here))
    for date in sorted({k[2:5] for k in counts}):
        print('date flow', date, dict(sum((c for k, c in counts.items() if k[2:5] == date), Counter())))
    return counts, exposed


def compare(label, group, shift=0, details=False):
    n = misses = rescue = lost = possible = controls = 0
    clips = set()
    for a in group:
        j, r, k = a.other
        if not 0 <= j+shift < 780:
            continue
        n += 1
        clips.add(a.clip)
        after = bool(a.results[j+shift])
        if not a.passes:
            misses += 1
            rescue += after
            possible += bool(a.results.any())
            controls += int(a.results.sum())
        elif not after:
            lost += 1
        if details and (not a.passes or not after):
            print('row/click', a.clip, a.row, a.click, 'other', r, k,
                  'pass before/after', a.passes, after, 'control passes', int(a.results.sum()))
    gap = (780*rescue-controls)/(780*n) if n else None
    status = 'insufficient' if n < 10 or len(clips) < 2 else (
        'pass' if gap >= .10 and rescue > lost else 'fail')
    print(label, 'n, clips, missed, rescued, lost, possible, control hits/total, gain, status',
          n, len(clips), misses, rescue, lost, possible, controls, 780*n, gap, status)


def main(folder):
    flows, exposed = read(folder)
    for date in sorted({key[2:5] for key in flows}):
        group = exposed[date]
        compare(date, group, details=True)
        for clip in sorted({a.clip for a in group}):
            compare(clip, [a for a in group if a.clip == clip])
            compare('omit '+clip, [a for a in group if a.clip != clip])
        overlap = {i for j, k in combinations(range(len(group)), 2)
                   if group[j].clip == group[k].clip and abs(group[j].t-group[k].t) < 1500
                   for i in (j, k)}
        compare('no overlap', [a for i, a in enumerate(group) if i not in overlap])
        for shift in (-12, 12):
            compare(f'shift {shift}', group, shift)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('S04', type=Path)
    main(parser.parse_args().S04)
