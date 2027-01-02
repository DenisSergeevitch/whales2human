"""Audit the timing sensitivity of T-2038's angular-drift calibration.

Run python -I audit.py DATA. DATA contains the eight files in inputs.sha256.
The per-case ledgers stay in DATA. Stdout is a deterministic JSON report.
"""
import os
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
rng = np.random.default_rng
wrap = lambda b: (b + 180) % 360 - 180


def validate(path):
    repo = ROOT.parents[1] if ROOT.parent.name == 'experiments' else ROOT
    if path == repo or repo in path.parents:
        raise ValueError('Use a data directory outside the study directory.')
    inputs = (ROOT / 'inputs.sha256').read_text().splitlines()
    assert len(inputs) == 8
    for row in inputs:
        expected, name = row.split()
        actual = hashlib.sha256((path / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError('Input version mismatch for ' + name)


def rows(path):
    handle = gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()
    with handle:
        yield from csv.DictReader(handle)


def save_ledger(path, records):
    """Write once. Repeated runs check existing ledgers without changing them."""
    stream = io.StringIO(newline='')
    csv.writer(stream).writerows(records)
    content = stream.getvalue().encode('utf-8')
    if path.is_symlink():
        raise SystemExit('Refusing a linked ledger. Use an empty data directory.')
    if path.exists():
        if path.read_bytes() != content:
            raise SystemExit(f'Existing {path.name} differs. Use a fresh data directory.')
        return
    with path.open('xb') as f:
        f.write(content)


def minute(key):
    day, clock = re.search(r'(\d{8})T(\d{6})', key).groups()
    start = datetime.strptime(day + clock, '%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)
    return int(start.timestamp()) // 60


@dataclass
class Case:
    year: int
    name: str
    bout: int
    drift: int
    track: int
    t: float
    end: float
    side: int
    z: float
    bearing: float
    caller: float
    x: np.ndarray
    y: np.ndarray

    @property
    def key(self):
        return self.name, self.track

    @property
    def week(self):
        return minute(self.name) // 10080

    @property
    def day(self):
        return self.name.split('.')[1][:8]


def fraction(x, t, smooth=False):
    """Fraction of a persistent new slope seen by an intercept+slope fit."""
    q = x - x.mean()
    v = x - np.asarray(t)[..., None]
    h = ((np.maximum(v + 30, 0)**2 - np.maximum(v - 30, 0)**2) / 120
         if smooth else np.maximum(v, 0))
    weight = (q * h).sum(-1) / (q @ q)
    assert np.all((weight >= -1e-9) & (weight <= 1 + 1e-9))
    # Exact endpoint classes when all centres are on the same side of the cue.
    # The dot product alone can represent a value of exactly one as 1 - 1e-15.
    edge = 30 if smooth else 0
    return np.where(t <= x[0]-edge, 1., np.where(t >= x[-1]+edge, 0., np.clip(weight, 0, 1)))


def fit(x, y):
    u = (x - x.mean()) / 60
    m = u @ y / (u @ u)
    residuals = y - y.mean() - m * u
    variance = max((residuals @ residuals) / (len(x) - 2), 0.05**2)
    error = np.sqrt(2 * variance / (u @ u))
    return m / 60, float(np.clip(m / error, -3, 3))


def assemble(data):
    B, D, A = {}, defaultdict(list), defaultdict(lambda: defaultdict(list))
    lengths, periods, pool = {}, {}, []
    for year, table, station in [(2022, 'sides', 'AMAR511'), (2024, 'last', 'AMAR370')]:
        for rec in rows(data / f'{year}-recordings.csv'):
            name = rec['recording']
            assert name not in lengths and name.startswith(station)
            lengths[name] = int(rec['seconds'])
            periods[name] = year
        for i, b in enumerate(rows(data / f'{year}-bouts.csv'), 2):
            name = b['recording']
            B.setdefault(name, []).append((i, b))
        for i, d in enumerate(rows(data / f'{year}-drifts.csv'), 2):
            name = d['recording']
            D[name].append((i, d))
            pool.append((minute(name), float(d['bearing']), float(d['z']), year, i))
        for p in rows(data / f'{table}-tracks.csv.gz'):
            name = p['recording']
            if int(p['tilt']) == 0 and name.startswith(station):
                A[name][int(p['whale'])].append((float(p['second']), float(p['bearing'])))
    assert (B.keys() | D.keys()) <= lengths.keys()
    assert len(set(map(minute, lengths))) == len(lengths)
    cases, decisions = [], []
    seen, unmatched = {}, []
    for name, calls in B.items():
        paths = {k: np.array(sorted(v)).T for k, v in A[name].items()}
        if not D[name]:
            decisions.extend((name, j, '', '', 'no drift') for j, _ in calls)
        for di, d in D[name]:
            b = float(d['bearing'])
            for bi, c in calls:
                gap = wrap(float(c['bearing']) - b)
                if not 15 <= abs(gap) <= 165:
                    decisions.append((name, bi, di, '', 'angle'))
                    continue
                options = sorted((abs(wrap(y.mean() - b)), k)
                                 for k, (x, y) in paths.items()
                                 if x[0] == float(d['begin']) and x[-1] == float(d['end'])
                                 and abs(wrap(y.mean() - b)) <= 0.06)
                if not options or (len(options) > 1 and options[0][0] == options[1][0]):
                    unmatched.append((name, di, options))
                    continue
                k = options[0][1]
                assert seen.setdefault((name, k), di) == di
                x, y = paths[k]
                assert len(x) >= 5 and np.all(np.isin(np.diff(x), [30, 60]))
                assert np.all(abs(np.diff(y)) < 3.011)
                cases.append(Case(periods[name], name, bi, di, k, float(c['begin']),
                                  float(c['end']), 1 if gap > 0 else -1, float(d['z']),
                                  b, float(c['bearing']), x, y))
                decisions.append((name, bi, di, k, 'included'))
    if unmatched:
        raise ValueError(('Unmatched local track(s)', unmatched[:5]))
    save_ledger(data / 'decisions.csv',
                [('recording', 'bout_line', 'drift_line', 'track', 'fate'), *decisions])
    info = dict(bout_rows=sum(map(len, B.values())), files_with_bouts=len(B),
                input_drift_pool=len(pool), decisions=dict(Counter(t[-1] for t in decisions)),
                pairs=len(cases), files=len({c.name for c in cases}),
                tracks=len(seen), qualifying_bouts=len({(c.name, c.bout) for c in cases}),
                dates=len({c.day for c in cases}), weeks=len({c.week for c in cases}),
                tracks_repeated=sum(k > 1 for k in Counter(c.key for c in cases).values()),
                outside_nominal_length=sum(c.x[0]-30 < 0 or c.x[-1]+30 > lengths[c.name]
                                           for c in cases))
    assert (info['pairs'], info['files'], info['weeks']) == (356, 225, 47), info
    return cases, info, B, lengths, np.asarray(pool)


def o_summary(cases, w, z, side):
    starts = np.array([c.x[0] for c in cases])
    stops = np.array([c.x[-1] for c in cases])
    times = np.array([c.t for c in cases])
    before, after = stops + 30 <= times, starts - 30 >= times
    out = dict(pairs=len(cases), end_by_onset=int(before.sum()), start_after=int(after.sum()),
               spanning=int((~(before | after)).sum()), centre_zero=int((w == 0).sum()),
               centre_full=int((w == 1).sum()), centre_partial=int(((w>0) & (w<1)).sum()),
               mean_w=w.mean(), weighted_w=np.average(w, weights=abs(z)),
               before_weight=np.average(1 - w, weights=abs(z)),
               score=(z @ side) / abs(z).sum() if np.any(z) else None)
    return out


def summary_tables(data, cases, w, z, side):
    rows = [('recording', 'bout_csv_line', 'drift_csv_line', 'track', 'first', 'last',
             'onset', 'end', 'week', 'side', 'z', 'w', 'centres', 'nominal_end_before')]
    for q, wx in zip(cases, w):
        rows.append((q.name, q.bout, q.drift, q.track, int(q.x[0]), int(q.x[-1]), q.t, q.end,
                     q.week, q.side, q.z, wx, len(q.x), q.x[-1]+30 <= q.t))
    save_ledger(data / 'cases.csv', rows)
    groups = {}
    for level in ('day', 'year'):
        keys = np.array([getattr(c, level) for c in cases])
        agg = {}
        for key in sorted(set(keys)):
            sel = keys == key
            agg[str(key)] = o_summary([c for c, ok in zip(cases, sel) if ok],
                                      w[sel], z[sel], side[sel])
        if level == 'day':
            save_ledger(data / 'dates.csv',
                        [('date', *next(iter(agg.values())).keys()),
                         *((k, *v.values()) for k, v in agg.items())])
        else:
            groups = agg
    return groups


def stranger_indices(pool, cases):
    gen = rng(1)
    slots = [np.flatnonzero((abs(pool[:, 0] - minute(c.name)) > 4320)
                           & (abs(wrap(pool[:, 1] - c.bearing)) < 20)) for c in cases]
    n = np.array(list(map(len, slots)))
    # One integer for each pair and draw, in row-major order.
    indices = gen.integers(0, n, size=(2000, len(slots)))
    return np.column_stack([p[indices[:, i]] for i, p in enumerate(slots)])


def stranger_reference(pool, cases, observed):
    draws = pool[stranger_indices(pool, cases), 2]
    side = np.array([c.side for c in cases])
    null = (draws @ side) / abs(draws).sum(1)
    p = (1 + np.sum(abs(null-null.mean()) >= abs(observed-null.mean()))) / 2001
    return dict(other_mean=null.mean(), other_interval=np.quantile(null, [.025, .975]), p=p)


class Weeks:
    def __init__(self, weeks, boot=500):
        self.keys, self.i = np.unique(weeks, return_inverse=True)
        self.n = len(self.keys)
        draws = rng(0).integers(0, self.n, (boot, self.n))
        self.freq = np.array([np.bincount(g, minlength=self.n) for g in draws], float).T
        self.grp = np.eye(self.n)[self.i]

    def evaluate(self, side, z):
        # z can be multiple simulations x pairs, or a single vector.
        top = (side*z) @ self.grp
        bot = abs(z) @ self.grp
        denom = bot @ self.freq
        with np.errstate(divide='ignore', invalid='ignore'):
            score = top.sum(-1) / bot.sum(-1)
            vals = (top @ self.freq) / denom
        ok = np.isfinite(score) & np.isfinite(vals).all(-1)
        ci = np.quantile(vals, [.025, .975], axis=-1)
        return score, ci, ok


def aggregate(s, ci, ok):
    detected = (ci[0] > 0) & ok
    n = len(detected)
    p, q = detected.mean(), 1.96
    radius = q * np.sqrt(p*(1-p)/n + q*q/(4*n*n))
    limits = (p + q*q/(2*n) + np.array([-radius, radius])) / (1 + q*q/n)
    return dict(trials=n, hits=int(detected.sum()), rate=p, wilson=np.clip(limits, 0, 1),
                mean_score=s[ok].mean(),
                invalid=int((~ok).sum())), detected


def contrast(full, timed):
    diff = full.astype(float) - timed
    mu = diff.mean()
    se = diff.std(ddof=1) / np.sqrt(len(diff))
    return dict(lost=int((diff > 0).sum()), gained=int((diff < 0).sum()),
                loss=mu, paired_mc95=mu + np.array([-1.96, 1.96]) * se)


def simulate(weeks, side, base, replacement, coeffs):
    out, flags = {}, {}
    boot = Weeks(weeks)
    for label, w in coeffs.items():
        new = replacement if label == 'full' else base + w*(replacement-base)
        out[label], flags[label] = aggregate(*boot.evaluate(side, new))
    out['full_minus_timed'] = contrast(flags['full'], flags['timed'])
    return out


def draws(gen, z, share, n):
    ncase = len(z)
    side = np.empty((n, ncase))
    replacement = np.empty_like(side)
    clean = np.empty_like(side)
    for i in range(n):
        s = gen.choice([-1, 1], ncase)
        mark = gen.random(ncase) < share
        side[i] = s
        target = np.where(mark, s * abs(z), z)
        clean[i] = target
        target[mark] = np.clip(target[mark] + gen.normal(size=mark.sum()), -3, 3)
        replacement[i] = target
    return side, replacement, clean


def pair_trials(cases, w, z, weeks, major):
    simple = {'full': 1, 'timed': w}
    old, fresh, checks = {}, {}, {}
    for sizes, seed, n, results in [([0, .1, .2, .3], 3, 300, old),
                                    ([0, .1], 2039, 2000, fresh)]:
        gen = rng(seed)
        for share in sizes:
            s, r, no_noise = draws(gen, z, share, n)
            results[str(share)] = simulate(weeks, s, z, r, simple)
    s, r, no_noise = draws(rng(2038), z, .2, 2000)
    models = dict(simple, smooth=np.array([fraction(c.x,c.t,True) for c in cases]),
                  early30=np.array([fraction(c.x,c.t-30) for c in cases]),
                  late30=np.array([fraction(c.x,c.t+30) for c in cases]),
                  bout_end=np.array([fraction(c.x,c.end) for c in cases]))
    primary = simulate(weeks, s, z, r, models)
    primary['meets_loss_rule'] = bool(primary['full_minus_timed']['loss'] >= .20
                                     and primary['full_minus_timed']['paired_mc95'][0] > 0
                                     and primary['timed']['wilson'][1] < .80)
    checks['without_noise'] = simulate(weeks, s, z, no_noise, simple)
    years = np.array([c.year for c in cases])
    for name, keep in [('without_largest_week', weeks != major), ('2022', years == 2022),
                       ('2024', years == 2024)]:
        checks[name] = simulate(weeks[keep], s[:, keep], z[keep], r[:, keep],
                                {'full': 1, 'timed': w[keep]})
    return dict(published_stream=old, primary_20=primary, other_shares=fresh, checks=checks)

def track_templates(cases):
    """Compute each possible track once for each orientation and cue clock."""
    names = sorted({c.name for c in cases})
    keys = sorted({c.key for c in cases})
    index = {k: i for i, k in enumerate(keys)}
    pair_track = np.array([index[c.key] for c in cases])
    track_file = np.array([names.index(k[0]) for k in keys])
    modes = ('baseline', 'full', 'timed', 'late90')
    table = np.zeros((len(modes), 2, len(keys)))
    broken = np.zeros_like(table, dtype=bool)
    for j, k in enumerate(keys):
        pairs = [c for c in cases if c.key == k]
        first = min(pairs, key=lambda c: (c.t, c.bout))
        x, y = first.x, first.y
        for f, sign in enumerate((-1, 1)):
            reflected = y.mean() + sign * (y-y.mean())
            m = fit(x, reflected)[0]
            adjust = first.side * abs(m) - m
            for i, hinge in enumerate((np.zeros_like(x), x-x.min(), np.maximum(x-first.t, 0),
                                       np.maximum(x-first.t-90, 0))):
                path = reflected + adjust*hinge
                table[i, f, j] = fit(x, path)[1]
                broken[i, f, j] = (np.any(abs(np.diff(path)) >= 3)
                                   or any(not 15 <= abs(wrap(c.caller-path.mean())) <= 165
                                          for c in pairs))
    return names, keys, pair_track, track_file, modes, table, broken


def track_assignments(gen, share, n, names, track_file):
    orientation = np.empty((n, len(track_file)), int)
    chosen = np.empty_like(orientation, bool)
    for i in range(n):
        orientation[i] = gen.choice([0, 1], len(names))[track_file]
        chosen[i] = gen.random(len(track_file)) < share
    return orientation, chosen


def track_trials(cases, side, weeks):
    names, keys, pair_track, track_file, modes, table, broken = track_templates(cases)
    out = {'unique_tracks': len(keys), 'file_count': len(names),
           'baseline_gate_or_step_warnings': int(broken[0, 1].sum())}
    gen, boot = rng(2570), Weeks(weeks)
    for share in (0, .10, .20):
        n = 2000
        orientation, chosen = track_assignments(gen, share, n, names, track_file)
        results, flags = {}, {}
        cols = np.arange(len(keys))
        for im, mode in enumerate(modes):
            active = im * chosen
            plant = table[active, orientation, cols]
            warn = broken[active, orientation, cols]
            results[mode], flags[mode] = aggregate(*boot.evaluate(side, plant[:, pair_track]))
            results[mode].update(average_flagged_tracks=warn.sum(1).mean(),
                                 max_flagged_tracks=int(warn.sum(1).max()),
                                 affected_trials=int(warn.any(1).sum()))
        results['full_minus_timed'] = contrast(flags['full'], flags['timed'])
        out[str(share)] = results
    return out


def slope(w, z, side, weights=1):
    x = weights*abs(z)
    wbar = (x*w).sum(-1, keepdims=True) / x.sum(-1, keepdims=True)
    diff = w-wbar
    return (weights*side*z*diff).sum(-1) / (x*diff**2).sum(-1)


def timing_check(cases, calls, lengths, w, z, side, weeks):
    years = np.array([c.year for c in cases])
    effect = slope(w, z, side)
    p_season = {str(y): slope(w[years==y], z[years==y], side[years==y])
                for y in (2022, 2024)}
    book = Weeks(weeks, 4000)
    bootstrap = slope(w, z, side, book.freq[book.i].T)
    ci = np.quantile(bootstrap, [.025, .975])
    drops = [slope(w, z, side, weeks != j) for j in book.keys]
    group = defaultdict(set)
    rank, ordered = {}, {}
    for c in cases:
        key = c.year, lengths[c.name], len(calls[c.name])
        group[key].add(c.name)
        times = sorted((float(b['begin']), j) for j, b in calls[c.name])
        ordered[c.name] = [t for t, _ in times]
        rank[c.name, c.bout] = times.index((c.t, c.bout))
    gen = rng(2062)
    n = 1999
    shifts = {}
    for _ in range(n):
        for key in sorted(group):
            size = len(group[key])
            shifts.setdefault(key, []).append(gen.integers(1, size) if size > 1 else 0)
    shifted = np.zeros((n, len(cases)))
    single = 0
    for i, c in enumerate(cases):
        key = c.year, lengths[c.name], len(calls[c.name])
        files = sorted(group[key])
        single += int(len(files) == 1)
        j = rank[c.name, c.bout]
        t = np.array([ordered[name][j] for name in files])
        new = t[(files.index(c.name)+np.array(shifts[key])) % len(files)]
        shifted[:, i] = fraction(c.x, new)
    ref = slope(shifted, z, side)
    upper = (1 + int((ref >= effect).sum())) / (1 + n)
    return dict(slope=effect, season_slopes=p_season, week_ci=ci,
                leave_one_week=[min(drops), max(drops)], strata=len(group),
                singleton_files=sum(len(g)==1 for g in group.values()), singleton_pairs=single,
                transfer_n=n, transfer_mean=ref.mean(),
                transfer_ci=np.quantile(ref, [.025, .975]),
                transfer_at_least=int((ref >= effect).sum()), upper_rank=upper,
                motivates_test=bool(ci[0] > 0 and min(p_season.values()) > 0 and upper <= .025))


def audit(data):
    validate(data)
    cases, info, B, lengths, pool = assemble(data)
    w = np.array([fraction(c.x, c.t) for c in cases])
    z = np.array([c.z for c in cases])
    side = np.array([c.side for c in cases])
    weeks = np.array([c.week for c in cases])
    counts = Counter(weeks)
    major = min(counts, key=lambda x: (-counts[x], x))
    s, ci, ok = Weeks(weeks, 4000).evaluate(side, z)
    assert ok and round(float(s), 2) == 0
    base = dict(o_summary(cases, w, z, side), week_ci=ci,
                **stranger_reference(pool, cases, s))
    group = summary_tables(data, cases, w, z, side)
    report = dict(software=dict(python=sys.version.split()[0], numpy=np.__version__),
                  input_checks=8, sample=info, historical=base, by_year=group,
                  largest_week=dict(week=int(major), pairs=counts[major]))
    report['paired'] = pair_trials(cases, w, z, weeks, major)
    report['path_refit'] = track_trials(cases, side, weeks)
    report['observed_timing'] = timing_check(cases, B, lengths, w, z, side, weeks)
    return report


if __name__ == '__main__':
    result = audit(Path(sys.argv[1]).resolve())
    print(json.dumps(result, indent=2, default=lambda a: a.tolist(), allow_nan=False))
