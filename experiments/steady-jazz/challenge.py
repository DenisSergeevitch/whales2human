"""Post-score diagnostics on the five scored May cues and one unresolved cue."""
import sys
from collections import defaultdict
from itertools import permutations
from pathlib import Path
from statistics import median, mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as test


def mark_set(seq, end, role):
    ids = [m for m in seq[:end] if m.role == role][-6:][::-1]
    result = ids[:1]
    for m in ids[1:]:
        if result[-1].t-m.t > 30:
            break
        result.append(m)
    return result


def audio_check(root, name, histories):
    file = 'S04/'+name+'.flac'
    path = test.remote.checked(root/file, test.remote.manifest('may-audio.sha256')[file])
    y, rate = test.filtered(path)
    for cue, sides in histories:
        medians, ok = [], True
        checks = []
        for rows in sides:
            marks = [test.remote.coda(y, rate, list(map(float, m.clicks))) for m in rows]
            values = [m['ipi'] for m in marks if m['reliable']]
            centre = median(values) if values else float('nan')
            radius = max((abs(x-centre) for x in values), default=float('inf'))
            medians.append(centre)
            ok &= (len(values) >= 3 and marks[-1]['reliable'] and radius <= .05)
            checks.append((len(values), len(rows), marks[-1]['reliable'], round(radius, 5)))
        gap = abs(medians[0]-medians[1])
        print('audio', name, cue, checks, round(gap, 5), ok and gap >= .10)


def compare(cases, corrections=None, pooled=False):
    by_date = defaultdict(list)
    wins = []
    for k, (day, name, cue, e, y, own, fixed, last, keep) in enumerate(cases):
        shift = e if corrections is None else corrections[k]
        methods = [own, test.adjust(own, shift), max(0, own-.5), last, fixed, test.adjust(fixed, e)]
        losses = [abs(y-x) for x in methods]
        wins.append([v < losses[0] for v in losses])
        by_date[day if not pooled else 'all'].append(losses)
    date_means = [list(map(mean, zip(*v))) for v in by_date.values()]
    return list(map(mean, zip(*date_means))), list(map(sum, zip(*wins)))


def main(root):
    cases, unresolved = [], []
    for name, day, raw, invalid, disputed in test.tags(root):
        if disputed:
            continue
        seq = sorted(raw, key=lambda x: (x.t, x.row))
        _, bad = test.flags(seq, invalid)
        histories = []
        free = -1
        for panel, i, e, p, q, age in test.eligible(seq, bad, defaultdict(int)):
            if panel != 'steady':
                continue
            a, b = seq[i], seq[i-1]
            j = test.endpoint(seq, i, b.role, bad)
            own = test.forecast(q, age)
            fixed = test.forecast(4.2865875, age)
            aa = mark_set(seq, i, a.role)
            bb = mark_set(seq, i, b.role)
            last = test.forecast(float(bb[0].t-bb[1].t), age)
            if isinstance(j, str):
                print('unresolved', name, a.row, e, j)
                unresolved.append((day, name, a.row, e, None, own, fixed, last, False))
                continue
            histories.append((a.row, [aa+[a], bb+[seq[j]]]))
            keep = i > free
            if keep:
                free = j
            cases.append((day, name, a.row, e, float(seq[j].t-a.t), own, fixed, last, keep))
        if histories:
            audio_check(root, name, histories)

    assert len(cases) == 5 and len(unresolved) == 1
    print('equal', compare(cases))
    print('pooled', compare(cases, pooled=True))
    print('disjoint', compare([x for x in cases if x[-1]]))
    for f in sorted(set(x[1] for x in cases)):
        print('omit', f, compare([x for x in cases if x[1] != f]))
    actual = compare(cases)[0][1]
    null = [compare(cases, perm)[0][1] for perm in permutations(x[3] for x in cases)]
    print('permutations', len(null), sum(v <= actual+1e-12 for v in null), min(null), mean(null), max(null))
    x = unresolved[0]
    bounds = []
    for wait in (0, 10, x[5], x[6], test.adjust(x[5], x[3])):
        losses, _ = compare(cases+[(*x[:4], wait, *x[5:])])
        bounds.append((losses[0]-losses[1], losses[4]-losses[1]))
    print('gain bounds', [(min(v), max(v)) for v in zip(*bounds)])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
