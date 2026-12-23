"""Independent recount of faint-groups-plan.md. Reads pinned inputs; writes nothing."""
# Interpretation choices:
# - T-404's worksheet rows and alignment define the annotations, including unknown voices.
#   Its order defines clip order; T-124's full FILES defines the O/E and bootstrap population.
# - Pick count includes all spaced picks before row exclusion. Candidate thresholds are fixed
#   from the original recording and reused on injections, with T-404's inclusive peak height.
# - Noise rejection draws, strong-click median lag, and the 3+ click faint-half
#   population follow faint-groups-readings.md. Pulse windows are inclusive, clipped
#   at recording edges; ties in the peak/lag choose the earliest. Recall is pooled by coda.
# - Donors are ordered by click times, targets by T-124's listed starts, then gaps ascending.
#   The planted span means first through last planted click; the 10 ms pads are audio only.
#   Listed-start skips use strict endpoints; skips are exclusive in plan order. If a clip has
#   no eligible donor, its placements are counted separately as no donor.
# - T-738 means its full three-covariate fit (the headline model), not its post-hoc IPI-near
#   sensitivity. Duplicate flags are frozen on annotated rows; added rows have no IPI.

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import importlib.util
import math
from pathlib import Path
import random
import sys

import numpy as np
from scipy.signal import correlate, hilbert

SEED = 20261222
GAPS = (0.25, 0.75, 1.25, 1.75)
CLASSES = ('delayed copy', 'buzz-like', 'slow train', 'possible coda')
POSSIBLE = CLASSES[-1]
SKIPS = ('annotated row', 'intervening coda', 'donor within 3 s', 'outside recording', 'no donor')


def pinned(path, digest):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise SystemExit(f'SHA-256 mismatch: {path}')
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def classify(clicks, rows):
    first = clicks[0]
    need = max(3, len(clicks) - 1)
    for row in rows:
        if not first - 3 <= row[0] <= first:
            continue
        for anchor in clicks[:2]:
            for source in row:
                delay = anchor - source
                if 0 < delay <= 3 and sum(any(abs(t - delay - r) <= .001 for r in row)
                                          for t in clicks) >= need:
                    return CLASSES[0]
    median = np.median(np.diff(clicks))
    return CLASSES[1] if median < .05 else CLASSES[2] if median > .5 else POSSIBLE


def position(codas, starts, end):
    i = bisect_right(starts, end)
    if i == len(starts) or codas[i]['spk'] != 'W':
        return None
    gap = starts[i] - end
    return '0–2 s' if gap <= 2 else '2–4 s' if gap <= 4 else None


def pulse(y, rate, index):
    margin = round(.002 * rate)
    lo, hi = max(0, index - margin), min(len(y), index + margin + 1)
    if lo >= hi:
        return 0., 0
    peak = lo + int(np.argmax(np.abs(y[lo:hi])))
    half = round(.008 * rate)
    segment = y[max(0, peak - half):min(len(y), peak + half + 1)]
    e = np.abs(hilbert(segment.astype(np.float64)))
    e = np.maximum(e - np.median(e), 0)
    energy = e @ e
    if not energy or len(e) <= margin:
        return 0., 0
    correlation = correlate(e, e, method='fft')[len(e) - 1 + margin:len(e) + half]
    best = int(np.argmax(correlation))
    return correlation[best] / energy, best + margin


def noise_strengths(rng, y, rate, excluded):
    h = round(.010 * rate) + 1
    excluded = sorted([float('-inf'), *excluded, float('inf')])
    strengths = []
    while len(strengths) < 2000:
        index = rng.integers(h, len(y) - h)
        t = index / rate
        i = bisect_right(excluded, t)
        if min(t - excluded[i - 1], excluded[i] - t) >= .100:
            strength, lag = pulse(y, rate, index)
            if lag:
                strengths.append(strength)
    return strengths


def pulse_pass(values, s0, tolerance):
    lags = np.asarray([lag for strength, lag in values if strength >= s0 and lag > 0])
    return len(lags) >= 3 and np.count_nonzero(np.abs(lags - np.median(lags)) <= tolerance) >= 3


def overlap(a, b, c, d):
    return a <= d and c <= b


