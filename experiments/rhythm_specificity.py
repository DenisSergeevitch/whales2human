"""Current vs previous nonfocal prefix, conditional on a focal return."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import masked
from recipient_turn import RELEASE

LABELS = ('actual', 'previous', 'even', 'repeat', 'average')


def select(seq, cutoff, counts):
    freq = Counter(c.start for c in seq)
    for i, a in enumerate(seq):
        if a.role == 1 or i == 0 or i+1 == len(seq) or seq[i-1].role != 1 or seq[i+1].role != 1:
            counts['not focal sandwich'] += 1
            continue
        old = next((v for v in reversed(seq[:i-1]) if v.role == 1), None)
        recent, target = seq[i-1], seq[i+1]
        four = (old, recent, a, target)

        def eligible(c):
            return (c and c.good and len(c.us) >= 3 and freq[c.start] == 1
                    and a.start-c.start <= 30_000_000)

        if not all(map(eligible, four)):
            counts['four quality/history'] += 1
        elif (max(old.us[2], recent.us[2]) >= a.start or a.us[2]-a.start > 900000
              or target.start-a.us[2] < 300000 or target.start-a.start > 10000000):
            counts['four timing'] += 1
        elif max(c.us[-1] for c in four) >= cutoff:
            counts['release'] += 1
        else:
            prev = next((v for v in reversed(seq[:i]) if v.role == a.role), None)
            if not eligible(prev) or prev.us[2] >= a.start or prev.us[-1] >= cutoff:
                counts['no eligible previous'] += 1
                continue
            calls = (prev, *four)
            clean = not any(c.start-10000 <= t <= c.us[2]+10000
                            for c in calls for v in seq if v.key != c.key for t in v.us)
            counts['clean' if clean else 'competing'] += 1
            yield clean, calls


def recheck_overlap(raw):
    """Rescan raw DECIMAL times by recording, independent of masked.Call."""
    marks = defaultdict(list)
    for k, row in raw.items():
        gaps = [Decimal(row[f'ICI{i}']) for i in range(1, int(row['nClicks']))]
        times = list(accumulate(gaps, initial=Decimal(row['TsTo'])))
        marks[row['REC']].append((k, times))
    isolated = set()
    for seq in marks.values():
        for k, times in seq:
            if len(times) < 3:
                continue
            if all(t < times[0]-Decimal('.01') or t > times[2]+Decimal('.01')
                   for other, train in seq if other != k for t in train):
                isolated.add(k)
    return isolated


def forecast(calls, ids, raw):
    prev, old, recent, actual, y = [(c.us[1]-c.start)/(c.us[2]-c.start) for c in calls]
    choices = [abs(x-old) < abs(x-recent) for x in (actual, prev, .5)] + [False, True]
    losses = [(((recent+old)/2 if move else recent)-y)**2 for move in choices]
    # Check source rows without microsecond rounding, using the midpoint boundary.
    p, b, r, a, t = [Decimal(raw[k]['ICI1']) /
                     (Decimal(raw[k]['ICI1']) + Decimal(raw[k]['ICI2'])) for k in ids]
    mid = (r+b)/2
    for j, cue in enumerate((a, p, Decimal('.5'))):
        change = (cue-mid)*(b-r) > 0
        assert change == choices[j]
        assert abs(float(((mid if change else r)-t)**2)-losses[j]) < 1e-5
    return choices, losses


def report(name, rows):
    daily = []
    print(name, *LABELS, 'then disagreements and actual wins vs previous, even')
    for day, trials in sorted(rows.items()):
        errors = [mean(v) for v in zip(*(loss for _, loss in trials))]
        daily.append(errors)
        contrasts = [[sum(c[0] != c[j] for c, _ in trials),
                      sum(l[0] < l[j] for _, l in trials)] for j in (1, 2)]
        print(day, len(trials), *(round(v, 8) for v in errors), contrasts)
    print('macro', *(round(mean(v), 8) for v in zip(*daily)))
    for i in range(len(daily)):
        subset = daily[:i]+daily[i+1:]
        if subset:
            print('omit', sorted(rows)[i], *(round(mean(v), 8) for v in zip(*subset)))


def main(root):
    blocks = masked.data(root, False)
    with (root/'S01/sperm-whale-dialogues.csv').open() as stream:
        raw = dict(enumerate(csv.DictReader(stream), 2))
    isolated = recheck_overlap(raw)
    counts, used = Counter(), set()
    panels = {k: defaultdict(list) for k in ['all', 'clean', 'disjoint']}
    print('S01 rows prev old recent cue target, clean, disjoint, choices and losses', *LABELS)
    for (day, rec), seq in sorted(blocks.items()):
        cutoff = (RELEASE.get(rec[2:6], float('inf'))-30)*1000000
        for clean, calls in select(seq, cutoff, counts):
            ids = [int(c.key.split(':')[1]) for c in calls]
            assert all(raw[k]['REC'] == rec for k in ids)
            assert clean == isolated.issuperset(ids)
            choices, losses = forecast(calls, ids, raw)
            fresh = clean and used.isdisjoint(ids)
            print('trial', *ids, int(clean), int(fresh), *map(int, choices), *losses)
            panels['all'][day].append((choices, losses))
            if clean:
                panels['clean'][day].append((choices, losses))
            if fresh:
                used.update(ids)
                panels['disjoint'][day].append((choices, losses))
    print(counts)
    for name, rows in panels.items():
        report(name, rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
