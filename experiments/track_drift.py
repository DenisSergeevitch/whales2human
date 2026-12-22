"""Track four newly marked clicks. Intervene on the first update only."""
import argparse
from collections import Counter, namedtuple
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
import subprocess

import numpy as np
import xlrd

MS = 60
HERE = Path(__file__).resolve().parent
Trial = namedtuple('Trial', 'file start times seed truth calls forced clean')
RULES = ['rolling', 'frozen', 'sum', 'corrected']


def manifest(root, file):
    out = {}
    for line in (HERE / file).read_text().splitlines():
        digest, name = line.split()
        if name.startswith('S04/'):
            path = root / name
            with path.open('rb') as f:
                if file_digest(f, 'sha256').hexdigest() != digest:
                    raise ValueError(name)
            out[path.stem] = path
    return out


def read(root):
    books = manifest(root, 'inputs.sha256')
    audio = manifest(root, 'may-audio.sha256')
    assert books.keys() == audio.keys() and len(books) == 27
    for name, path in books.items():
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        marks = sorted((round(t*60000), i+1) for i in range(1, sheet.nrows)
                       for t in sheet.row_values(i)[4:] if t != '')
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(audio[name]),
                                       '-f', 's16le', '-'])
        yield name, marks, np.frombuffer(raw, '<i2').astype(float)


def pulse(audio, t):
    if t < 3*MS or t + 3*MS >= len(audio):
        return None
    region = audio[t-120:t+121]
    height = abs(region - region.mean())
    center = t - 120 + height.argmax()
    window = audio[center-60:center+61]
    wave = window - window.mean()
    norm = np.linalg.norm(wave)
    if norm and max(height):
        return np.log(max(height)), wave / norm
    return None


def starts(marks, audio):
    """Replay #636 before any follow-up exclusion or third-row check."""
    used = set()
    for i in range(len(marks)-4):
        t, rows = zip(*marks[i:i+5])
        a, b, c, d = rows[:4]
        if a == b or {c, d} != {a, b} or used.intersection((a, b)):
            continue
        if max(t[3]-t[0], t[4]-t[3]) > 600*MS or min(np.diff(t)) <= 6*MS:
            continue
        if any(pulse(audio, x-s) is None for x in t for s in (0, 30*MS)):
            continue
        used.update((a, b))
        yield i


def choose(t, features, k, recent, acoustic, add):
    """The newest available mark is k. Each index in a history is earlier."""
    level, pulse_k = features[k]
    scores = []
    for track in 'AB':
        i, j = recent[track][-2:]
        u, v = acoustic[track][-2:]
        assert max(i, j, u, v) < k
        rhythm = abs(np.log((t[k] - t[j]) / (t[j] - t[i])))
        cost = sum(abs(level - features[x][0]) for x in (u, v)) / 2
        # Zero lag is 120 for the 121-sample snippets.
        shape = sum(max(abs(np.correlate(pulse_k, features[x][1], 'full')[105:136]))
                    for x in (u, v)) / 2
        scores.append((cost, rhythm, -shape))

    def vote(delta):
        return '-' if abs(delta) <= 1e-9 else ('A' if delta < 0 else 'B')

    level_gap, time_gap, shape_gap = np.subtract(*scores)
    if add:
        return vote(level_gap + time_gap)
    left, right = vote(level_gap), vote(time_gap)
    if '-' in (left, right):
        return '-'
    return left if left == right else vote(shape_gap)


def track(t, features, seed, rule, *, forced=None, corrections=None):
    anchors = {a: [i for i, x in enumerate(seed) if x == a] for a in 'AB'}
    recent = {a: indices.copy() for a, indices in anchors.items()}
    sounds = {a: indices.copy() for a, indices in anchors.items()}
    out = ''
    for k in range(4, 8):
        if k == 4 and forced:
            # The hybrid histories deliberately disagree on the first insertion.
            clock, sound = forced
            label = clock  # first position is never scored in a forced run
        else:
            label = choose(t, features, k, recent, sounds, rule == 'sum')
            clock = sound = label if corrections is None else corrections[k-4]
        out += label
        if clock in recent:
            recent[clock].append(k)
        if rule != 'frozen' and sound in sounds:
            sounds[sound].append(k)
    return out


