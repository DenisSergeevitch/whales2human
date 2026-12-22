#!/usr/bin/env python3
"""Independent recount of the S04 faint-coda and previous-gap robustness arms."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import file_digest
from math import exp, fsum, lcm, log, log1p, sqrt
from pathlib import Path
from random import Random

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, find_peaks, sosfiltfilt


S = 10**22  # T-738 model units, including six digits for exact rotation offsets
RATE = 60000
A = lcm(10**12, RATE)  # Audio comparisons: both worksheet and sample times are exact.
STEP = A // RATE
SAMPLE = tuple((tag, c) for tag, clips in (
    ('sw140a', (2, 3, 15, 16)), ('sw140b', (11, 12, 13, 14, 25, 27)),
    ('sw143a', range(1, 10)),
) for c in clips)
EXTRA = tuple(('sw140b', c) for c in (7, 8, 19, 21, 26, 28, 30, 31, 33, 36, 38))
DATE = {'sw140a': '2018-05-20', 'sw140b': '2018-05-20', 'sw143a': '2018-05-23'}
ROTATIONS = 499


@dataclass(frozen=True)
class Annotation:
    focal: int | None
    clicks: tuple
    ipi: Fraction | None


@dataclass(frozen=True)
class Row:
    clip: tuple
    line: int
    focal: int | None
    ipi: Fraction | None
    start: int
    reach: int
    gaps: tuple
    complete: bool


@dataclass(frozen=True)
class Interval:
    clip: tuple
    cluster: int
    origin: int
    duration: int
    event: bool
    previous: int | None


def name(clip):
    return f'{clip[0]}_Coda_{clip[1]}'


def verify_inputs(root):
    here = Path(__file__).parent
    hashes = [{path: digest for digest, path in
               (line.split() for line in (here / file).read_text().splitlines())}
              for file in ('inputs.sha256', 'sensor-shape.sha256', 'may-audio.sha256')]
    for suffix, clips in (('xls', sorted(SAMPLE + EXTRA)), ('flac', SAMPLE)):
        for clip in clips:
            base = f'{name(clip)}.{suffix}'
            path = f'S04/{base}'
            if suffix == 'flac':
                expected = hashes[2][path]
            elif clip in (('sw140b', 19), ('sw140b', 21), ('sw140b', 26)):
                expected = hashes[1][base]
            else:
                expected = hashes[0][path]
            with (root / path).open('rb') as stream:
                if file_digest(stream, 'sha256').hexdigest() != expected:
                    raise ValueError(f'checksum mismatch: {path}')


def make(clip, line, focal, times, ipi=None):
    shift = clip[1] * 10000 * S
    clicks = [shift + int(round(t, 12) * S) for t in times]
    gaps = tuple(b - a for a, b in zip(clicks, clicks[1:]))
    stop = next((i for i, gap in enumerate(gaps) if gap <= 0), len(clicks) - 1)
    return Row(clip, line, focal, ipi, clicks[0], clicks[stop], gaps,
               stop == len(clicks) - 1 and len(clicks) <= 40)


def load(root):
    annotations, rows = {}, []
    for clip in sorted(SAMPLE + EXTRA):
        sheet = xlrd.open_workbook(str(root / 'S04' / f'{name(clip)}.xls')).sheet_by_index(0)
        annotations[clip] = []
        for cells in sheet.get_rows():
            times = tuple(round(Fraction(repr(c.value)), 12) for c in cells[4:]
                          if c.ctype == xlrd.XL_CELL_NUMBER)
            if not times:
                continue
            focal = cells[1].value
            focal = int(focal) if focal in (0, 1, '0', '1') else None
            ipi = cells[3].value
            ipi = Fraction(str(ipi)) if ipi != '' else None
            annotations[clip].append(Annotation(focal, tuple(int(t * A) for t in times), ipi))
            if len(times) >= 2:
                rows.append(make(clip, len(rows) + 1, focal, times, ipi))
    assert len(rows) == 847
    return annotations, rows


def waveform(root, clip):
    wave, rate = sf.read(root / 'S04' / f'{name(clip)}.flac')
    assert rate == RATE
    if wave.ndim == 2:
        wave = wave.mean(axis=1)
    y = sosfiltfilt(butter(4, (2000, 24000), fs=rate, btype='bandpass', output='sos'), wave)
    y = y.astype(np.float32)
    return np.abs(y, out=y)


def envelope(y, centers):
    # Only the needed values of the running maximum, with a clipped inclusive window.
    radius = round(.002 * RATE)
    return np.array([y[max(0, i - radius):max(0, min(len(y), i + radius + 1))].max(initial=0)
                     for i in centers], dtype=np.float32)


def unmarked_groups(picks, marks):
    pad = A // 20
    spans = [(min(r.clicks) - pad, max(r.clicks) + pad) for r in marks if len(r.clicks) >= 2]
    keep = np.ones(len(picks), dtype=bool)
    for start, end in spans:
        lo = picks.searchsorted(-(-start // STEP))
        hi = picks.searchsorted(end // STEP, side='right')
        keep[lo:hi] = False
    clicks = picks[keep]
    if not len(clicks):
        return 0, []
    scaled = clicks * STEP
    starts = np.sort([start for start, _ in spans])
    # Since both endpoints survived, a widened span starting between them also ends there.
    intervening = starts.searchsorted(scaled[1:]) > starts.searchsorted(scaled[:-1], side='right')
    splits = np.flatnonzero((np.diff(clicks) > RATE) | intervening) + 1
    groups = [g for g in np.split(clicks, splits) if 3 <= len(g) <= 15 and g[-1] - g[0] <= 3 * RATE]
    return len(clicks), groups


def detect(y, threshold, marks):
    picks, _ = find_peaks(y, height=threshold, distance=round(.030 * RATE))
    unmarked, groups = unmarked_groups(picks, marks)
    return len(picks), unmarked, [(tuple(int(i) for i in g), float(np.median(envelope(y, g))))
                                 for g in groups]


def echo(group, marks):
    needed = (4 * len(group) + 4) // 5
    margin = A // 500
    for mark in marks:
        clicks = sorted(mark.clicks)
        left = group[0] - A - margin
        right = group[-1] + margin
        clicks = clicks[bisect_left(clicks, left):bisect_right(clicks, right)]
        for lag in {p - click for p in group for click in clicks if 0 < p - click <= A}:
            if sum(bisect_right(clicks, p - lag + margin) > bisect_left(clicks, p - lag - margin)
                   for p in group) >= needed:
                return True
    return False


def gaps(clicks):
    return tuple(b - a for a, b in zip(clicks, clicks[1:]))


def repertoire(group, references):
    observed = gaps(group)
    return any(len(pattern) == len(observed) and
               all(4 * abs(x - y) <= max(y, 4 * (3 * A // 100)) for x, y in zip(observed, pattern))
               for pattern in references)


def audio_pass(root, annotations):
    by_count = defaultdict(list)
    for clip in SAMPLE:
        for mark in annotations[clip]:
            by_count[len(mark.clicks)].append((mark, gaps(mark.clicks)))

    records = {}
    for tag in DATE:
        marks_by_clip = {c: annotations[c] for c in SAMPLE if c[0] == tag}
        local, detections = {}, {}
        for clip, marks in marks_by_clip.items():
            y = waveform(root, clip)
            local[clip] = [envelope(y, (round(Fraction(t, STEP)) for r in marks if r.focal == focal
                                        for t in r.clicks)) for focal in (1, 0)]
            if len(local[clip][1]) >= 20:
                tf = np.percentile(local[clip][1], 10, method='linear')
                detections[clip] = detect(y, tf, marks)
            del y
        pool = tuple(np.concatenate(amps) for amps in zip(*local.values()))
        for clip, marks in marks_by_clip.items():
            (tw, tsw), (tf, tsf) = ((np.percentile(amps if len(amps) >= 20 else pooled, 10, method='linear'),
                                    'recording' if len(amps) >= 20 else 'tag-pool')
                                   for amps, pooled in zip(local[clip], pool))
            tw *= .5
            n, unmarked, groups = (detections[clip] if clip in detections else
                                   detect(waveform(root, clip), tf, marks))
            faint = [idx for idx, amp in groups if amp < tw]
            screens = []
            for idx in faint:
                click_times = tuple(i * STEP for i in idx)
                screens.append((idx, echo(click_times, marks), repertoire(
                    click_times, (pattern for _, pattern in by_count[len(idx)]))))
            valid = [idx for idx, e, r in screens if not e and r]
            records[clip] = (tw, tsw, tf, tsf, n, unmarked, len(groups), faint, screens, valid)
    return records, by_count


def added_rows(records, key, start):
    return [make(clip, line, 0, (Fraction(i, RATE) for i in idx))
            for line, (clip, idx) in enumerate(((clip, idx) for clip in SAMPLE
                                                for idx in records[clip][key]), start + 1)]


def duplicate_flags(rows):
    by_date_count = defaultdict(list)
    for row in rows:
        by_date_count[DATE[row.clip[0]], len(row.gaps)].append(row)
    flags = set()
    for group in by_date_count.values():
        for row in group:
            if row.focal == 1:
                for other in group:
                    if row.clip[0] != other.clip[0] and all(abs(x - y) <= S // 500
                                                           for x, y in zip(row.gaps, other.gaps)):
                        flags.update((row.line, other.line))
    return flags


def cohort(rows, flags, omit=None):
    clusters, intervals = [], []
    for clip in SAMPLE:
        if clip == omit:
            continue
        ordered = sorted((r for r in rows if r.clip == clip), key=lambda r: (r.start, r.line))
        first_cluster = len(clusters)
        for row in ordered:
            if len(clusters) == first_cluster or row.start > clusters[-1][1] + 30 * S:
                clusters.append((row.start, row.reach, [row]))
            else:
                start, reach, group = clusters[-1]
                group.append(row)
                clusters[-1] = (start, max(reach, row.reach), group)
        home = {r.line: (i, end) for i in range(first_cluster, len(clusters))
                for end, group in [clusters[i][1:]] for r in group if r.focal == 1}
        wearers = [r for r in ordered if r.focal == 1]
        flagged = [r for r in ordered if r.line in flags]
        blocked = [r.reach for r in ordered if r.focal == 0 and not r.complete]
        for prev, row, target in zip([None, *wearers], wearers, [*wearers[1:], None]):
            e = row.reach
            if (not row.complete or any(r.start <= e and r.reach >= e - 60 * S for r in flagged)
                    or (target and target.start <= e) or any(b <= e <= b + 7 * S for b in blocked)):
                continue
            cluster, end = home[row.line]
            stop = min(end, e + 60 * S)
            event = bool(target and home[target.line][0] == cluster and target.start <= stop)
            if event:
                stop = target.start
            censor = min((t for t in (*blocked, *(r.start for r in flagged)) if t > e), default=None)
            if censor is not None and censor <= stop:
                stop, event = censor, False
            if stop > e:
                previous = row.start - prev.reach if prev and prev.complete and row.start > prev.reach else None
                intervals.append(Interval(clip, cluster, e, stop - e, event, previous))
    return clusters, intervals


def levels(intervals):
    known = sorted(i.previous for i in intervals if i.previous is not None)
    return (known[len(known) // 3], known[2 * len(known) // 3]) if known else ()


def level(interval, cuts):
    return 3 if interval.previous is None else bisect_left(cuts, interval.previous)


def gate(records, marks, patterns, primary, arm_a):
    totals = np.zeros(9, dtype=int)
    for clip in SAMPLE:
        tw, tsw, tf, tsf, picks, unmarked, groups, faint, screened, valid = records[clip]
        echos = sum(e for _, e, _ in screened)
        rhythms = sum(r for _, _, r in screened)
        both = sum(e and r for _, e, r in screened)
        counts = picks, unmarked, groups, len(faint), groups - len(faint), echos, rhythms, both, len(valid)
        totals += counts
        print(f'{name(clip)} T_w={tw:.9g} ({tsw}) T_f={tf:.9g} ({tsf}) {format_counts(counts)}')
    print(f'Total {format_counts(totals)}')
    n = echos = rhythms = 0
    for clip in SAMPLE:
        for r in marks[clip]:
            if r.focal != 0 or len(r.clicks) < 2:
                continue
            n += 1
            echos += echo(r.clicks, (other for other in marks[clip] if other is not r))
            rhythms += repertoire(r.clicks, (pattern for other, pattern in patterns[len(r.clicks)]
                                             if other is not r))
    print(f'Annotated other-voice rows: echo={echos}/{n} repertoire={rhythms}/{n}')
    for label, intervals in (('Primary', primary), ('Arm A', arm_a)):
        cuts = levels(intervals)
        counts = Counter(level(i, cuts) for i in intervals)
        print(f'{label} previous gap cuts (s)=' + ','.join(f'{c / S:.12f}' for c in cuts)
              + ' level counts (0/1/2/3)=' + '/'.join(str(counts[k]) for k in range(4)))


def format_counts(counts):
    labels = ('picks', 'unmarked_picks', 'unmarked_groups', 'faint', 'loud', 'echo', 'repertoire',
              'both_screens', 'validated')
    return ' '.join(f'{key}={value}' for key, value in zip(labels, counts))


def risk_sets(intervals, mode, cuts):
    strata = defaultdict(list)
    assignments = []
    for j, i in enumerate(intervals):
        key = (i.clip[0],)
        if mode == 'cluster':
            key += (i.cluster,)
        if mode != 'tag':
            key += (level(i, cuts),)
        strata[key].append((j, i))
        assignments.append(key)
    return [(j, case, [(k, i.origin + case.duration) for k, i in strata[assignments[j]]
                       if i.duration >= case.duration]) for j, case in enumerate(intervals) if case.event]


def history(rows, flags, clusters=None, rng=None):
    times = {tag: [] for tag in DATE}
    if clusters is None:
        for row in rows:
            if row.focal == 1 and row.complete and row.line not in flags:
                times[row.clip[0]].append(row.reach)
    else:
        for start, end, group in clusters:
            length = end - start
            offset = rng.randrange(1000000) * (length // 1000000) if rng is not None and length else 0
            assert length % 1000000 == 0
            for row in group:
                if row.focal == 0 and row.complete:
                    shift = offset - length if rng is not None and row.start + offset >= end else offset
                    times[row.clip[0]].append(row.reach + shift)
    return {tag: sorted(values) for tag, values in times.items()}


def design(risk, ends, worn):
    data = []
    for event_id, case, members in risk:
        tag = case.clip[0]
        other, own = ends[tag], worn[tag]
        values = Counter()
        for j, t in members:
            split = bisect_right(other, t - 2 * S)
            x = (int(bisect_right(other, t) > split), log1p(split - bisect_right(other, t - 60 * S)),
                 log1p(bisect_right(own, t) - bisect_right(own, t - 60 * S)))
            values[x] += 1
            if j == event_id:
                case_x = x
        data.append((case.clip, case_x, values))
    return data


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def fit(data, p=3):
    beta = [0.] * p
    for _ in range(100):
        grad = [-b for b in beta]
        info = [[float(i == j) for j in range(p)] for i in range(p)]
        cache = {}
        for _, case, risk in data:
            weights = []
            for x, n in risk.items():
                if x not in cache:
                    cache[x] = exp(dot(x, beta))
                weights.append((x, n * cache[x]))
            total = sum(v for _, v in weights)
            means = [sum(v * x[i] for x, v in weights) / total for i in range(p)]
            for i in range(p):
                grad[i] += case[i] - means[i]
                for j in range(i + 1):
                    cov = sum(v * x[i] * x[j] for x, v in weights) / total - means[i] * means[j]
                    info[i][j] += cov
                    if j != i:
                        info[j][i] += cov
        step = np.linalg.solve(info, grad)
        beta = [b + float(d) for b, d in zip(beta, step)]
        if max(map(abs, step)) < 1e-10:
            return beta
    raise RuntimeError('Newton fit did not converge in 100 iterations')


def omit_cue(data):
    for clip, x, risk in data:
        base = Counter()
        for v, n in risk.items():
            base[v[1:]] += n
        yield clip, x[1:], base


def likelihood(case, risk, beta):
    return dot(case, beta) - log(sum(n * exp(dot(x, beta)) for x, n in risk.items()))


def score(label, rows, flags, mode, reading=False):
    clusters, intervals = cohort(rows, flags)
    cuts = levels(intervals) if mode != 'tag' else ()
    risk = risk_sets(intervals, mode, cuts)
    worn = history(rows, flags)
    data = design(risk, history(rows, flags, clusters), worn)
    beta = fit(data)
    b = beta[0]
    hr = exp(b)
    observed = sum(x[0] for _, x, _ in data)
    own = fsum(sum(v[0] * n for v, n in counts.items()) / counts.total() for _, _, counts in data)
    leave_one = []
    for clip in sorted({c for c, _, _ in data}):
        kept = [row for row in rows if row.clip != clip]
        reduced_clusters, reduced_intervals = cohort(kept, flags, omit=clip)
        reduced_risk = risk_sets(reduced_intervals, mode, cuts)
        reduced = design(reduced_risk, history(kept, flags, reduced_clusters), history(kept, flags))
        leave_one.append(fit(reduced)[0])
    mean = fsum(leave_one) / len(leave_one)
    se = sqrt((len(leave_one) - 1) / len(leave_one) * fsum((v - mean)**2 for v in leave_one))
    lo, hi = exp(b - 1.96 * se), exp(b + 1.96 * se)
    rng = Random(20261221)
    lower = upper = rotated_count = 0
    for _ in range(ROTATIONS):
        rotated = design(risk, history(rows, flags, clusters, rng), worn)
        rotated_b = fit(rotated)[0]
        lower += rotated_b <= b
        upper += rotated_b >= b
        rotated_count += sum(x[0] for _, x, _ in rotated)
    rot = rotated_count / ROTATIONS
    p_lower, p_upper = (1 + lower) / (ROTATIONS + 1), (1 + upper) / (ROTATIONS + 1)

    print(f'== {label} ==')
    print(f'intervals={len(intervals)} events={len(data)} O={observed} E_own={own:.6f} E_rot={rot:.6f}')
    print(f'beta_cue={b:.6f} beta_a={beta[1]:.6f} beta_w={beta[2]:.6f} HR={hr:.6f} '
          f'clip_jackknife=[{lo:.6f}, {hi:.6f}] p_lower={p_lower:.6f} p_upper={p_upper:.6f}')
    if label == 'Primary':
        assert (len(intervals), len(data), observed) == (244, 234, 31)
        assert np.allclose((own, rot, hr, lo, hi),
                           (39.769790, 58.635271, .676369, .430143, 1.063541), rtol=0, atol=1e-6)

    date_data = {date: [item for item in data if DATE[item[0][0]] == date]
                 for date in sorted(set(DATE.values()))}
    gains, date_beta = {}, {}
    for date, test in date_data.items():
        if not test:
            continue
        train = [item for item in data if DATE[item[0][0]] != date]
        full, base = fit(train), fit(list(omit_cue(train)), 2)
        gains[date] = (fsum(likelihood(x, r, full) - likelihood(y, s, base)
                           for (_, x, r), (_, y, s) in zip(test, omit_cue(test))), len(test))
        date_beta[date] = fit(test)[0]
        total, n = gains[date]
        print(f'{date} held_out_gain={total / n:.6f} scored={n >= 10} beta_cue={date_beta[date]:.6f}')
    dominant = max(gains, key=lambda date: gains[date][1])
    without = fit([item for item in data if DATE[item[0][0]] != dominant])[0]
    gain = fsum(total for total, _ in gains.values()) / len(data)
    print(f'held_out_gain={gain:.6f} without_date={dominant} beta_cue={without:.6f}')
    scored = [total for total, n in gains.values() if n >= 10]
    if len(data) < 100 or rot < 30:
        verdict = 'evidence gap'
    elif b < 0 and p_lower <= .05 and gain > 0 and scored and 2 * sum(s > 0 for s in scored) >= len(scored) and without < 0:
        verdict = 'supported'
    elif (b >= 0 and all(v >= 0 for v in date_beta.values()) and lo > .70) or (b > 0 and p_upper <= .05):
        verdict = 'refuted'
    else:
        verdict = 'inconclusive'
    print(f'verdict: {verdict}')
    if reading:
        result = ('explains the residual' if hr >= .90 and p_lower > .05 else
                  'residual survives' if verdict == 'supported' else 'weakened, unresolved')
        print(f'reading: {result}')
        return result
    return None


def self_test():
    clicks = tuple(A * n // 1000 for n in (100, 220, 393, 659, 944))
    mark = Annotation(0, clicks, None)
    assert echo(tuple(t + 3 * A // 10 for t in clicks[1:]), [mark])
    assert not echo(tuple(A * n // 100 for n in (1, 3, 6, 8)), [mark])
    pattern = (A // 10, A // 5)
    assert repertoire((0, 13 * A // 100, 38 * A // 100), [pattern])
    assert not repertoire((0, 13 * A // 100 + 1, 38 * A // 100), [pattern])
    intervals = [Interval(SAMPLE[0], 0, 0, 1, True, g) for g in (1, 2, 2, 4, 5, 6, None)]
    cuts = levels(intervals)
    assert cuts == (2, 5) and [level(i, cuts) for i in intervals] == [0, 0, 0, 1, 1, 2, 3]
    print('Synthetic echo, repertoire and gap-level checks passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, help='input directory (not needed with --test)')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--gate', action='store_true')
    mode.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        self_test()
        return
    if args.root is None:
        parser.error('the input directory is required unless --test is given')

    verify_inputs(args.root)
    marks, worksheet = load(args.root)
    flags = duplicate_flags(worksheet)
    primary = [r for r in worksheet if r.clip in SAMPLE]
    records, patterns = audio_pass(args.root, marks)
    validated = added_rows(records, -1, len(worksheet))
    arm_a = primary + validated
    if args.gate:
        gate(records, marks, patterns, cohort(primary, flags)[1], cohort(arm_a, flags)[1])
        return

    wearer_starts = defaultdict(list)
    for row in primary:
        if row.focal == 1:
            wearer_starts[row.clip].append(row.start)
    near = sum(any(0 <= start - row.reach < 2 * S for start in wearer_starts[row.clip]) for row in validated)
    print(f'validated faint codas={len(validated)} within 2 s before an observed wearer start={near}')
    score('Primary', primary, flags, 'tag')
    a = score('Arm A validated', arm_a, flags, 'tag', reading=True)
    score('Arm A worst case (reported only)', primary + added_rows(records, -3, len(worksheet)), flags, 'tag')
    b = score('Arm B primary', primary, flags, 'cluster', reading=True)
    score('Arm B secondary (reported only)', primary, flags, 'level')
    ab = score('A + B', arm_a, flags, 'cluster', reading=True)
    overall = ('The 2018 residual survives both explanations' if a == b == ab == 'residual survives' else
               'Explained' if 'explains the residual' in (a, b) else 'unresolved')
    print(f'Overall: {overall}')


if __name__ == '__main__':
    main()
