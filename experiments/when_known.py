"""Conditional return-time forecasts after a coda report. See when-known-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from typing import NamedTuple

import numpy as np
import xlrd
from scipy.io import loadmat
from scipy.special import expit

HERE = Path(__file__).resolve().parent
DEV = '106a 114b 119b 061b 078a 085a 090b'.split()
HIST = '091b 097a 100b 115b 133b 134a'.split()
ALT = '091a 097a 100a 115b 133a 134a'.split()
MAY = ['103a', '140', '143']
S, STEP = 1_000_000, 100_000
EDGES = np.array([2, 5, 10, 15, 25, 35, 50]) * STEP
BINS = np.eye(8)[:, :7]
S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def pins(name):
    return {n: h for h, n in (l.split() for l in (HERE/name).read_text().splitlines() if l)}


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Unexpected input {path.name}')
    return path


class Call(NamedTuple):
    row: int
    wearer: bool
    marks: tuple

    @property
    def start(self):
        return self.marks[0]


def us(x):
    return round(float(x)*S)


def read(root):
    """Same views, eligibility and integer clock as #543 (03466a7a)."""
    source = pins('inputs.sha256')
    records, credits = defaultdict(list), defaultdict(list)
    for name, digest in [('dialogues.csv', source['S01/sperm-whale-dialogues.csv']),
                         ('roles.csv', S19)]:
        with checked(root/name, digest).open(newline='') as stream:
            for i, r in enumerate(csv.DictReader(stream), 2):
                rec = r['REC']
                if name == 'roles.csv':
                    if r['Tag'] != 'sw103a':
                        continue
                    tag, b = '103a', float(r['Focal']) == 1
                else:
                    tag, b = rec[2:6], float(r['Whale']) == 1
                gaps = tuple(us(r[f'ICI{j}']) for j in range(1, int(float(r['nClicks']))))
                if name == 'dialogues.csv' and b and gaps:
                    credits[tag[:3], len(gaps)].append((tag, i, gaps))
                if tag in DEV+HIST+ALT+['103a']:
                    marks = tuple(accumulate(gaps, initial=us(r['TsTo'])))
                    records[tag, rec].append(Call(i, b, marks))
    blocked = set()
    for group in credits.values():
        for (t, i, x), (u, j, y) in combinations(group, 2):
            if t != u and all(abs(a-b) <= 2000 for a, b in zip(x, y)):
                blocked.update((i, j))
    for name, digest in source.items():
        if not name.startswith('S04/'):
            continue
        f = checked(root/name, digest)
        sheet = xlrd.open_workbook(str(f)).sheet_by_index(0)
        if (set(sheet.col_values(1)[1:]) - {0, 1}
                or f.stem in ('sw140b_Coda_27', 'sw143a_Coda_8')):
            print('skip sheet', f.stem, sheet.nrows-1)
            continue
        for i in range(1, sheet.nrows):
            marks = tuple(us(t) for t in sheet.row_values(i)[4:] if t != '')
            records[f.stem[2:5], f.stem].append(Call(i+1, sheet.cell_value(i, 1) == 1, marks))
    return records, blocked


def sensors(root, tags):
    result = {}
    for name, digest in pins('translator/sensors.sha256').items():
        tag = name[5:9]
        if tag in tags:
            m = loadmat(checked(root/'S06'/name, digest), variable_names=['fs', 'p'],
                        squeeze_me=True)
            result[tag] = (float(m['fs']), m['p'])
    return result


def motion(trace, t):
    missing = [0., 0., 0., 1.]
    if trace is None:
        return missing
    fs, p = trace
    ix = [int(np.ceil((t-k*S)*fs/S))-1 for k in (0, 5, 20)]
    if min(ix) < 0 or max(ix) >= len(p) or not np.isfinite(p[ix]).all():
        return missing
    x, y, z = map(float, p[ix])
    return [x/10, (x-y)/5, (x-z)/20, 0.]


class Trial(NamedTuple):
    tag: str
    rec: str
    first: Call
    next: Call
    now: np.ndarray
    b: np.ndarray


