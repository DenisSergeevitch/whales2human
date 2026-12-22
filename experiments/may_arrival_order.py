"""Same-recorder pulse alternatives and conditional bounds for the May returns."""
import argparse
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).parent
HZ = 60000
U = 1875 * 2**64  # exact worksheet doubles, milliseconds and sample times
S = U // HZ
R = U // 100
VIEWS = {'sw140b_Coda_' + n for n in ('19', '21', '26')}
WINDOWS = ('prior', 'future', 'delayed')
# #919, original 16 linked A rows and published common-slope conflicts.
LINKS = {'sw140a_Coda_15': {4, 6, 7, 10, 13, 18}, 'sw140a_Coda_16': set(range(14, 23)) | {24}}
CONFLICTS = {'sw140a_Coda_15': {4, 6, 7, 10}, 'sw140a_Coda_16': set(range(15, 21))}


def ticks(x):
    t = Fraction(x) * U
    assert t.denominator == 1
    return int(t)


@dataclass(frozen=True)
class Row:
    file: str
    line: int
    role: int | None
    n: int
    times: tuple

    @property
    def start(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]

    @property
    def complete(self):
        return len(self.times) == self.n and self.n >= 2


@dataclass(frozen=True)
class Pause:
    origin: Row
    length: int
    target: Row | None

    @property
    def file(self):
        return self.origin.file

    @property
    def uncertainty(self):
        return R if self.target else 0


def read(root):
    paths = {}
    for manifest in ('inputs', 'may-audio', 'sensor-shape'):
        for line in (HERE / (manifest + '.sha256')).read_text().splitlines():
            if '  S04/' not in line and manifest != 'sensor-shape':
                continue
            sha, name = line.split()
            path = root / 'S04' / Path(name).name
            if path.stem in VIEWS and path.suffix == '.flac':
                continue
            if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
                raise ValueError(path.name)
            paths[path.name] = path
    assert len(paths) == 57
    sheets = {}
    for path in sorted(paths.values()):
        if path.suffix != '.xls':
            continue
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        data = [(i + 1, sh.row_values(i)) for i in range(1, sh.nrows)]
        roles = all(v[1] in (0, 1) for _, v in data)
        rows = [Row(path.stem, i, int(v[1]) if roles else None, int(v[0]),
                    tuple(sorted(ticks(t) for t in v[4:] if t != ''))) for i, v in data]
        sheets[path.stem] = sorted(rows, key=lambda w: (w.start, w.line))
    return sheets


