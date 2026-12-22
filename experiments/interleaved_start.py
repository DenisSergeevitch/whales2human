"""When A's second click arrives while B is waiting, predict B's first gap."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from statistics import median
import csv
import hashlib
import sys

import numpy as np
import xlrd

MS = 10**6
SEC = 1000*MS
DEV = '106 114 119 061 078 085 090'.split()


@dataclass
class Call:
    line: int
    times: list
    wearer: bool = False
    omit: bool = False

    @property
    def gap(self):
        return self.times[1]-self.times[0]


def ns(x):
    return round(float(x)*SEC)


def panels(root, transfer):
    files = {}
    for manifest in ('inputs.sha256', 'paired-opening.sha256'):
        for row in Path(__file__).with_name(manifest).read_text().splitlines():
            sha, key = row.split()
            files[key] = sha

    def checked(k):
        p = root/k
        assert hashlib.sha256(p.read_bytes()).hexdigest() == files[k]
        return p

    records = defaultdict(list)
    key, = [k for k in files if k.startswith('dswp-')]
    with checked(key).open() as fp:
        for i, row in enumerate(csv.DictReader(fp), 2):
            day = row['Tag'][2:5]
            if day not in DEV and not transfer:
                continue
            t = [ns(row['TsTo'])]
            n = int(row['nClicks'])
            for j in range(1, 41):
                gap = ns(row['ICI'+str(j)])
                if gap > 0 and len(t) < n:
                    t.append(t[-1]+gap)
            bad = len(t) != n or n < 2 or abs(ns(row['Duration'])-t[-1]+t[0]) > 100 or not row['Focal']
            records['dev' if day in DEV else 'later', day, row['Tag'], row['REC']].append(
                Call(i, t, row['Focal'] == '1.0', bad))
    if transfer:
        for k in sorted(files):
            if k.startswith(('S04/', 'Remote/')) and k.endswith('.xls'):
                may = k.startswith('S04/')
                name = Path(k).stem
                w = xlrd.open_workbook(str(checked(k))).sheet_by_index(0)
                if may and (name in ('sw140b_Coda_27', 'sw143a_Coda_8') or
                            set(w.col_values(1)[1:])-{0, 1}):
                    print('omitted', name, w.nrows-1)
                    continue
                key = ('May', name[2:5], name[:6], name) if may else (name[:6], '-', '', name)
                for i in range(int(may), w.nrows):
                    v = w.row_values(i)
                    t = [ns(x) for x in v[4 if may else 0:] if x != '']
                    records[key].append(Call(i+1, t, may and v[1] == 1, len(t) < 2 or sorted(set(t)) != t))
        with checked('S05/Haifa_annotations.csv').open() as fp:
            for i, row in enumerate(csv.DictReader(fp), 2):
                t = [ns(row['TfS'])]
                for j in range(1, 40):
                    gap = ns(row['ICI'+str(j)])
                    if gap > 0:
                        t.append(t[-1]+gap)
                hole = any(ns(row['ICI'+str(j)]) <= 0 for j in range(1, len(t)))
                skip = len(t) < 2 or ('--strict' in sys.argv and hole)
                records['birth', '-', '', row['Recording']].append(Call(i, t, omit=skip))
    wearers = defaultdict(list)
    for (_, day, tag, _), group in records.items():
        wearers[day].extend((tag, c) for c in group if c.wearer)
    for v in wearers.values():
        for (u, a), (w, b) in combinations(v, 2):
            if u == w:
                continue
            d = [abs((j-i)-(q-p)) for i, j, p, q in zip(a.times, a.times[1:], b.times, b.times[1:])]
            if ((len(a.times) == len(b.times) and max(d, default=SEC) <= 2*MS)
                    or (len(d) >= 3 and max(d[:3]) <= MS)):
                a.omit = b.omit = True
    for (panel, day, tag, rec), group in sorted(records.items()):
        if panel in ('dev', 'later') and tag != min(t for t, _ in wearers[day]):
            continue
        yield panel, day, rec, sorted(group, key=lambda x: (x.times[0], x.line))


def trial(b, calls, anon):
    start = b.times[0]
    prev = [r for r in calls if start-30*SEC <= r.times[0] < start]
    if b.omit or any(r.omit for r in prev):
        return 'quality'
    if (any(r is not b and r.times[0] == start for r in calls)
            or any(start-2*MS <= v < start for r in prev for v in r.times)):
        return 'tie'
    own = [r for r in prev if r.wearer]
    if not anon and any(u.times[-1] >= v.times[0] for u, v in zip(own, own[1:]+[b])):
        return 'overlap'
    if anon:
        own = [r for r in prev if r.times[1] < start]
    if not own:
        return 'no_history'
    marks = [(r, j) for r in prev if not r.wearer for j, t in enumerate(r.times)
             if start-SEC//2 <= t < start]
    if len(marks) != 1 or marks[0][1] != 0:
        return 'not_lone'
    a = marks[0][0]
    lead, wait = start-a.times[0], a.times[1]-start
    if lead < 25*MS or wait < 25*MS or wait > 500*MS:
        return 'spacing'
    e = wait+20*MS
    if b.gap <= e:
        return 'already'
    prior = [r.gap for r in own]
    hold = max(e, median(prior[-3:]))
    pool = [g for g in prior if g > e]
    avail = [r for r in prev if not r.wearer and r.times[1] < start]
    common = list(pool)
    if not anon and avail and avail[-1].gap > e:
        common.append(avail[-1].gap)
    pred = [hold, (hold+a.gap)/2, a.gap, max(e, (3*hold-a.gap)/2), max(e, prior[-1]),
            median(pool) if pool else hold, median(common) if common else hold]
    clash = any(abs(t-b.times[1]) <= 2*MS for r in calls if r is not b for t in r.times)
    copy = abs(b.gap-a.gap) <= 2*MS
    return a.line, int(clash), int(copy), np.array([lead, wait, b.gap, *pred])/MS


def summary(label, data):
    if not data:
        print('empty', label)
        return
    x = np.array([r[-1] for r in data])
    loss = abs(x[:, 2, None]-x[:, 3:])
    delta = loss[:, 0]-loss[:, 1]
    # Hindsight bound, after the primary scores. Loss is linear between kinks.
    if label in {'dev', 'later', 'May', 'birth', 'CETI22', 'CETI23'}:
        y, h, copy = x[:, 2], x[:, 3], x[:, 5]
        use = abs(copy-h) > 1e-8
        kinks = (y-h)[use]/(copy-h)[use]
        candidates = np.r_[0., kinks[(0 < kinks) & (kinks < 1)], 1.]
        mae = [abs(y-h-a*(copy-h)).mean() for a in candidates]
        print('oracle', label, candidates[np.argmin(mae)], min(mae), mae[0]-min(mae))
    print('error', label, len(x), len({r[1] for r in data}), sum(r[-3] for r in data),
          sum(r[-2] for r in data), int((delta > 1e-8).sum()), int((delta < -1e-8).sum()),
          *loss.mean(axis=0), 'saved', delta.mean())


def shuffle(label, data):
    rng = np.random.default_rng(439)
    null = np.zeros(999)
    change = varying = seen = 0
    compare = []
    for rec in sorted({r[1] for r in data}):
        rows = [r[-1] for r in data if r[1] == rec]
        x = np.asarray(rows)
        lead, wait, y, hold, half = x[:, :5].T
        n = len(lead)
        shift = rng.integers(n, size=999)
        fake = lead[(np.arange(n)[None, :]-shift[:, None]) % n]
        null += (abs(y-hold)-abs(y-(hold+wait+fake)/2)).sum(1)
        change += (abs(y-hold)-abs(y-half)).sum()
        if n > 1:
            seen += n
            varying += n*int(np.ptp(lead) > 0)
            for i in range(n):
                other = (hold[i]+wait[i]+np.median(np.delete(lead, i)))/2
                compare.append(abs(y[i]-np.array([hold[i], half[i], other])))
    print('rotation', label, varying, seen, (1+int(sum(null >= change-1e-7)))/1000,
          *(np.mean(compare, axis=0) if compare else []))


def run(root, transfer):
    results, funnel = defaultdict(list), defaultdict(Counter)
    for panel, day, rec, calls in panels(root, transfer):
        group = results[panel]
        for b in calls:
            if day != '-' and not b.wearer:
                continue
            result = trial(b, calls, day == '-')
            if isinstance(result, str):
                funnel[panel, day][result] += 1
                continue
            funnel[panel, day]['score'] += 1
            r = (day, rec, b.line, *result)
            group.append(r)
            print('case', panel, *r[:-1], *r[-1])
    for (label, day), tally in sorted(funnel.items()):
        print('flow', label, day, dict(tally))
    for label, rows in results.items():
        summary(label, rows)
        if not rows:
            continue
        summary(label+'-clean', [r for r in rows if not r[-3] and not r[-2]])
        shuffle(label, rows)
        for day in sorted({r[0] for r in rows}-{'-'}):
            summary(day, [r for r in rows if r[0] == day])
            summary('omit-'+day, [r for r in rows if r[0] != day])


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--later' in sys.argv)
