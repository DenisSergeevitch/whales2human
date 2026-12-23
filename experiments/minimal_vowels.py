"""T02 #1312. Run with an external input directory and output CSV."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spectral_entry as entry
from spectral_change import MS, shapes

S = entry.S
TAGS = list(entry.TAGS)[:7]


@dataclass
class Cue:
    row: int
    tag: str
    rec: str
    name: str
    rhythm: str
    label: str
    agrees: bool
    time: int
    gaps: tuple
    depth: float
    pitch: float
    spectrum: np.ndarray
    history: tuple
    target: str
    isolated: bool


def outcome(calls, i, disputed, conflict):
    now = calls[i].start + sum(calls[i].gaps) + 400*MS
    if i+1 == len(calls) or calls[i+1].start > now+6*S:
        return 'missing'
    b = calls[i+1]
    if b.start <= now:
        return 'underway'
    if not b.valid or disputed(b) or conflict(b, b.start+2*MS, first=True):
        return 'ambiguous'
    return 'wearer' if b.focal else 'other'


def read(root):
    data, disputed = entry.inputs(root)
    meta = entry.table(root, 'codamd.csv')
    auto = entry.table(root, 'codasp.csv')
    timing = entry.table(root, entry.TIMES, 'codaNUM2018')
    spectra, indices = shapes(root)
    cues, total = [], Counter()
    for tag in TAGS:
        sensor = entry.sensors(root, tag)
        count = Counter()
        for (t, rec), calls in sorted(data.items()):
            if t != tag:
                continue
            calls.sort(key=lambda c: (c.start, c.row))
            marks = [(v, c.row) for c in calls for v in accumulate(c.gaps, initial=c.start)]
            count.update(records=1, calls=len(calls), positions=len(marks))

            def conflict(c, cutoff, first=False):
                own = [c.start] if first else list(accumulate(c.gaps, initial=c.start))
                return any(j != c.row and v <= cutoff and any(abs(v-w) <= 2*MS for w in own)
                           for v, j in marks)

            for i, c in enumerate(calls):
                if not c.focal:
                    continue
                count['wearer'] += 1
                m = meta.get(c.code, (0, {}))[1]
                a = auto.get(c.code, (0, {}))[1]
                r = timing[c.code][1]
                k = c.start//(S//10)
                if not c.valid or len(c.gaps) < 3 or disputed(c):
                    count['credit/length'] += 1
                elif conflict(c, c.start+sum(c.gaps)):
                    count['collision'] += 1
                elif (m.get('focal') != 'True' or not m['whale'] or m['whale'] != r['Name']
                      or m['handv'] not in ('a', 'i') or not m['codatype']
                      or 'NOISE' in m['codatype'] or abs(entry.ns(m['Duration'])-sum(c.gaps)) > MS):
                    count['metadata'] += 1
                elif c.code not in spectra or sorted(indices[c.code]) != list(range(1, len(c.gaps)+2)):
                    count['spectra'] += 1
                elif not 0 <= k < len(sensor) or not np.isfinite(sensor[k]).all():
                    count['sensor'] += 1
                else:
                    agree = a.get('focal') == 'True' and a['autovbycoda'] == m['handv']
                    prior = ('wearer' if calls[i-1].focal else 'other') if i else 'none'
                    recent = any(not p.focal and p.start >= c.start-10*S for p in calls[:i])
                    cues.append(Cue(c.row, tag, rec, m['whale'], m['codatype'], m['handv'],
                                    agree, c.start, tuple(c.gaps), sensor[k, 0],
                                    np.degrees(sensor[k, 1]), spectra[c.code], (prior, recent),
                                    outcome(calls, i, disputed, conflict),
                                    not any(o.row != c.row and o.start <= c.start+sum(c.gaps)
                                            and o.start+sum(o.gaps) >= c.start for o in calls)))
                    count['manual'] += 1
                    if agree:
                        count[m['handv']] += 1
                        count['kept_clicks'] += len(c.gaps)+1
        total.update(count)
        print(tag, dict(count))
    print('total', dict(total))
    return {c.row: c for c in cues}


def contrasts(cues):
    groups = defaultdict(list)
    for c in cues.values():
        groups[c.tag, c.rec, c.name, c.rhythm, len(c.gaps)].append(c)
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.label > b.label:
                a, b = b, a
            dt = abs(a.time-b.time)/S
            if dt < 10:
                continue
            gap = max(abs(x-y) for x, y in zip(a.gaps, b.gaps))/MS
            dur = abs(sum(a.gaps)-sum(b.gaps))/MS
            depth, pitch = abs(a.depth-b.depth), abs(a.pitch-b.pitch)
            rms = np.sqrt(np.mean((a.spectrum-b.spectrum)**2))
            yield dict(left=a.row, right=b.row, tag=a.tag, rhythm=a.rhythm,
                       labels=a.label+b.label, agree=a.agrees and b.agrees, dt=dt,
                       gap=gap, dur=dur, depth=depth, pitch=pitch, rms=rms)


def match(edges):
    """Stable augmenting paths. Cross-check size via dense assignment with zero fillers."""
    graph = defaultdict(list)
    for i, j in sorted(edges):
        graph[i].append(j)
    owner = {}

    def add(i, seen):
        for j in graph[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or add(owner[j], seen):
                owner[j] = i
                return True
        return False

    for i in graph:
        add(i, set())
    if graph:
        rows = list(graph)
        cols = sorted({j for i, j in edges})
        matrix = np.array([[int(j in graph[i]) for j in cols] for i in rows])
        ii, jj = linear_sum_assignment(matrix, maximize=True)
        assert matrix[ii, jj].sum() == len(owner)
    return sorted((i, j) for j, i in owner.items())


def score(cues, pairs):
    valid, by_group = [], defaultdict(list)
    known = ('other', 'wearer')
    for c in sorted(cues.values(), key=lambda c: (c.tag, c.time, c.row)):
        if c.agrees and c.target in known:
            by_group[c.tag, c.rhythm].append(c.row)
    for i, j in pairs:
        a, b = cues[i], cues[j]
        print('turn', i, j, a.target, b.target, a.history, b.history)
        if a.target in known and b.target in known and a.history == b.history:
            valid.append((i, j))
    print('follow-up', len(valid), Counter((cues[i].tag, cues[i].target, cues[j].target)
                                           for i, j in valid))
    if not valid:
        return
    y = {i: int(c.target == 'other') for i, c in cues.items()}

    def delta(labels):
        return sum(labels[j]-labels[i] for i, j in valid)/len(valid)

    rng = np.random.default_rng(215)
    null = []
    for _ in range(999):
        shuffled = {}
        for ids in by_group.values():
            shifted = np.roll([y[i] for i in ids], rng.integers(len(ids)))
            shuffled.update(zip(ids, shifted))
        null.append(delta(shuffled))
    print('i minus a', delta(y), 'shift 95th', np.percentile(null, 95))


if __name__ == '__main__':
    cues = read(Path(sys.argv[1]))
    rows = list(contrasts(cues))
    with Path(sys.argv[2]).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for mode, ms in [('type', None), ('timing', 10), ('primary', 10),
                     ('exact', 0), ('tight', 5), ('wide', 20), ('manual', 10), ('local', 10)]:
        edges = {}
        controls = defaultdict(list)
        for e in rows:
            if not e['agree'] and mode != 'manual':
                continue
            if ms is not None and (e['gap'] > ms or e['dur'] > 2*ms):
                continue
            if mode not in ('type', 'timing') and (e['depth'] > 5 or e['pitch'] > 15):
                continue
            if mode == 'local' and e['dt'] > 120:
                continue
            if e['labels'] == 'ai':
                edges[e['left'], e['right']] = e
            else:
                controls[e['labels']].append(e['rms'])
        pairs = match(edges)
        counts = Counter(cues[i].tag for i, j in pairs)
        print(mode, len(edges), len(pairs), [counts[t] for t in TAGS])
        if mode in ('primary', 'wide'):
            clean = {p: e for p, e in edges.items() if all(cues[i].isolated for i in p)}
            print('non-overlap', len(clean), match(clean))
            for p in sorted(clean, key=lambda p: clean[p]['gap']):
                print('clean', clean[p], cues[p[0]].target, cues[p[1]].target)
        if mode == 'primary':
            for key, values in dict(controls, ai=[edges[p]['rms'] for p in pairs]).items():
                print(key, len(values), np.median(values) if values else None)
            for p in sorted(pairs, key=lambda p: edges[p]['gap'])[:4]:
                print(edges[p])
            score(cues, pairs)