def intervals(sheets, views):
    """Original cohorts. Extra views can only flag duplicates."""
    groups = defaultdict(list)
    for file, rows in sheets.items():
        if file not in VIEWS or views:
            for w in rows:
                if w.complete:
                    groups[file[:5], w.n].append(w)
    flags = set()
    for group in groups.values():
        for x, y in product(group, repeat=2):
            if x.role != 1 or x.file[:6] == y.file[:6]:
                continue
            offsets = [b - a for a, b in zip(x.times, y.times)]
            if all(abs(b - a) <= U // 500 for a, b in zip(offsets, offsets[1:])):
                flags.update((x, y))
    reason = Counter()
    out = []
    for file, rows in sheets.items():
        if file in VIEWS:
            continue
        if rows[0].role is None:
            reason['unknown role rows'] += len(rows)
            continue
        ends, cluster = [], {}
        for w in rows:
            if not ends or w.start > ends[-1] + 30 * U:
                ends.append(w.end)
            ends[-1] = max(ends[-1], w.end)
            cluster[w] = len(ends) - 1
        blocked = [(w.start, w.end + 7 * U) for w in rows if not w.complete]
        dup = [w for w in rows if w in flags]
        stops = [a for a, _ in blocked] + [w.start for w in dup]
        own = [w for w in rows if w.role == 1]
        for w, nxt in zip(own, own[1:] + [None]):
            e = w.end
            if not w.complete:
                reason['unknown end'] += 1
            elif any(r.start <= e and r.end >= e - 60 * U for r in dup):
                reason['duplicate'] += 1
            elif nxt and nxt.start <= e:
                reason['overlap'] += 1
            elif any(a <= e < b for a, b in blocked):
                reason['blocked'] += 1
            else:
                horizon = min(e + 60 * U, ends[cluster[w]])
                censor = min((a for a in stops if a > e), default=horizon + 1)
                event = nxt and nxt.start <= horizon and nxt.start < censor
                stop = nxt.start if event else min(horizon, censor)
                if stop > e:
                    out.append(Pause(w, stop - e, nxt if event else None))
                else:
                    reason['no follow-up'] += 1
    print('extra views', views, 'flags', len(flags), 'excluded', dict(reason),
          'intervals', len(out), 'returns', sum(p.target is not None for p in out))
    assert all(p.length > p.uncertainty for p in out)
    return out


def hit(d, window, slack=0):
    if window == 'prior':
        return -slack <= d < U + slack
    if window == 'future':
        return -U - slack <= d < slack
    if window == 'delayed':
        return U // 5 - slack < d < U + slack
    raise ValueError(window)


def risk_rows(pauses, others):
    """Cells indexed by event and comparison file, to support file deletions."""
    for p in pauses:
        if not p.target:
            continue
        cells = defaultdict(lambda: np.zeros((4, 3), dtype=np.int64))
        for q in pauses:
            if q.file[:6] != p.file[:6]:
                continue
            diff = q.length - p.length
            if diff < -R - q.uncertainty:
                continue
            certain = p == q or diff >= R + q.uncertainty
            t = q.origin.end + p.length
            gaps = [t - r.start for r in others[q.file] if abs(t - r.start) <= U + 2*R]
            mat = np.array([[int(m and any(hit(d, w, a) for d in gaps))
                             for m, a in ((certain, -2*R), (diff >= 0, 0), (True, 2*R))]
                            for w in WINDOWS] + [[int(certain), int(diff >= 0), 1]])
            cells[q.file] += mat
            if p == q:
                event = mat[:3]
        yield p, event, cells


def summarize(rows, label, omit=None):
    o, e = np.zeros((3, 3), dtype=int), np.zeros((3, 3))
    n = 0
    for p, event, cells in rows:
        if p.file == omit:
            continue
        n += 1
        o += event
        counts = sum(c for file, c in cells.items() if file != omit)
        e += np.minimum(1, counts[:3] / counts[3, ::-1])
    excess = o - e[:, ::-1]
    print(label, n, 'O/E/excess [lower, central, upper]')
    for name, a, b, c in zip(WINDOWS, o, e, excess):
        print(' ', name, list(map(int, a)), b.round(6), c.round(6))
    print('  prior minus future', (excess[0] - excess[1, ::-1]).round(6))
    return o, e, excess


def cases(pauses, others):
    for p in pauses:
        if p.target:
            earlier = [r for r in others[p.file] if hit(p.target.start - r.start, 'prior')]
            if earlier:
                yield earlier[-1], p.target


def timed(sheets, others, views, details):
    pauses = intervals(sheets, views)
    rows = list(risk_rows(pauses, others))
    o, e, _ = summarize(rows, 'pooled')
    assert (len(pauses), len(rows), o[0, 1]) == ((244, 234, 51) if views else (258, 248, 53))
    if not views:
        assert o[1, 1] == 41 and round(e[0, 1], 2) == 28.14
    pairs = list(cases(pauses, others))
    assert len(pairs) == o[0, 1]
    for day in ('sw140', 'sw143'):
        by_day = [x for x in rows if x[0].file.startswith(day)]
        summarize(by_day, day)
        for i, w in enumerate(WINDOWS):
            for p, a, _ in by_day:
                if a[i, 0] != a[i, 2]:
                    print('  possible change', w, p.file, p.target.line, 'loss' if a[i, 1] else 'gain')
        # Display added after scoring. The nearest outside marks matter too.
        minimum = min((b.start - a.start, b.file, a.line, b.line) for a, b in pairs
                      if b.file.startswith(day))
        print('  closest prior ms', minimum[0]*1000/U, *minimum[1:])
        for p, _, _ in by_day:
            for a in others[p.file]:
                d = p.target.start - a.start
                if any(abs(d-edge) <= 2*R for edge in (-U, 0, U//5, U)):
                    print('  near edge ms', p.file, a.line, p.target.line, d*1000/U)
        if not views:
            for file in sorted({p.file for p in pauses if p.file.startswith(day)}):
                summarize(by_day, 'drop ' + file, file)
    for f in LINKS:
        targets = {p.target.line for p in pauses if p.file == f and p.target}
        print(f, 'linked targets', sorted(targets & LINKS[f]),
              'conflict targets', sorted(targets & CONFLICTS[f]))
        for p in pauses:
            if p.file == f and p.target:
                for a in others[f]:
                    d = p.target.start - a.start
                    if hit(d, 'prior') or hit(d, 'future'):
                        print('  adjacent other/wearer', a.line, p.target.line, 'ms', d*1000/U)
        for a, b in pairs:
            if b.file == f:
                print('  other/wearer', a.line, b.line, 'linked', a.line in LINKS[f],
                      b.line in LINKS[f], 'conflict', a.line in CONFLICTS[f], b.line in CONFLICTS[f])
    if details:
        for p, a, _ in rows:
            print('return', p.file, p.origin.line, p.target.line, *a.flatten())
    return pairs


def sample(t):
    return round(Fraction(t, S))


def profile(audio, center):
    x = audio[center - 600:center + 601].astype(np.int64)
    z = np.cumsum(np.r_[0, x * x])
    return z[31:] - z[:-31]


def winners(scores):
    k = int(np.argmax(scores))
    j = int(np.argmax(np.where(abs(np.arange(len(scores)) - k) > 120, scores, -1)))
    return [(i - 585, float(scores[i])) for i in (k, j)]


def measure(root, sheets, day):
    measured, missing, decoys = {}, {}, []
    for file, rows in sheets.items():
        if file in VIEWS or not file.startswith(day) or rows[0].role is None:
            continue
        audio, rate = sf.read(root / 'S04' / (file + '.flac'), dtype='int16')
        assert rate == HZ and audio.ndim == 1
        all_times = sorted(t for r in rows for t in r.times)
        for r in rows:
            ts = r.times[:3]
            c = [sample(t) for t in ts]
            if len(c) < 3:
                missing[r] = 'short'
            elif min(c[0]-1800, *c) < 600 or max(c[0]+1800, *c)+600 >= len(audio):
                missing[r] = 'edge'
            elif any(sum(abs(t-u) <= 2*R for u in all_times) > 1 for t in ts):
                missing[r] = 'collision'
            else:
                raw = np.array([profile(audio, v) for v in c])
                norm = raw.max(axis=1)
                if min(norm) == 0:
                    missing[r] = 'zero'
                    continue
                ratios = raw / norm[:, None]
                measured[r] = winners(ratios.min(axis=0))
                for shift in (-1800, 1800):
                    decoy = profile(audio, c[0]+shift) / norm[0]
                    decoys.append(float(np.minimum(decoy, ratios[1:].min(axis=0)).max()))
    return measured, missing, decoys


def classes(d):
    return ((d > 0) - (d < 0), hit(d, 'prior'), hit(d, 'delayed'))


def audio_audit(root, sheets, pairs, details):
    examples = []
    for day in ('sw140', 'sw143'):
        measured, missing, decoys = measure(root, sheets, day)
        if day == 'sw140':
            assert len(decoys) >= 40
            floor = max(.05, sorted(decoys)[math.ceil(.95*len(decoys))-1])
            print('calibration floor', floor)
        choices = {r: [k for k, score in peaks if score > floor] for r, peaks in measured.items()}
        best = sum(len(a) > 0 for a in choices.values())
        second = sum(len(a) == 2 for a in choices.values())
        passed = sum(x > floor for x in decoys)
        valid = bool(measured) and passed < 2*best
        print(day, 'measured', len(measured), 'missing', dict(Counter(missing.values())),
              'best', best, 'rival', second, 'decoy passes', passed, '/', len(decoys))
        reasons, changed, disagree = Counter(), Counter(), Counter()
        for a, b in pairs:
            if not a.file.startswith(day):
                continue
            d = b.start - a.start
            x, y = choices.get(a, []), choices.get(b, [])
            values = [sample(b.start) + j - sample(a.start) - i for i, j in product(x, y)]
            if not values:
                reasons['no accepted time for at least one row'] += 1
            elif len(values) == 1:
                reasons['only one combination'] += 1
            else:
                reasons['challenged'] += 1
                bits = [classes(v*S) for v in values]
                flips = [any(v[i] != z for v in bits) for i, z in enumerate(classes(d))]
                for i, w in enumerate(('sign', 'prior', 'delayed')):
                    changed[w] += int(flips[i])
                    disagree[w] += int(any(v[i] != bits[0][i] for v in bits))
                key = (not flips[0], not any(flips), min(values)-max(values), b.file, b.line)
                examples.append((key, a, b, values, measured[a], measured[b]))
            if details or len(values) > 1:
                print('pair', a.file, a.line, b.line, 'd_ms', round(d*1000/U, 6),
                      'cue', measured.get(a, missing.get(a)), 'wearer', measured.get(b, missing.get(b)),
                      'accepted_d_samples', values)
        print(day, dict(reasons), 'changes', dict(changed), 'best/rival conflicts', dict(disagree))
        if day == 'sw143':
            print('held-day audio', 'adequate' if valid and reasons['challenged'] >= 5
                  else 'insufficient')
    if examples:
        _, a, b, values, x, y = min(examples, key=lambda z: z[0])
        print('example', a.file, a.line, b.line, sample(a.start), sample(b.start), x, y, values)


def test():
    assert hit(0, 'prior') and not hit(0, 'future')
    assert not hit(U, 'prior') and hit(-U, 'future')
    assert not hit(U//5, 'delayed') and hit(U//5+1, 'delayed')
    assert hit(2*R, 'prior', -2*R) and not hit(U-2*R, 'prior', -2*R)
    assert hit(-2*R, 'prior', 2*R) and not hit(U+2*R, 'prior', 2*R)
    x = np.zeros(1201, dtype=np.int16)
    x[[600, 720, 940]] = -32768
    a = profile(x, 600)
    assert a.max() == 2**30 and winners(a)[0][0] == -15
    z = np.zeros(1171)
    z[[400, 520, 521]] = 1
    assert winners(z) == [(-185, 1), (-64, 1)]
    r = Row('sw143a_test', 2, 1, 2, (0, U))
    p = Pause(r, U, Row(r.file, 3, 1, 2, (2*U, 3*U)))
    q = Pause(r, U-R, None)
    cue = Row(r.file, 4, 0, 2, (2*U-R, 3*U))
    _, ev, cells = next(risk_rows([p, q], {r.file: [cue]}))
    assert ev[0].tolist() == [0, 1, 1] and cells[r.file][3].tolist() == [1, 1, 2]
    print('edge tests passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, nargs='?')
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        test()
    elif args.root:
        sheets = read(args.root)
        others = {f: [r for r in rows if r.role == 0] for f, rows in sheets.items()}
        pairs = timed(sheets, others, False, args.details)
        timed(sheets, others, True, args.details)
        audio_audit(args.root, sheets, pairs, args.details)
    else:
        parser.error('provide input directory or --test')
