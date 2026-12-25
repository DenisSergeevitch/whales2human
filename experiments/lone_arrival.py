"""One marked arrival and the wearer's first interval. See lone-arrival-plan.md."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
from itertools import combinations
from math import log, log1p
from pathlib import Path
import sys

import numpy as np
import xlrd

EARLY = '106 114 119 061 078 085 090'.split()
MAY = ['140', '143']
S = 10**9
HALF = S // 2
TIE = S // 500


@dataclass
class Call:
    tag: str
    rec: str
    line: int
    b: bool
    t: list
    bad: bool = False

    def gap(self):
        return log((self.t[1] - self.t[0]) / S)


def read(folder, later, conventional):
    def ns(x):
        return round(float(x) * S)

    days = defaultdict(list)
    for pin in ('paired-opening.sha256', 'inputs.sha256'):
        for row in Path(__file__).with_name(pin).read_text().splitlines():
            sha, file = row.split()
            if pin.startswith('paired') and file.startswith('dswp-'):
                path = folder / 'retagged' / file
                assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
                with path.open(newline='') as f:
                    for i, r in enumerate(csv.DictReader(f), 2):
                        tag = r['Tag']
                        day = tag[2:5]
                        if day not in EARLY and not later:
                            continue
                        t = [ns(r['TsTo'])]
                        n = int(r['nClicks'])
                        for k in range(1, 41):
                            gap = ns(r[f'ICI{k}'])
                            if gap > 0 and len(t) < n:
                                t.append(t[-1]+gap)
                        bad = (len(t) != n or n < 2 or not r['Focal']
                               or abs(t[-1]-t[0]-ns(r['Duration'])) > 100)
                        days[day].append(Call(tag, r['REC'], i, r['Focal'] == '1.0', t, bad))
            if later and pin.startswith('inputs') and file.startswith('S04/'):
                path = folder / file
                assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
                w = xlrd.open_workbook(str(path)).sheet_by_index(0)
                name = path.stem
                if (set(w.col_values(1)[1:]) - {0, 1}
                        or name in ('sw140b_Coda_27', 'sw143a_Coda_8')):
                    print('sheet excluded', name, w.nrows-1)
                    continue
                for i in range(1, w.nrows):
                    v = w.row_values(i)
                    t = [ns(x) for x in v[4:] if x != '']
                    bad = len(t) < 2 or any(x >= y for x, y in zip(t, t[1:]))
                    days[name[2:5]].append(Call(name[:6], name, i+1, v[1] == 1, t, bad))
    assert len(days) == (16 if later else 7)
    for day, calls in sorted(days.items()):
        chosen = min(c.tag for c in calls if c.b)
        if conventional and day == '114':
            chosen = 'sw114b'
        for a, b in combinations([c for c in calls if c.b], 2):
            if a.tag == b.tag:
                continue
            d = [abs((u-v)-(x-y)) for u, v, x, y in zip(a.t[1:], a.t, b.t[1:], b.t)]
            if ((len(a.t) == len(b.t) and max(d, default=S) <= TIE)
                    or (len(d) >= 3 and max(d[:3]) <= TIE//2)):
                a.bad = b.bad = True
        kept = [c for c in calls if day in MAY or c.tag == chosen]
        print('roster', day, len(calls), len(kept), sum(c.b for c in kept),
              sum(c.b and c.bad for c in kept), len({c.rec for c in kept}))
        yield day, kept


def openings(rows):
    for day, calls in rows:
        flow = Counter()
        for x in sorted(calls, key=lambda a: (a.rec, a.t[0], a.line)):
            if not x.b:
                continue
            t = x.t[0]
            prev = sorted([a for a in calls if a.rec == x.rec and t-30*S <= a.t[0] < t],
                          key=lambda r: (r.t[0], r.line))
            own = [a for a in prev if a.b]
            other = [a for a in prev if not a.b]
            marks = [(u, j) for a in other for j, u in enumerate(a.t) if u < t]
            if x.bad:
                flow['target'] += 1
            elif not own:
                flow['no prior B'] += 1
            elif any(r.bad for r in prev):
                flow['history'] += 1
            elif any(a.t[-1] >= b.t[0] for a, b in zip(own, own[1:]+[x])):
                flow['B overlap'] += 1
            elif (any(c.rec == x.rec and c is not x and c.t[0] == t for c in calls)
                  or any(t-TIE <= v < t for c in prev for v in c.t)):
                flow['tie'] += 1
            else:
                flow['score'] += 1
                starts = [c.t[0] for c in other]
                times = [u for u, j in marks]
                completed = [a for a in other if a.t[1] < t]
                feats = [own[-1].gap(), np.median([a.gap() for a in own[-3:]]),
                         log1p((t-own[-1].t[0])/S), log1p(len(own)),
                         log1p(sum(t-c.t[0] <= 5*S for c in own))]
                for v in starts, times:
                    feats += [log1p(len(v)), log1p(sum(t-u <= 5*S for u in v))]
                recent, past = [[j for u, j in marks if a-HALF <= u < a]
                                for a in (t, t-3*S)]
                age = (t-max(times))/S if times else 30
                feats += [log1p(len(recent)), log1p(age),
                          completed[-1].gap() if completed else log(.2), int(not completed)]
                # Collision audit only. Never used in the forecasts.
                clash = any(abs(x.t[1]-u) <= TIE for a in calls if a.rec == x.rec
                            and not a.b for u in a.t)
                key = day, x.rec, x.line
                yield key, feats, (recent == [0], len(recent) == 1, past == [0],
                                   recent == [0] and age >= .1, clash), x.gap()
        print('flow', day, dict(flow))


def fit(train, test, y):
    mu, sd = train.mean(0), train.std(0)
    sd[np.ptp(train, axis=0) == 0] = 1
    x = (train-mu)/sd
    w = np.linalg.solve(x.T@x + np.eye(x.shape[1])*.1*len(y), x.T@(y-y.mean()))
    return y.mean() + ((test-mu)/sd)@w


def evaluate(rows, later):
    keys, x, flags, y = zip(*openings(rows))
    x, flags, y = map(np.array, (x, flags, y))
    lone, one, older, wait, clash = flags.T
    days = np.array([k[0] for k in keys])
    pred = np.zeros((len(y), 4))
    pred[:, :2] = x[:, :2]
    for d in sorted(set(days)):
        train = np.isin(days, EARLY) & (days != d)
        for i, n in enumerate((5, 13), 2):
            pred[days == d, i] = fit(x[train, :n], x[days == d, :n], y[train])
    updates = [.03*lone, -.03*lone, .03*one, .03*older, .03*wait]
    forecasts = np.column_stack([pred]+[pred[:, 3]+a for a in updates])
    loss = (y[:, None]-forecasts)**2
    print('case day record line lone any-one past safe clash y last median own shared plus')
    for k, f, u, v in zip(keys, flags, y, forecasts):
        print('case', *k, *map(int, f), u, *v[:5])

    def report(name, m):
        if not m.any():
            return
        print('score', name, m.sum(), len({keys[i][1] for i in np.flatnonzero(m)}),
              *flags[m].sum(0), (loss[m, 4] < loss[m, 3]).sum(),
              *[f'{z:.8f}' for z in loss[m].mean(0)],
              f'{(loss[m, 3]-loss[m, 4]).mean():.8f}')

    for day in sorted(set(days)):
        report(day, days == day)
    for name, mask in [('earlier', np.isin(days, EARLY)),
                       ('later', ~np.isin(days, EARLY+MAY)), ('May', np.isin(days, MAY))]:
        if not mask.any() or (later and name == 'earlier'):
            continue
        report(name, mask)
        report(name+'-flags', mask & lone)
        report(name+'-clear', mask & ~clash)
        groups = defaultdict(list)
        for i in np.flatnonzero(mask):
            groups[keys[i][1]].append(i)
        observed = loss[mask, 3]-loss[mask, 4]
        weights = .06*(y-pred[:, 3])-.0009
        rng = np.random.default_rng(435)
        sims = np.zeros(999)
        for g in groups.values():
            values = np.array([weights[g]@np.roll(lone[g], z) for z in range(len(g))])
            sims += rng.choice(values, len(sims))
        omit = [observed[days[mask] != d].mean() for d in set(days[mask])]
        print('control', name, (1+sum(sims >= observed.sum()-1e-10))/1000,
              min(omit), max(omit))


if __name__ == '__main__':
    later = '--later' in sys.argv
    evaluate(read(Path(sys.argv[1]), later, '--conventional' in sys.argv), later)
