"""Post hoc check of #405. Fit on wearer triples, without requiring a cue."""
import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from warning_expiry import DEV, MS, NS, RELEASE, log, read, select


def intervals(tag, data, disputed):
    marks = sorted(t for r in data for t in r.clicks)
    stop = (RELEASE.get(tag, 10**9) - 30)*NS

    def clean(r):
        nearby = bisect_right(marks, r.t+2*MS) - bisect_left(marks, r.t-2*MS)
        return r.valid and r.line not in disputed and r.t < stop and nearby == 1

    calls = sorted((r for r in data if r.wearer), key=lambda r: (r.rec, r.t, r.uid))
    for _, group in groupby(calls, key=lambda r: r.rec):
        seq = list(group)
        # Reject triples after forming them. Never bridge a bad boundary.
        for a, b, c in zip(seq, seq[1:], seq[2:]):
            p, q = b.t-a.t, c.t-b.t
            if NS <= p <= 8*NS and q > 0 and all(map(clean, (a, b, c))):
                yield p, q


def support(waits, deadline):
    # Only the last column uses A's future second click.
    retained = [w for w in waits if 0 < w <= 6*NS]
    return (len(retained), sum(w <= 250*MS for w in retained),
            sum(w < deadline for w in retained))


def diagnostics(rows, label):
    # Each row holds an alert, then observed, clock and age scores.
    for g in 'UE':
        part = [s for r, s in rows if r.group == g]
        log(label, g, len(part), 'observed, clock, age',
            *(f'{float(sum(v)):.6f}' for v in zip(*part)))
    dates = defaultdict(lambda: defaultdict(list))
    for r, s in rows:
        dates[r.a.tag][r.group].append(s)
    gaps, losses = {}, {}
    for tag, groups in sorted(dates.items()):
        if len(groups) != 2:
            continue
        u, e = groups['U'], groups['E']
        gaps[tag] = [mean(x)-mean(y) for x, y in zip(zip(*u), zip(*e))]
        losses[tag] = [mean((s[0]-s[j])**2 for s in u+e) for j in (1, 2)]

    def report(omit):
        tags = [tag for tag in gaps if tag != omit]
        n = sum(len(v) for tag in tags for v in dates[tag].values())
        obs, clock, age = (mean(gaps[tag][i] for tag in tags) for i in range(3))
        log(label, 'omit', omit or '-', len(tags), 'dates', n, 'alerts',
            'gaps and residuals (pp)',
            *(f'{float(100*x):+.6f}' for x in (obs, clock, age, obs-clock, obs-age)),
            'Brier clock, age',
            *(f'{float(mean(losses[tag][i] for tag in tags)):.6f}' for i in (0, 1)))
    report(None)
    for tag in gaps:
        report(tag)


def main(path, omit_march):
    disputed = set()
    views = list(read(path, disputed))
    train, starts, first = {}, {}, {}
    for tag, data in views:
        starts.update((r.line, r.t) for r in data)
        if tag[:3] in DEV:
            train[tag[:3]] = list(intervals(tag, data, disputed))
        for target, r in select(tag, data, Counter()):
            if target not in first or r.a.t < first[target].a.t:
                first[target] = r
    alerts = sorted((r for r in first.values() if r.group != 'L'), key=lambda r: r.a.line)
    if len(first) != 402 or len(alerts) != 61 or set(train) != DEV:
        raise ValueError('Unexpected views or warning set')
    if omit_march:
        # Additional sensitivity only. Preserve the 2 March test rows.
        del train['061']
    log('training triples', {k: len(train[k]) for k in sorted(train)})
    with path.open(encoding='utf-8-sig', newline='') as source:
        types = {i: x['guy_coda_type'] for i, x in enumerate(csv.DictReader(source), 2)}
    projected = Counter()
    fixed, early = [], []
    for r in alerts:
        now = r.a.t + 10*MS
        age = now - starts[r.lines[1]]
        deadline = r.a.clicks[1] - now
        triples = [pair for day, seq in train.items() if day != r.a.tag[:3] for pair in seq]
        clock = support((r.due + q-p for p, q in triples), deadline)
        elapsed = support((q-age for p, q in triples), deadline)
        print(r.a.tag, r.a.line, len(triples), *clock, *elapsed, sep='\t')
        if not clock[0] or not elapsed[0]:
            log('abstention', r.a.line)
            continue
        for out, truth, j in [(fixed, r.soon, 1), (early, r.early, 2)]:
            out.append((r, (Fraction(truth), Fraction(clock[j], clock[0]),
                            Fraction(elapsed[j], elapsed[0]))))
        projected[r.group] += int(r.due < deadline)
        if r.early != r.soon:
            log('switch', r.a.line, types[r.a.line], r.group, r.early, r.soon,
                'due, wait, deadline (ms)', r.due/MS, r.wait/MS, deadline/MS)
    log('projected before click two', projected)
    for name, rows in [('fixed', fixed), ('click-two diagnostic', early)]:
        diagnostics(rows, name)
        diagnostics([(r, s) for r, s in rows if not (r.ongoing or r.between or r.ambiguity)],
                    'screened '+name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table', type=Path)
    parser.add_argument('--omit-march-2-training', action='store_true')
    args = parser.parse_args()
    main(args.table, args.omit_march_2_training)