class Other(NamedTuple):
    calls: list
    clicks: list
    crowded: set


def select(records, blocked):
    trials, other = [], {}
    counts = defaultdict(Counter)
    for key, group in sorted(records.items()):
        tag, rec = key
        log = counts[tag]
        log['recordings'] += 1
        ordered = sorted(group, key=lambda c: (c.start, c.row))
        bad = set(blocked) if tag in DEV+HIST+ALT else set()
        marks = sorted((t, c.row) for c in ordered for t in c.marks)
        crowded = set()
        for i, (t, r) in enumerate(marks):
            j = i+1
            while j < len(marks) and marks[j][0]-t <= 2000:
                u, q = marks[j]
                if q != r:
                    crowded.update(((t, r), (u, q)))
                j += 1
        bad.update(c.row for c in ordered if (c.start, c.row) in crowded)
        a = [c for c in ordered if not c.wearer]
        valid = [c for c in a if c.row not in bad]
        log['excluded A'] += len(a)-len(valid)
        other[key] = Other(valid, sorted(t for c in a for t in c.marks), crowded)
        b = [c for c in ordered if c.wearer]
        log['last'] += bool(b)
        for j, (x, y) in enumerate(zip(b, b[1:])):
            length = y.start-x.start
            history = [c for c in b[:j] if c.start >= x.start-20*S]
            if not S < length <= 10*S:
                log['outside'] += 1
                continue
            if any(c.row in bad for c in history+[x, y]):
                log['blocked'] += 1
                continue
            log['used'] += 1
            tick = np.arange(10, 99)
            tick = tick[tick*STEP < length]
            now = x.start + tick*STEP
            prior = (x.start-history[-1].start)/S if history else 0
            gap = abs(tick/10-prior)
            seen = np.searchsorted(x.marks, now)
            age = (now-np.asarray(x.marks)[seen-1])/S
            core = np.column_stack((np.ones(len(now)), np.eye(40)[tick*2//5, 4:],
                                    np.tile([prior/5, prior == 0], (len(now), 1)),
                                    np.minimum(4, gap), gap < .5, np.full(len(now), len(history)),
                                    seen/5, np.minimum(4, age)))
            trials.append(Trial(tag, rec, x, y, now, core))
    for tag in DEV+HIST+['091a', '100a', '133a']+MAY:
        print('selection', tag, dict(counts[tag]))
    return trials, other


def release(a, k=3, lag=STEP, strict=False):
    return sorted((c.marks[k-1]+lag, c.start, c.row) for c in a.calls
                  if len(c.marks) >= k and (not strict or
                  all((t, c.row) not in a.crowded for t in c.marks[:k])))


def history(t, marks, hold=0):
    """Report at mark+hold, count and age by mark. Marks must be ordered."""
    n = np.searchsorted(marks, t-hold)
    recent = np.searchsorted(marks, t-5*S)
    older = np.searchsorted(marks, t-20*S)
    latest = np.asarray([min(t)-30*S, *marks])[n]
    return np.column_stack((n-recent, recent-older)), BINS[np.searchsorted(EDGES, t-latest)]


def available(t, releases, onsets):
    """An earlier start may be released later than a newer start."""
    i = np.searchsorted(releases, t)
    newest = np.maximum.accumulate([int(min(t))-30*S, *onsets])
    return BINS[np.searchsorted(EDGES, t-newest[i])]


def design(trials, other, mode, traces):
    blocks, timing, categories = [], [], []
    for v in trials:
        a, t = other[v.tag, v.rec], v.now
        base = [v.b]
        if mode in ('original', 'shift', 'hold'):
            starts = [c.start + (STEP if mode == 'shift' else 0) for c in a.calls]
            counts, onset = history(t, starts, STEP if mode == 'hold' else 0)
            base.append(counts)
            if mode == 'original':
                ready = [c.marks[2]+STEP if len(c.marks) >= 3 else t[-1] for c in a.calls]
                visible = np.asarray([t[-1], *ready])[np.searchsorted(starts, t)] < t
                categories.extend(np.where(onset.any(axis=1), visible.astype(int), 2))
        else:
            reg = release(a, 2 if mode == 'two' else 3, 0 if mode == 'fast' else STEP,
                          mode == 'clear')
            times = [r for r, s, i in reg]
            base.extend(history(t, times))
            base.extend(history(t, [x+STEP for x in a.clicks]))
            onset = available(t, times, [s for r, s, i in reg])
            if mode in ('depth', 'earlier'):
                when = v.first.start - (11270000 if mode == 'earlier' else 0)
                terms = motion(traces.get(v.tag), when)
                base.append(np.tile(terms, (len(t), 1)))
        blocks.append(np.column_stack(base))
        timing.append(onset)
    return np.vstack(blocks), np.vstack(timing), np.array(categories)


def bits(eta, y):
    return (np.logaddexp(0., eta)-eta*y)/np.log(2)


def fit(x, y):
    """Newton fit with step halving and unpenalized intercept."""
    w = np.zeros(x.shape[1])
    ridge = np.diag([0.]+[4.]*(len(w)-1))

    def cost(v):
        return bits(x@v, y).sum()*np.log(2) + .5*v@ridge@v

    for _ in range(60):
        p = expit(x@w)
        g = x.T@(p-y) + ridge@w
        if abs(g).max() < 1e-7:
            return w
        step = np.linalg.solve(x.T@((p*(1-p))[:, None]*x) + ridge, g)
        before = cost(w)
        for i in range(30):
            candidate = w-step/2**i
            if cost(candidate) <= before+1e-10:
                w = candidate
                break
        else:
            break
    raise RuntimeError('fit did not converge')


def predict(x, y, days, omit=None):
    out = np.full(len(y), np.nan)
    train_days = [d for d in DEV if d != omit]
    for d in ([] if omit else DEV)+[None]:
        train = np.isin(days, train_days) & (days != d)
        test = days == d if d else ~np.isin(days, DEV)
        weights = fit(x[train], y[train])
        out[test] = bits(x[test]@weights, y[test])
    return out, weights  # all training dates for the circular controls


def means(x, day, panel, include=True):
    return np.array([x[m].mean(axis=0) for d in panel if (m := (day == d) & include).any()])


def summarize(name, panel, day, losses, include=True):
    sel = np.isin(day, panel) & include
    daily = means(losses, day, panel, include)
    a, b = daily.mean(axis=0)
    gain = daily[:, 0]-daily[:, 1]
    print('score', name, sel.sum(), 'wins', (gain > 0).sum(), len(gain),
          'bits', f'{a:.10f} {b:.10f} {a-b:+.10f}')
    return gain


def decompose(panel, day, starts, y, category, saved):
    """Equal-date contributions per return, including zeros in each cell."""
    for cat, name in enumerate(['pending', 'released', 'absent']):
        for hit in [0, 1]:
            use = (category == cat) & (y == hit)
            per = np.add.reduceat(use*saved, starts)
            n = np.add.reduceat(use.astype(int), starts)[np.isin(day, panel)].sum()
            print('split', name, 'hit' if hit else 'survival', n,
                  f'{means(per, day, panel).mean():+.10f}')


def circular(trials, other, x, w, y, starts, day, saved):
    """Preserve the strong features, eligibility, fitted slopes and A report times."""
    rng = np.random.default_rng(543552)
    controls = np.tile(saved[:, None], (1, 999))
    rows = defaultdict(list)
    for i, v in enumerate(trials):
        rows[v.tag, v.rec].append(i)
    tally = Counter()
    fixed = x@w[:-7]
    for key, a in sorted(other.items()):
        if key[0] not in HIST:
            continue
        reg = release(a)
        tally['REC'] += 1
        tally['scored'] += bool(rows[key])
        n = len(reg)
        if n < 2:
            continue
        draws = rng.integers(n, size=999)  # draw even for recordings with no B trials
        tally['drawn'] += 1
        tally['drawn_scored'] += bool(rows[key])
        r, s, _ = np.array(reg).T
        synthetic = [r-np.roll(r-s, k) for k in range(n)]
        changeable = False
        for i in rows[key]:
            t = trials[i].now
            sl = slice(starts[i], starts[i]+len(t))
            z = np.stack([available(t, r, u) for u in synthetic])
            changed = (z != z[0]).any(axis=(0, 2))
            changeable |= bool(changed.any())
            tally['mutable_ticks'] += int(changed.sum())
            tally['mutable_hits'] += int(y[sl][changed].sum())
            loss = bits(fixed[sl]+z@w[-7:], y[sl]).sum(axis=1)
            controls[i] += loss[0]-loss[draws]
        tally['changeable'] += int(changeable)
    ref = means(controls, day, HIST).mean(axis=0)
    observed = means(saved, day, HIST).mean()
    print('rotations', dict(tally), 'strictly beaten', (ref < observed-1e-12).sum(),
          'of', len(ref), 'min mean median max', ref.min(), ref.mean(), np.median(ref), ref.max())


def challenges(trials, day, losses, gain):
    scores = [np.mean(gain*s) for s in product([-1, 1], repeat=len(gain))]
    print('date signs >= observed', sum(s >= gain.mean()-1e-12 for s in scores), len(scores))
    for d in HIST:
        if (day == d).any():
            summarize('without-'+d, HIST, day, losses, day != d)
    end = {}
    disjoint = np.zeros(len(day), bool)
    rec = np.array([v.rec for v in trials])
    for i, v in enumerate(trials):
        if v.tag in HIST and v.first.start > end.get(v.rec, -np.inf):
            end[v.rec] = v.next.start
            disjoint[i] = True
    summarize('disjoint', HIST, day, losses, disjoint)
    for key in sorted(set(rec[np.isin(day, HIST)])):
        summarize('omit-'+key, HIST, day, losses, rec != key)


def fixed_delay(trials, other, x, z, y, days, day, starts, panels, losses, omit=None):
    """Diagnostic specified after the first run. The offset is learned inside each fold."""
    offsets = defaultdict(list)
    for (tag, rec), a in other.items():
        if tag in DEV and tag != omit:
            offsets[tag].extend(r-s for r, s, _ in release(a))
    # The most recent release has the most recent proxy onset for any constant offset.
    ages = []
    for v in trials:
        r = [t for t, _, _ in release(other[v.tag, v.rec])]
        latest = np.asarray([min(v.now)-30*S, *r])[np.searchsorted(r, v.now)]
        ages.append(v.now-latest)
    ages = np.concatenate(ages)
    proxy = np.full(len(y), np.nan)
    different = np.zeros(len(y), bool)
    label = 'proxy-no106' if omit else 'proxy'
    for fold in ([] if omit else DEV)+[None]:
        samples = [s for d, delays in offsets.items() if d != fold for s in delays]
        offset = np.median(samples)
        print('offset_us', label, fold or 'transfer', len(samples), offset)
        train = np.isin(days, list(offsets)) & (days != fold)
        test = days == fold if fold else ~np.isin(days, DEV)
        estimate = BINS[np.searchsorted(EDGES, ages+offset)]
        design_proxy = np.column_stack([x, estimate])
        w = fit(design_proxy[train], y[train])
        proxy[test] = bits(design_proxy[test]@w, y[test])
        different[test] = (estimate[test] != z[test]).any(axis=1)
    totals = np.add.reduceat(proxy, starts)
    versus = np.column_stack([totals, losses[:, 1]])
    for name, panel in panels:
        if omit and panel != HIST:
            continue
        summarize(label+'-'+name, panel, day, versus)
        m = np.isin(days, panel)
        print('changes', name, (different & m).sum(), m.sum(),
              'hits', int(y[different & m].sum()), int(y[m].sum()))
        for d in panel:
            if (day == d).any():
                print(label, d, f'{(totals-losses[:, 1])[day == d].mean():+.10f}')
    return totals[:, None]


def main(root, details):
    trials, other = select(*read(root))
    traces = sensors(root, DEV+HIST+ALT)
    print('106a anchors at or after possible tag loss (30655 s)',
          sum(v.tag == '106a' and v.first.start >= 30655*S for v in trials))
    day = np.array([v.tag for v in trials])
    sizes = np.array([len(v.now) for v in trials])
    starts = np.r_[0, np.cumsum(sizes)[:-1]]
    days = np.repeat(day, sizes)
    y = np.concatenate([v.next.start-v.now <= STEP for v in trials]).astype(float)
    panels = [('dev', DEV), ('historical', HIST), ('transfer', MAY), ('alternate', ALT)]
    raw = {}
    for mode in ('original', 'shift', 'hold', 'three', 'two', 'fast', 'clear', 'depth', 'earlier'):
        x, z, cat = design(trials, other, mode, traces)
        if mode in ('depth', 'earlier'):
            for name, panel in [panels[0], panels[1], panels[3]]:
                print('missing', mode, name, int(x[starts[np.isin(day, panel)], -1].sum()))
        full = np.column_stack([x, z])
        a, _ = predict(x, y, days)
        b, w = predict(full, y, days)
        raw[mode] = losses = np.add.reduceat(np.column_stack([a, b]), starts, axis=0)
        for name, panel in panels:
            if mode in ('depth', 'earlier') and name == 'transfer':
                continue
            gain = summarize(mode+'-'+name, panel, day, losses)
            if mode == 'original':
                decompose(panel, day, starts, y, cat, a-b)
            if mode == 'three' and name == 'historical':
                challenges(trials, day, losses, gain)
                circular(trials, other, x, w, y, starts, day, losses[:, 0]-losses[:, 1])
        if mode == 'three':
            col = trials[0].b.shape[1]+2  # B and two release counts precede release age
            copy, _ = predict(np.column_stack([x, x[:, col:col+7]]), y, days)
            raw['copy'] = np.add.reduceat(copy, starts)[:, None]
            pair = np.column_stack([raw['copy'], losses[:, 1]])
            summarize('copy-vs-remember', HIST, day, pair)
            for d in DEV+HIST+MAY+['091a', '100a', '133a']:
                if not (day == d).any():
                    print('date', d, 'empty')
                    continue
                summarize('day-'+d, [d], day, losses)
                m = day == d
                print('returns', d, 'wins', (losses[m, 0] > losses[m, 1]).sum(),
                      'ticks', sizes[m].sum(), 'hits', int(y[days == d].sum()))
            omitted = [predict(u, y, days, '061b')[0] for u in [x, full]]
            raw['omit061'] = np.add.reduceat(np.column_stack(omitted), starts, axis=0)
            summarize('train-without-061b', HIST, day, raw['omit061'])
        if mode in ('three', 'depth'):
            no106 = [predict(u, y, days, '106a')[0] for u in [x, full]]
            pair = np.add.reduceat(np.column_stack(no106), starts, axis=0)
            raw[mode+'-no106'] = pair
            summarize(mode+'-no106', HIST, day, pair)
            if mode == 'three':
                raw['proxy'] = fixed_delay(trials, other, x, z, y, days, day, starts,
                                           panels, losses)
                raw['proxy-no106'] = fixed_delay(trials, other, x, z, y, days, day, starts,
                                                 panels, pair, '106a')
        if mode in ('depth', 'earlier'):
            # Do not display pressure forecasts on sets without S01 pressure coverage.
            losses[np.isin(day, MAY)] = np.nan
            if mode == 'depth':
                pair[np.isin(day, MAY)] = np.nan
    if details:
        print('columns', *(f'{k}[{v.shape[1]}]' for k, v in raw.items()),
              'base then augmented in each pair, nan if unevaluated')
        for i, v in enumerate(trials):
            values = np.concatenate([r[i] for r in raw.values()])
            print('case', v.tag, v.rec, v.first.row, v.next.row, sizes[i],
                  int(y[starts[i]+sizes[i]-1]), *(f'{n:.12f}' for n in values))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    main(args.directory, args.details)
