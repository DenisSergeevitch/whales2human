#!/usr/bin/env python3
"""Independent recount of the frozen S04 own-cycle holdout."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import exp, fsum, log, log1p, sqrt
from pathlib import Path
from random import Random
from statistics import median

import xlrd


S = 10**22
CLIPS = {
    'sw140a': (2, 3, 15, 16),
    'sw140b': (11, 12, 13, 14, 25, 27),
    'sw143a': tuple(range(1, 10)),
}
SAMPLE = tuple((tag, clip) for tag, clips in CLIPS.items() for clip in clips)
EXTRA = (7, 8, 19, 21, 26, 28, 30, 31, 33, 36, 38)
DATE = {'sw140a': '2018-05-20', 'sw140b': '2018-05-20', 'sw143a': '2018-05-23'}
REASONS = ('focal unknown', 'unknown end', 'duplicate flag', 'own overlap',
           'origin blocked', 'no follow-up', 'retained')
ROTATIONS = 499


@dataclass(frozen=True)
class Row:
    clip: tuple
    line: int
    focal: int | None
    ipi: Fraction | None
    start: int
    reach: int
    n: int
    gaps: tuple
    complete: bool


@dataclass(frozen=True)
class Interval:
    clip: tuple
    cluster: int
    origin: int
    duration: int
    event: bool


def load(root):
    here = Path(__file__).parent
    hashes = [{name: digest for digest, name in
               (line.split() for line in (here / file).read_text().splitlines())}
              for file in ('inputs.sha256', 'sensor-shape.sha256')]
    clips = sorted((*SAMPLE, *(('sw140b', n) for n in EXTRA)))
    payload = {}
    for tag, clip in clips:
        name = f'{tag}_Coda_{clip}.xls'
        key = f'S04/{name}'
        data = (root / key).read_bytes()
        expected = hashes[1][name] if tag == 'sw140b' and clip in (19, 21, 26) else hashes[0][key]
        if sha256(data).hexdigest() != expected:
            raise ValueError(f'worksheet hash mismatch: {key}')
        payload[tag, clip] = data

    rows = []
    for key, data in payload.items():
        sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
        for cells in sheet.get_rows():
            clicks = [int(round(Fraction(repr(c.value)), 12) * S) + key[1] * 10000 * S
                      for c in cells[4:] if c.ctype == xlrd.XL_CELL_NUMBER]
            if len(clicks) < 2:
                continue
            gaps = tuple(b - a for a, b in zip(clicks, clicks[1:]))
            known = next((i + 1 for i, g in enumerate(gaps) if g <= 0), len(clicks))
            focal = cells[1].value
            focal = int(focal) if focal in (0, 1, '0', '1') else None
            ipi = cells[3].value
            rows.append(Row(key, len(rows) + 1, focal,
                            Fraction(str(ipi)) if ipi != '' else None,
                            clicks[0], clicks[known - 1], len(clicks), gaps,
                            len(clicks) <= 40 and known == len(clicks)))
    return rows


def duplicate_flags(rows):
    by_date_count = defaultdict(list)
    for row in rows:
        by_date_count[DATE[row.clip[0]], row.n].append(row)
    flags = set()
    for group in by_date_count.values():
        for row in group:
            if row.focal != 1:
                continue
            for other in group:
                if row.clip[0] != other.clip[0] and all(
                    abs(x - y) <= S // 500 for x, y in zip(row.gaps, other.gaps)
                ):
                    flags.update((row.line, other.line))
    return flags


def cluster_rows(rows):
    clusters = []
    for tag in sorted(CLIPS):
        ordered = sorted((r for r in rows if r.clip[0] == tag), key=lambda r: (r.start, r.line))
        for row in ordered:
            if not clusters or clusters[-1][2][0].clip[0] != tag or row.start > clusters[-1][1] + 30*S:
                clusters.append((row.start, row.reach, [row]))
            else:
                start, reach, group = clusters[-1]
                assert group[0].clip == row.clip
                group.append(row)
                clusters[-1] = (start, max(reach, row.reach), group)
    return clusters


def select(rows, clusters, flags):
    reasons = Counter()
    intervals = []
    for tag in CLIPS:
        tagged = [r for r in rows if r.clip[0] == tag]
        if all(r.focal is None for r in tagged):
            reasons['focal unknown'] += len(tagged)
            continue
        wearers = sorted((r for r in tagged if r.focal == 1), key=lambda r: (r.start, r.line))
        flagged = [r for r in tagged if r.line in flags]
        home = {r.line: (i, end) for i, (_, end, g) in enumerate(clusters)
                for r in g if r.focal == 1 and r.clip[0] == tag}
        blocked = [r.reach for r in tagged if r.focal == 0 and not r.complete]
        for row, target in zip(wearers, [*wearers[1:], None]):
            e = row.reach
            cluster, end = home[row.line]
            if not row.complete:
                reason = 'unknown end'
            elif any(r.start <= e and r.reach >= e - 60*S for r in flagged):
                reason = 'duplicate flag'
            elif target and target.start <= e:
                reason = 'own overlap'
            elif any(b <= e <= b + 7*S for b in blocked):
                reason = 'origin blocked'
            else:
                stop = min(end, e + 60*S)
                event = bool(target and home[target.line][0] == cluster and target.start <= stop)
                if event:
                    stop = target.start
                censor = min((t for t in (*blocked, *(r.start for r in flagged)) if t > e), default=None)
                if censor is not None and censor <= stop:
                    stop, event = censor, False
                if stop == e:
                    reason = 'no follow-up'
                else:
                    assert stop > e and stop - e <= 60*S
                    reason = 'retained'
                    intervals.append(Interval(row.clip, cluster, e, stop-e, event))
            reasons[reason] += 1
    assert sum(reasons.values()) == sum(r.focal == 1 for r in rows) + reasons['focal unknown']
    assert reasons['retained'] == len(intervals)
    return intervals, reasons


def rotation(clusters, rng):
    ends = defaultdict(list)
    for start, end, rows in clusters:
        length = end - start
        offset = rng.randrange(1000000) * (length // 1000000) if length else 0
        assert length % 1000000 == 0
        for row in rows:
            if row.focal == 0 and row.complete:
                shift = offset - length if row.start + offset >= end else offset
                ends[row.clip[0]].append(row.reach + shift)
    return {tag: sorted(ends[tag]) for tag in CLIPS}


def cue(ends, t, narrow=False):
    if narrow:
        return int(bisect_left(ends, t - S//4) > bisect_left(ends, t - 2*S))
    return int(bisect_right(ends, t) > bisect_right(ends, t - 2*S))


def observed_history(rows, flags, near):
    others, wearer = defaultdict(list), defaultdict(list)
    for r in rows:
        if r.complete:
            if r.focal == 0:
                others[r.clip[0]].append(r)
            elif r.focal == 1 and r.line not in flags:
                wearer[r.clip[0]].append(r.reach)
    ends = {tag: sorted(r.reach for r in others[tag]) for tag in CLIPS}
    worn = {tag: sorted(wearer[tag]) for tag in CLIPS}
    cues = {}
    for clip in SAMPLE:
        tag = clip[0]
        ipis = [r.ipi for r in rows if r.clip[0] == tag and r.clip != clip
                and r.focal == 1 and r.ipi is not None] if near else []
        if len(ipis) < 10:
            cues[clip] = ends[tag]
        else:
            signature = median(ipis)
            cues[clip] = sorted(r.reach for r in others[tag]
                                if r.ipi is None or abs(r.ipi - signature) > Fraction(1, 10))
    return ends, worn, cues, others


def risk_sets(intervals, events, local=False):
    return [[(j, item, item.origin + case.duration) for j, item in enumerate(intervals)
             if item.clip[0] == case.clip[0] and item.duration >= case.duration
             and (not local or item.cluster == case.cluster)]
            for _, case in events]


def design(events, risks, ends, worn, cues=None, running=None, narrow=False):
    data = []
    for (event_id, case), risk in zip(events, risks):
        tag = case.clip[0]
        other, own = ends[tag], worn[tag]
        members = []
        for j, item, t in risk:
            x = (cue(other if cues is None else cues[item.clip], t, narrow),
                 log1p(bisect_right(other, t - 2*S) - bisect_right(other, t - 60*S)),
                 log1p(bisect_right(own, t) - bisect_right(own, t - 60*S)))
            if running is not None:
                x += (int(any(r.start <= t < r.reach for r in running[tag])),)
            members.append((item.clip, x))
            if j == event_id:
                case_x = x
        data.append((case.clip, case_x, members))
    return data


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def solve(matrix, rhs):
    augmented = [row + [value] for row, value in zip(matrix, rhs)]
    for i, row in enumerate(augmented):
        pivot = row[i]
        for j in range(i, len(row)):
            row[j] /= pivot
        for k, other in enumerate(augmented):
            if k != i:
                scale = other[i]
                for j in range(i, len(row)):
                    other[j] -= scale * row[j]
    return [row[-1] for row in augmented]


def grouped(data, keep=lambda clip: True, base=False):
    return [(x[1:] if base else x,
             Counter(v[1:] if base else v for clip, v in members if keep(clip)))
            for case, x, members in data if keep(case)]


def fit(data, p):
    beta = [0.] * p
    for _ in range(100):
        grad = [-b for b in beta]
        info = [[float(i == j) for j in range(p)] for i in range(p)]
        cache = {}
        for case, risk in data:
            weighted = []
            for x, n in risk.items():
                if x not in cache:
                    cache[x] = exp(dot(x, beta))
                weighted.append((x, n * cache[x]))
            total = sum(v for _, v in weighted)
            means = [sum(v*x[i] for x, v in weighted)/total for i in range(p)]
            for i in range(p):
                grad[i] += case[i] - means[i]
                for j in range(i+1):
                    covariance = sum(v*x[i]*x[j] for x, v in weighted)/total - means[i]*means[j]
                    info[i][j] += covariance
                    if j != i:
                        info[j][i] += covariance
        step = solve(info, grad)
        beta = [b+d for b, d in zip(beta, step)]
        if max(map(abs, step)) < 1e-10:
            return beta
    raise RuntimeError('Newton fit did not converge in 100 iterations')


def likelihood(case, risk, beta):
    return dot(case, beta) - log(sum(n*exp(dot(x, beta)) for x, n in risk.items()))


def jackknife(data, beta, p):
    clips = sorted({clip for clip, _, _ in data})
    leave_one = [fit(grouped(data, lambda c: c != omit), p)[0] for omit in clips]
    mean = fsum(leave_one)/len(clips)
    se = sqrt((len(clips)-1)/len(clips) * fsum((v-mean)**2 for v in leave_one))
    return exp(beta - 1.96*se), exp(beta + 1.96*se)


def held_out(data):
    gains = {}
    for date in sorted(set(DATE.values())):
        train = lambda c: DATE[c[0]] != date
        test = lambda c: DATE[c[0]] == date
        full, base = fit(grouped(data, train), 3), fit(grouped(data, train, True), 2)
        contrasts = [likelihood(x, r, full) - likelihood(y, s, base)
                     for (x, r), (y, s) in zip(grouped(data, test), grouped(data, test, True))]
        gains[date] = (fsum(contrasts), len(contrasts))
    return gains


def show_counts(rows, flags, intervals, events, clusters, reasons, expectation):
    print(f'worksheets={len(SAMPLE)+len(EXTRA)} sample={len(SAMPLE)} flags_only={len(EXTRA)}')
    print(f'rows={len(rows)} flags={len(flags)} clusters={len(clusters)}')
    for label, selection in [('sample', [r for r in rows if r.clip in SAMPLE]),
                             ('flags_only', [r for r in rows if r.clip not in SAMPLE])]:
        print(f'{label} rows={len(selection)} wearer={sum(r.focal == 1 for r in selection)} '
              f'other={sum(r.focal == 0 for r in selection)} unknown={sum(r.focal is None for r in selection)} '
              f'flags={sum(r.line in flags for r in selection)}')
    for reason in REASONS:
        print(f'{reason}: {reasons[reason]}')
    print(f'candidates={sum(reasons.values())} intervals={len(intervals)} events={len(events)} '
          f'censored={len(intervals)-len(events)}')
    for key, values in ((lambda c: c[0], CLIPS), (lambda c: DATE[c[0]], sorted(set(DATE.values()))),
                        (lambda c: c, SAMPLE)):
        for label in values:
            count = sum(key(i.clip) == label for i in intervals)
            starts = sum(key(i.clip) == label for _, i in events)
            nclusters = sum(key(g[0].clip) == label for _, _, g in clusters)
            name = f'{label[0]}:{label[1]}' if isinstance(label, tuple) else label
            print(f'{name} intervals={count} events={starts} clusters={nclusters}')
    print(f'E_rot={expectation:.6f}')
    print(f'evidence floor: {"pass" if len(events) >= 100 and expectation >= 30 else "fail"} '
          '(events >= 100 and E_rot >= 30)')


def parts(data):
    return [(x[0], sum(v[0] for _, v in risk)/len(risk)) for _, x, risk in data]


def score(rows, flags, intervals, events, risks, worn, rotated, counts, hits):
    ends, _, cues, others = observed_history(rows, flags, False)
    data = design(events, risks, ends, worn)
    beta = fit(grouped(data), 3)
    lo, hi = jackknife(data, beta[0], 3)
    rotation_beta = [fit(grouped(design(events, risks, ends_r, worn)), 3)[0] for ends_r in rotated]
    p_lower = (1 + sum(b <= beta[0] for b in rotation_beta))/(ROTATIONS+1)
    p_upper = (1 + sum(b >= beta[0] for b in rotation_beta))/(ROTATIONS+1)
    pair = parts(data)
    observed = sum(o for o, _ in pair)
    own = fsum(a for _, a in pair)
    rot = sum(counts)/ROTATIONS
    premise_p = (1 + sum(n <= observed for n in counts))/(ROTATIONS+1)
    by_clip = {clip: [] for clip in SAMPLE}
    for ((_, event), (o, a), n) in zip(events, pair, hits):
        r = n/ROTATIONS
        d = o - 2*a + r
        by_clip[event.clip].append((o, a, r, d))
        print(f'event {event.clip[0]}:{event.clip[1]} origin={event.origin} elapsed={event.duration} '
              f'O_i={o:.6f} E_own_i={a:.6f} E_rot_i={r:.6f} Delta_i={d:.6f}')
    delta_clip = {c: fsum(d for _, _, _, d in values) for c, values in by_clip.items()}
    delta = fsum(delta_clip.values())
    assert abs(delta - (observed - 2*own + rot)) < 1e-10
    rng = Random(20261222)
    pool = [delta_clip[c] for c in SAMPLE]
    samples = sorted(fsum(pool[rng.randrange(len(pool))] for _ in pool) for _ in range(2000))
    dlo, dhi = samples[50], samples[1949]
    date_delta = []
    for key, labels in ((lambda c: c[0], CLIPS), (lambda c: DATE[c[0]], sorted(set(DATE.values())))):
        for label in labels:
            count = sum(key(i.clip) == label for i in intervals)
            subset = [v for clip, values in by_clip.items() if key(clip) == label for v in values]
            sums = [fsum(v[i] for v in subset) for i in range(4)]
            if label in DATE.values():
                date_delta.append(sums[-1])
            o, a, r, d = sums
            print(f'{label} intervals={count} events={len(subset)} O={o:.6f} '
                  f'E_own={a:.6f} E_rot={r:.6f} Delta={d:.6f}')
    if observed >= rot or premise_p > .05:
        reading = 'no 2018 shortage against rotations under this definition'
    elif dlo > 0 and all(d >= 0 for d in date_delta):
        reading = 'mostly the own pause'
    elif dhi < 0 and all(d < 0 for d in date_delta):
        reading = 'mostly not the own pause'
    else:
        reading = 'share undetermined'
    share = (rot-own)/(rot-observed) if rot != observed else float('nan')
    print(f'O={observed:.6f} E_own={own:.6f} E_rot={rot:.6f} '
          f'O/E_own={observed/own:.6f} O/E_rot={observed/rot:.6f}')
    print(f'Delta={delta:.6f} clip_bootstrap=[{dlo:.6f}, {dhi:.6f}] own_share={share:.6f} '
          f'premise_p={premise_p:.6f} reading={reading}')
    print(f'beta_cue={beta[0]:.6f} beta_a={beta[1]:.6f} beta_w={beta[2]:.6f} '
          f'HR={exp(beta[0]):.6f} clip_jackknife=[{lo:.6f}, {hi:.6f}] '
          f'p_lower={p_lower:.6f} p_upper={p_upper:.6f}')
    gains = held_out(data)
    gain = fsum(s for s, _ in gains.values())/len(events)
    date_beta = {}
    for date, (s, n) in gains.items():
        date_beta[date] = fit(grouped(data, lambda c: DATE[c[0]] == date), 3)[0]
        print(f'{date} held_out_gain={s/n:.6f} scored={n >= 10} beta_cue={date_beta[date]:.6f}')
    dominant = max(gains, key=lambda date: gains[date][1])
    without = fit(grouped(data, lambda c: DATE[c[0]] != dominant), 3)[0]
    print(f'held_out_gain={gain:.6f} without_date={dominant} beta_cue={without:.6f}')
    scored = [s for s, n in gains.values() if n >= 10]
    if len(events) < 100 or rot < 30:
        verdict = 'evidence gap'
    elif beta[0] < 0 and p_lower <= .05 and gain > 0 and scored and 2*sum(s > 0 for s in scored) >= len(scored) and without < 0:
        verdict = 'supported (waiting)'
    elif (beta[0] >= 0 and all(b >= 0 for b in date_beta.values()) and lo > .70) or (beta[0] > 0 and p_upper <= .05):
        verdict = 'refuted'
    else:
        verdict = 'inconclusive'
    print(f'residual verdict={verdict}')

    _, _, cues, _ = observed_history(rows, flags, True)
    local = risk_sets(intervals, events, local=True)
    for label, risk, narrow, running, ipi in (
        ('narrow', risks, True, None, None),
        ('running', risks, False, others, None),
        ('IPI-near removed', risks, False, None, cues),
        ('all three', risks, True, others, cues),
        ('same-cluster', local, False, None, None),
    ):
        variant = design(events, risk, ends, worn, ipi, running, narrow)
        p = 3 + (running is not None)
        b = fit(grouped(variant), p)[0]
        lower, upper = jackknife(variant, b, p)
        variant_parts = parts(variant)
        print(f'{label}: O={sum(o for o, _ in variant_parts):.6f} '
              f'E_own={fsum(a for _, a in variant_parts):.6f} HR={exp(b):.6f} '
              f'clip_jackknife=[{lower:.6f}, {upper:.6f}]')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--gate', action='store_true')
    args = parser.parse_args()

    assert cue([0], 0) == 1 and cue([0], 2*S) == 0 and cue([1], 0) == 0
    assert cue([0], S//4, True) == 0 and cue([0], 2*S, True) == 1
    all_rows = load(args.root)
    flags = duplicate_flags(all_rows)
    rows = [r for r in all_rows if r.clip in SAMPLE]
    clusters = cluster_rows(rows)
    intervals, reasons = select(rows, clusters, flags)
    events = [(j, i) for j, i in enumerate(intervals) if i.event]
    rng = Random(20261221)
    counts, hits, rotated = [], [0]*len(events), []
    for _ in range(ROTATIONS):
        ends = rotation(clusters, rng)
        n = 0
        for idx, (_, i) in enumerate(events):
            z = cue(ends[i.clip[0]], i.origin + i.duration)
            hits[idx] += z
            n += z
        counts.append(n)
        if not args.gate:
            rotated.append(ends)
    show_counts(all_rows, flags, intervals, events, clusters, reasons, sum(counts)/ROTATIONS)
    if not args.gate:
        _, worn, _, _ = observed_history(rows, flags, False)
        score(rows, flags, intervals, events, risk_sets(intervals, events), worn, rotated, counts, hits)


if __name__ == '__main__':
    main()