def injections(rec, y, limit, rows, donors, starts, rng, totals):
    rate, offset = rec.rate, rec.offset
    for coda in rec.codas:
        if coda['spk'] != 'W':
            continue
        w = coda['s']
        for gap in GAPS:
            tally = totals[gap]
            if not donors:
                tally['no donor'] += 1
                continue
            donor = rng.choice(donors)
            end = w - gap
            start = end - (donor[-1] - donor[0])
            i0 = round((donor[0] + offset - .01) * rate)
            i1 = round((donor[-1] + offset + .01) * rate)
            j0 = i0 + round((end + offset) * rate) - round((donor[-1] + offset) * rate)
            j1 = j0 + i1 - i0
            following = bisect_right(starts, end)
            if rec.marked((start, end)):
                tally['annotated row'] += 1
            elif following < len(starts) and starts[following] < w:
                tally['intervening coda'] += 1
            elif 0 <= start - donor[0] <= 3:
                tally['donor within 3 s'] += 1
            elif min(i0, j0) < 0 or max(i1, j1) > len(y):
                tally['outside recording'] += 1
            else:
                saved = rec.env[j0:j1].copy()
                rec.env[j0:j1] = np.abs(y[j0:j1] + y[i0:i1])
                try:
                    groups = rec.loose(limit, 1.)[0]
                finally:
                    rec.env[j0:j1] = saved
                tally['tested'] += 1
                tally['recovered'] += any(overlap(g[0], g[-1], start, end)
                                          and classify(g, rows) == POSSIBLE
                                          and position(rec.codas, starts, g[-1]) == '0–2 s'
                                          for g in groups)


def fraction(k, n):
    return f'{k}/{n} ({k/n:.6f})' if n else f'{k}/{n} (undefined)'


def scan(data, audio, recs, sig, gate):
    noise_rng = np.random.default_rng(SEED)
    donor_rng = random.Random(SEED)
    results, recall, totals = defaultdict(list), Counter(), defaultdict(Counter)
    searched = 0
    for name in audio.RECORDINGS:
        worksheet = audio.worksheet(data / 'S04' / f'{name}.xls')
        rec = audio.Recording(data, name, recs[name], worksheet, sig, True)
        audio.envelope.cache_clear()
        if rec.offset is None or sum(map(len, rec.other)) < 10:
            continue
        searched += 1
        rows = [clicks for _, _, clicks in worksheet]
        limit = np.percentile(rec.peaks([t for row in rec.other for t in row], rec.offset), 10)
        picks = rec.picks(limit)
        groups = rec.loose(limit, 1., picks)[0]
        y, rate = audio.band(rec.path)
        starts = [c['s'] for c in rec.codas]
        noise = noise_strengths(noise_rng, y, rate,
                                [*(picks + rec.offset), *(t + rec.offset for row in rows for t in row)])
        s0 = np.percentile(noise, 95)

        def passed(clicks):
            return pulse_pass([pulse(y, rate, round((t + rec.offset) * rate)) for t in clicks],
                              s0, .0002 * rate)

        eligible = [row for row in rec.other if len(row) >= 3]
        medians = [np.median(rec.peaks(row, rec.offset)) for row in eligible]
        faint = np.median(medians) if medians else float('nan')
        donors, local = [], Counter()
        for row, median in zip(eligible, medians):
            p = passed(row)
            local['all'] += 1
            local['all pass'] += p
            if median < faint:
                donors.append(row)
                local['faint'] += 1
                local['faint pass'] += p
        recall.update(local)
        for g in groups:
            kind = classify(g, rows)
            results[name].append((g, kind, None if gate else position(rec.codas, starts, g[-1]),
                                  False if gate or kind != POSSIBLE else passed(g)))
        if gate:
            print(f'{name}: threshold={limit:.6f} picks={len(picks)} s0={s0:.6f} '
                  f'recall all={fraction(local["all pass"], local["all"])} '
                  f'faint={fraction(local["faint pass"], local["faint"])}', flush=True)
        injections(rec, y, limit, rows, sorted(donors), starts, donor_rng, totals)
    return searched, results, recall, totals


def bootstrap(t124, obs, exp, sizes):
    rng = random.Random(1)
    draws, intervals = [], []
    for i in range(1, max(sizes) + 1):
        pick = [rng.choice(t124.FILES) for _ in t124.FILES]
        ratio = t124.ratio(obs, exp, pick, 'W')[2]
        if not math.isnan(ratio):
            draws.append(ratio)
        if i in sizes:
            ordered = sorted(draws)
            n = len(ordered)
            intervals.append((i, ordered[int(.025 * n)], ordered[int(.975 * n) - 1]))
    return intervals


def oe(t124, recs, groups, label):
    augmented = {name: sorted(rows + [{'s': g[0], 'd': g[-1] - g[0], 'spk': 'O', 'date': name[:6]}
                                      for g in groups.get(name, ())], key=lambda c: c['s'])
                 for name, rows in recs.items()}
    obs, exp = t124.per_recording(augmented, seed=0)
    o, e, ratio = t124.ratio(obs, exp, t124.FILES, 'W')
    intervals = bootstrap(t124, obs, exp, (2000, 20000))
    print(f'{label}: O={o} E={e:.6f} O/E={ratio:.6f}; ' + '; '.join(
        f'{n} draws [{lo:.6f}, {hi:.6f}]' for n, lo, hi in intervals))
    return intervals[-1][2]