def collect(root, counts):
    for name, marks, audio in read(root):
        next_free = 0
        for i in starts(marks, audio):
            counts['starts'] += 1
            t, rows = zip(*marks[i:i+8])
            names = dict(zip(rows[:2], 'AB'))
            seed = ''.join(names[r] for r in rows[:4])
            # Count first hits, including starts later excluded from four-step scoring.
            indices = {a: [j for j, x in enumerate(seed) if x == a] for a in 'AB'}
            initial = [pulse(audio, x) for x in t[:5]]
            first = choose(t[:5], initial, 4, indices, indices, False)
            counts[(name[:5], 'starts')] += 1
            counts[(name[:5], 'hits')] += int(first == names.get(rows[4], 'X'))
            if len(t) < 8:
                counts['file end'] += 1
                continue
            gaps = np.diff(t[4:])
            if max(gaps) > 600 * MS:
                counts['long gap'] += 1
                continue
            if min(gaps) <= 6 * MS:
                counts['close'] += 1
                continue
            features = [pulse(audio, x) for x in t]
            if any(f is None for f in features) or i < next_free:
                counts['reuse' if i < next_free else 'missing'] += 1
                continue
            next_free = i+8
            calls = [track(t, features, seed, r) for r in RULES[:3]]
            truth = ''.join(names.get(r, 'X') for r in rows[4:])
            calls.append(track(t, features, seed, 'corrected', corrections=truth))
            forced = []
            if truth[0] != 'X':
                wrong = 'B' if truth[0] == 'A' else 'A'
                right = truth[0]
                forced = [track(t, features, seed, r, forced=(a, a))[1:]
                          for r in RULES[:2] for a in (right, wrong)]
                forced.extend(track(t, features, seed, 'rolling', forced=pair)[1:]
                              for pair in [(wrong, right), (right, wrong)])
            clean = all(max(abs(audio[x-180:x+181])) < .999 * 32768 and
                        np.exp(f[0]) >= 5 * np.std(audio[x-1200:x-300])
                        for x, f in zip(t, features))
            counts['retained'] += 1
            yield Trial(name, i+5, t, seed, truth, calls, forced, clean)


def hits(guess, truth):
    return sum(x == y for x, y in zip(guess, truth))


def show(name, group):
    eligible = [e for e in group if e.forced]
    total = [sum(hits(e.calls[i], e.truth) for e in group) for i in range(4)]
    exact = [sum(e.calls[i] == e.truth for e in group) for i in range(4)]
    sound = [sum(hits(e.forced[i], e.truth[1:]) for e in eligible) for i in range(4)]
    print(name, len(group), *total, '|', *exact, '|', len(eligible), *sound,
          '|', sound[0]-sound[1], sound[2]-sound[3])


def report(events, details, counts):
    print('clip target-rank seed labels rolling frozen sum corrected',
          'then rolling/frozen right and wrong, wrong clock only, wrong sound only, clean flag')
    for e in events:
        if details or e.calls[0] != e.truth:
            print(e.file, e.start, e.seed, e.truth, *e.calls, *(e.forced or ['...']*6), int(e.clean))
    print('third-row marks', sum(e.truth.count('X') for e in events))
    for i, name in enumerate(RULES):
        print(name, 'abstentions', sum(e.calls[i].count('-') for e in events),
              'step hits', *(sum(e.calls[i][k] == e.truth[k] for e in events) for k in range(4)))
    eligible = [e for e in events if e.forced]
    for i in (0, 2):
        changes = Counter(hits(e.forced[i], e.truth[1:]) - hits(e.forced[i+1], e.truth[1:])
                          for e in eligible)
        print(RULES[i//2], 'additional errors', dict(sorted(changes.items())))
        for k in range(3):
            print('subsequent step', k+1, 'right and wrong update hits',
                  *(sum(e.forced[j][k] == e.truth[k+1] for e in eligible) for j in (i, i+1)))

    print('group N hits', *RULES, '| perfect windows | interventions and hits',
          'rolling right/wrong, frozen right/wrong | extra errors rolling, frozen')
    show('all', events)
    show('no third', [e for e in events if 'X' not in e.truth])
    show('both only', [e for e in events if set(e.truth) == set('AB')])
    flagged = set()
    for a, b in combinations(events, 2):
        if a.file != b.file and a.file[:5] == b.file[:5]:
            if max(abs(np.diff(a.times) - np.diff(b.times))) <= 2*MS:
                flagged.update([(a.file, a.start), (b.file, b.start)])
    show('unique', [e for e in events if (e.file, e.start) not in flagged])

    def spread(e):
        a, b, c, d = e.times[:4]
        return abs((b-a) - (d-c if e.seed == 'ABAB' else c-d))

    show('variable lag', [e for e in events if spread(e) > 8*MS])
    for n in (5, 6, None):
        for group in sorted(set(e.file[:n] for e in events)):
            show(group, [e for e in events if e.file[:n] == group])
            if n == 6:
                show('without_' + group, [e for e in events if e.file[:n] != group])

    print('post hoc')
    for day in sorted(set(e.file[:5] for e in events)):
        kept = [e for e in events if e.file[:5] == day]
        hits1 = sum(e.calls[0][0] == e.truth[0] for e in kept)
        print(day, 'first kept and omitted N/hits', len(kept), hits1,
              counts[day, 'starts'] - len(kept), counts[day, 'hits'] - hits1)
    show('unforced first misses', [e for e in events if e.forced and e.calls[0][0] != e.truth[0]])
    show('clean', [e for e in events if e.clean])
    print('rolling right/wrong, frozen right/wrong, wrong clock only, wrong sound only')
    for label, group in [('all', eligible), ('clean', [e for e in eligible if e.clean])]:
        print(label, len(group), *(sum(hits(e.forced[i], e.truth[1:]) for e in group)
                                   for i in range(6)))
    for e in eligible:
        if hits(e.forced[0], e.truth[1:]) - hits(e.forced[1], e.truth[1:]) == 3:
            print('lost three', e.file, e.start, e.truth, *e.forced)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    counts = Counter()
    trials = list(collect(args.root, counts))
    print({k: v for k, v in counts.items() if isinstance(k, str)})
    report(trials, args.details, counts)