def own_cycle(data, model, oc, groups):
    rows, sample, clip_of = model.worksheets(oc, data / 'S04')
    flagged = oc.flag_duplicates(rows, model.DATES)
    for name, candidates in groups.items():
        tag, _, clip = name.split('_')
        key = tag, int(clip)
        for g in candidates:
            line = len(clip_of) + 1
            times = [round(Fraction(str(t)), 12) for t in g]
            sample.append(model.make(oc, line, *key, times, 0))
            clip_of[line] = key
    ivs, _, ctx = oc.build(sample, model.DATES, flagged, censor_flags=True)
    other = {tag: oc.ends_index(c['group']) for tag, c in ctx.items()}
    own = {tag: sorted(r['end'] for r in c['group']
                      if r['focal'] == 1 and r['complete'] and r['line'] not in flagged)
           for tag, c in ctx.items()}
    model.report(oc, 'T-738 plus possible codas' if any(groups.values()) else 'T-738 annotated only', ivs, clip_of,
                 lambda iv: oc.design(iv, oc.risk_sets(iv), other, own), oc.FULL)


def self_test():
    assert classify([1., 1.1, 1.22, 1.4], [[0., .1, .22, .7]]) == CLASSES[0]
    assert classify([1., 1.1, 1.22, 1.4], [[0., .1, .25, .7]]) == POSSIBLE
    assert classify([1., 1.03, 1.06], []) == CLASSES[1]
    assert classify([1., 1.51, 2.02], []) == CLASSES[2]
    codas, starts = [{'spk': 'O'}, {'spk': 'W'}], [2., 4.]
    assert position(codas, starts, 1.) is None
    assert position(codas, starts, 2.) == '0–2 s'
    assert position(codas[1:], starts[1:], 0.) == '2–4 s'
    assert pulse_pass([(1., k) for k in (100, 102, 138, 140)], .8, 20)
    assert not pulse_pass([(1., k) for k in (100, 102, 104, 200, 300, 400)], .8, 20)
    assert not pulse_pass([(1., 100), (.7, 101), (1., 102)], .8, 20)
    y = np.zeros(4000)
    y[2000] = 1.
    y[2240] = .8
    strength, lag = pulse(y, 60000, 2000)
    assert strength > .4 and lag == 240
    assert pulse(np.zeros(4000), 60000, 2000) == (0., 0)
    print('self-checks passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    for flag in ('test', 'gate', 'score'):
        mode.add_argument(f'--{flag}', action='store_true')
    args = parser.parse_args()
    if args.test:
        return self_test()
    sys.dont_write_bytecode = True
    data = args.data.expanduser().resolve()
    audio = pinned(data / 't404/reply_gap_audio.py', '0824617bdb34dad21fd3d3140d626e234ea8aed9528f19b58cb90ef619469490')
    model = pinned(data / 't738/own_cycle_2018.py', '75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c')
    oc = model.load_t465(data / 't465')
    t124 = audio.load_t124(data / 't124')
    recs, _, sig = t124.read(data / 'S04')
    searched, results, recall, totals = scan(data, audio, recs, sig, args.gate)
    counts = Counter(kind for rows in results.values() for _, kind, _, _ in rows)
    print(f'searched={searched} candidates={sum(counts.values())}; ' + ', '.join(f'{k}={counts[k]}' for k in CLASSES))
    print(f'pooled recall all={fraction(recall["all pass"], recall["all"])} '
          f'faint={fraction(recall["faint pass"], recall["faint"])}')
    overall = sum(totals.values(), Counter())
    for label, tally in [*((f'{g:.6f}', totals[g]) for g in GAPS), ('overall', overall)]:
        print(f'injection {label}: {fraction(tally["recovered"], tally["tested"])}; skips '
              + ', '.join(f'{k}={tally[k]}' for k in SKIPS))
    if args.gate:
        return
    positions = Counter((kind, pos) for rows in results.values() for _, kind, pos, _ in rows)
    for kind in CLASSES:
        print(f'{kind}: ' + ', '.join(f'{pos}={positions[kind, pos]}' for pos in ('0–2 s', '2–4 s'))
              + f', no position={positions[kind, None]}')
    possible = {name: [g for g, k, _, _ in rows if k == POSSIBLE] for name, rows in results.items()}
    upper = oe(t124, recs, possible, 'primary possible codas')
    oe(t124, recs, {name: [g for g, _, _, _ in rows] for name, rows in results.items()}, 'all candidates')
    if recall['faint'] and recall['faint pass'] / recall['faint'] >= .7:
        oe(t124, recs, {name: [g for g, _, _, p in rows if p] for name, rows in results.items()},
           'possible codas with pulse structure')
    else:
        print('possible codas with pulse structure: not used (faint recall below 0.700000)')
    own_cycle(data, model, oc, possible)
    recovered = overall['tested'] and overall['recovered'] / overall['tested'] >= .8
    print('Decision: ' + ('faint groups could explain it' if upper >= 1 else
                         'faint groups do not explain the 2018 shortage' if recovered else 'not informative'))


if __name__ == '__main__':
    main()
