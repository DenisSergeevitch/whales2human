#!/usr/bin/env python3
"""Independent recount of the frozen who-adjusts plan."""

import argparse
import csv
from bisect import bisect_right as right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import exp, fsum, log1p, sqrt
from pathlib import Path
from random import Random
from statistics import median

S = 10**22
N = 499
S19 = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
S01 = 'S01/DominicaCodas.csv'
CLIPS = {'sw140a': (2, 3, 15, 16), 'sw140b': (11, 12, 13, 14, 25, 27),
         'sw143a': tuple(range(1, 10))}
EXTRA = (7, 8, 19, 21, 26, 28, 30, 31, 33, 36, 38)
DATE = {'sw140a': '2018-05-20', 'sw140b': '2018-05-20', 'sw143a': '2018-05-23'}
REASONS = ('focal unknown', 'unknown end', 'duplicate flag', 'own overlap',
           'origin blocked', 'no follow-up', 'retained')


@dataclass(slots=True)
class Row:
    tag: str
    line: int
    focal: int | None
    start: int
    reach: int
    n: int
    gaps: tuple
    complete: bool
    ipi: Fraction | None
    clip: int = 0
    flagged: bool = False
    cluster: int = -1


@dataclass(frozen=True, slots=True)
class Interval:
    row: Row
    duration: int
    event: bool


@dataclass(slots=True)
class Tag:
    date: str
    clusters: list
    other: list
    worn: list
    signatures: dict


def ticks(x):
    scaled = x * S
    if scaled.denominator != 1:
        raise ValueError(f'Time outside exact grid: {x}')
    return int(scaled)


def manifest(name):
    return {path: digest for digest, path in
            (line.split() for line in Path(__file__).with_name(name).read_text().splitlines())}


def inputs(root):
    hashes = manifest('who-adjusts.sha256')
    standard = manifest('inputs.sha256')
    overlaps = manifest('sensor-shape.sha256')
    books = {}
    for tag, clips in CLIPS.items():
        for clip in sorted((*clips, *EXTRA) if tag == 'sw140b' else clips):
            name = f'{tag}_Coda_{clip}.xls'
            path = f'S04/{name}'
            hashes[path] = overlaps[name] if tag == 'sw140b' and clip in (19, 21, 26) else standard[path]
            books[tag, clip] = path
    payload = {}
    for path in (S19, S01, *books.values()):
        data = (root / path).read_bytes()
        if sha256(data).hexdigest() != hashes[path]:
            raise ValueError(f'Input hash mismatch: {path}')
        payload[path] = data
    return payload, books


def csv_rows(data):
    return csv.DictReader(data.decode('utf-8-sig').splitlines())


def s19_ipi(d):
    values = [Fraction(d[f'IPI{i}']) for i in range(1, 41) if d[f'IPI{i}'].strip()]
    valid = [v for v in values if 0 < v != 65535]
    return median(valid) if valid else None


def load_s19(payload):
    dates = {}
    for d in csv_rows(payload[S01]):
        day, month, year = map(int, d['Date'].strip().replace('-', '/').split('/'))
        dates[d['codaNUM2018'].strip()] = f'{year:04d}-{month:02d}-{day:02d}'
    votes = defaultdict(Counter)
    rows = []
    for line, d in enumerate(csv_rows(payload[S19]), 2):
        tag = d['Tag'].strip()
        key = d['codaNUM2018'].strip()
        if key in dates:
            votes[tag][dates[key]] += 1
        start = ticks(Fraction(d['TsTo']))
        n = int(d['nClicks'])
        gaps = tuple(ticks(Fraction(d[f'ICI{i}'].strip() or '0')) for i in range(1, 41))
        reach, known = start, 1
        for g in gaps[:min(n, 41) - 1]:
            if g <= 0:
                break
            known += 1
            reach += g
        focal = int(Fraction(d['Focal'])) if d['Focal'].strip() else None
        rows.append(Row(tag, line, focal, start, reach, n, gaps, n <= 40 and known == n, s19_ipi(d)))
    dates = {tag: min(votes[tag], key=lambda date: (-votes[tag][date], date))
             for tag in {r.tag for r in rows}}
    return rows, dates


def load_s04(payload, books):
    import xlrd

    rows = []
    for (tag, clip), path in sorted(books.items()):
        sheet = xlrd.open_workbook(file_contents=payload[path]).sheet_by_index(0)
        for cells in sheet.get_rows():
            clicks = [ticks(round(Fraction(repr(c.value)), 12)) + clip * 10000 * S
                      for c in cells[4:] if c.ctype == xlrd.XL_CELL_NUMBER]
            if len(clicks) < 2:
                continue
            gaps = tuple(b-a for a, b in zip(clicks, clicks[1:]))
            known = next((i + 1 for i, g in enumerate(gaps) if g <= 0), len(clicks))
            focal = cells[1].value
            focal = int(focal) if focal in (0, 1, '0', '1') else None
            ipi = cells[3].value
            rows.append(Row(tag, len(rows) + 1, focal, clicks[0], clicks[known-1], len(clicks),
                            gaps, len(clicks) <= 40 and known == len(clicks),
                            Fraction(str(ipi)) if ipi != '' else None, clip))
    return rows


def duplicate_flags(rows, dates):
    groups = defaultdict(list)
    for r in rows:
        groups[dates[r.tag], r.n].append(r)
    for group in groups.values():
        for r in group:
            if r.focal == 1:
                for other in group:
                    if other.tag != r.tag and all(abs(x-y) <= S//500 for x, y in zip(r.gaps, other.gaps)):
                        r.flagged = other.flagged = True


def signature_key(r):
    return r.clip or r.cluster


def cohort(rows, dates, *, s04=False):
    duplicate_flags(rows, dates)
    by_tag = defaultdict(list)
    for r in rows:
        if not s04 or r.clip in CLIPS[r.tag]:
            by_tag[r.tag].append(r)
    tags, intervals, reasons = {}, [], Counter()
    for tag, rs in sorted(by_tag.items()):
        rs.sort(key=lambda r: (r.start, r.line))
        clusters = []
        for r in rs:
            if not clusters or r.start > clusters[-1][1] + 30*S:
                clusters.append([r.start, r.reach])
            else:
                clusters[-1][1] = max(clusters[-1][1], r.reach)
            r.cluster = len(clusters) - 1
        wear = [r for r in rs if r.focal == 1]
        other = [r for r in rs if r.focal == 0 and r.complete]
        blocked = sorted(r.reach for r in rs if r.focal == 0 and not r.complete)
        flags = [r for r in rs if r.flagged]
        signatures = {}
        for home in {signature_key(r) for r in wear}:
            values = [r.ipi for r in wear if r.ipi is not None and signature_key(r) != home]
            if len(values) >= 10:
                signatures[home] = median(values)
        tags[tag] = Tag(dates[tag], clusters, other,
                        sorted(r.reach for r in wear if r.complete and not r.flagged), signatures)
        reasons['focal unknown'] += sum(r.focal is None for r in rs)
        for r, target in zip(wear, [*wear[1:], None]):
            e = r.reach
            if not r.complete:
                reason = 'unknown end'
            elif r.flagged or any(f.start <= e and f.reach >= e - 60*S for f in flags):
                reason = 'duplicate flag'
            elif target and target.start <= e:
                reason = 'own overlap'
            elif any(b <= e <= b+7*S for b in blocked):
                reason = 'origin blocked'
            else:
                stop = min(clusters[r.cluster][1], e+60*S)
                event = bool(target and target.cluster == r.cluster and target.start <= stop)
                if event:
                    stop = target.start
                b = right(blocked, e)
                if b < len(blocked) and (blocked[b] < stop or (s04 and blocked[b] == stop)):
                    stop, event = blocked[b], False
                f = next((f.start for f in flags if f.start > e), None)
                if f is not None and f <= stop:
                    stop, event = f, False
                reason = 'retained' if stop > e else 'no follow-up'
                if stop > e:
                    intervals.append(Interval(r, stop-e, event))
            reasons[reason] += 1
    assert sum(reasons.values()) == sum(r.focal != 0 for rs in by_tag.values() for r in rs)
    return tags, intervals, reasons


class History:
    """Independent indices for end windows, onset, and running rows."""

    def __init__(self, blocks, *, full):
        ordered = sorted(((end, start, ipi) for start, end, ipi in blocks), key=lambda x: x[:2])
        self.rows = ordered
        self.ends = [end for end, _, _ in ordered]
        if full:
            self.starts = sorted(start for start, end, _ in blocks)
            self.running_starts = sorted(start for start, end, _ in blocks if end > start)
            self.running_ends = sorted(end for start, end, _ in blocks if end > start)

    def cues(self, e, t, signature=None):
        high = right(self.ends, t)
        low = right(self.ends, t-2*S, hi=high)
        pre = post = 0
        for i in range(low, high):
            _, start, ipi = self.rows[i]
            if signature is not None and ipi is not None and abs(ipi-signature) <= Fraction(1, 10):
                continue
            if start <= e:
                pre = 1
            else:
                post = 1
            if pre and post:
                break
        return pre, post, low

    def frame(self, e, t, w, signature):
        pre, post, low = self.cues(e, t, signature)
        n = low - right(self.ends, t-60*S, hi=low)
        run = right(self.running_starts, t) > right(self.running_ends, t)
        onset = right(self.starts, t) > right(self.starts, t-S)
        return pre, post, n, w, int(run), int(onset)


def histories(tags, rng=None, *, full=True):
    result = {}
    for name, tag in sorted(tags.items()):
        blocks = []
        if rng is not None:
            shifts = []
            for first, last in tag.clusters:
                length = last-first
                assert length % 1000000 == 0
                shifts.append(rng.randrange(1000000) * (length//1000000) if length else 0)
        for r in tag.other:
            shift = 0
            if rng is not None:
                first, last = tag.clusters[r.cluster]
                shift = shifts[r.cluster]
                if r.start+shift >= last:
                    shift -= last-first
            blocks.append((r.start+shift, r.reach+shift, r.ipi))
        result[name] = History(blocks, full=full)
    return result


def risk_sets(intervals, tags):
    by_tag = defaultdict(list)
    for iv in intervals:
        by_tag[iv.row.tag].append(iv)
    sets = []
    for tag, members in sorted(by_tag.items()):
        ctx = tags[tag]
        for case in members:
            if not case.event:
                continue
            risk = []
            index = None
            for iv in members:
                if iv.duration >= case.duration:
                    if iv is case:
                        index = len(risk)
                    e = iv.row.reach
                    t = e + case.duration
                    w = right(ctx.worn, t) - right(ctx.worn, t-60*S)
                    risk.append((e, t, w, ctx.signatures.get(signature_key(iv.row))))
            sets.append((tag, case.duration, index, risk))
    return sets


def design(risks, history, mode='primary'):
    result = []
    for tag, elapsed, index, risk in risks:
        h = history[tag]
        vectors = Counter()
        for i, (e, t, w, sig) in enumerate(risk):
            pre, post, n, m, run, on = h.frame(e, t, w, sig if mode == 'caller' else None)
            a, w = log1p(n), log1p(m)
            if mode == 'unsplit':
                x = (max(pre, post), a, w)
            elif mode == 'band':
                early = elapsed <= 3*S
                x = (pre*early, pre*(not early), post*early, post*(not early), a, w, run, on)
            elif mode == 'no-run-on':
                x = (pre, post, a, w)
            else:
                x = (pre, post, a, w, run, on)
            vectors[x] += 1
            if i == index:
                case = x
        result.append((tag, case, vectors))
    return result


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


def fit(data):
    p = len(data[0][1])
    positions = [(i, j) for i in range(p) for j in range(i+1)]
    moments = {x: x + tuple(x[i]*x[j] for i, j in positions)
               for x in {x for _, _, risk in data for x in risk}}
    totals = [fsum(x[i] for _, x, _ in data) for i in range(p)]
    beta = [0.] * p
    for _ in range(100):
        weighted = {x: exp(sum(a*b for a, b in zip(x, beta))) for x in moments}
        grad = [n-b for n, b in zip(totals, beta)]
        info = [[float(i == j) for j in range(p)] for i in range(p)]
        for _, _, risk in data:
            sums = [0.] * (p + len(positions))
            total = 0.
            for x, count in risk.items():
                weight = weighted[x]*count
                total += weight
                for k, value in enumerate(moments[x]):
                    sums[k] += weight*value
            means = [v/total for v in sums[:p]]
            for i, m in enumerate(means):
                grad[i] -= m
            for k, (i, j) in enumerate(positions, p):
                v = sums[k]/total - means[i]*means[j]
                info[i][j] += v
                if i != j:
                    info[j][i] += v
        step = solve(info, grad)
        beta = [b+d for b, d in zip(beta, step)]
        if max(map(abs, step)) < 1e-10:
            return beta
    raise RuntimeError('Newton fit did not converge in 100 iterations')


def jackknife(beta, omitted):
    means = [fsum(bs)/len(bs) for bs in zip(*omitted)]
    ses = [sqrt((len(bs)-1)/len(bs)*fsum((b-m)**2 for b in bs))
           for m, bs in zip(means, zip(*omitted))]
    return [(exp(b-1.96*s), exp(b+1.96*s)) for b, s in zip(beta, ses)]


def date_fit(data, tags):
    b = fit(data)
    dates = Counter(tags[tag].date for tag, _, _ in data)
    leave = {d: fit([x for x in data if tags[x[0]].date != d]) for d in sorted(dates)}
    dominant = min(dates, key=lambda d: (-dates[d], d))
    return b, jackknife(b, list(leave.values())), dominant, leave[dominant]


def rotation_pass(tags, events, risks):
    rng = Random(20261221)
    hits = [[0, 0] for _ in events]
    rotations = []
    for _ in range(N):
        h = histories(tags, rng, full=risks is not None)
        indicators = bytearray() if risks is not None else None
        for iv, count in zip(events, hits):
            e = iv.row.reach
            pre, post, _ = h[iv.row.tag].cues(e, e + iv.duration)
            count[0] += pre
            count[1] += post
            if indicators is not None:
                indicators.append(pre | (post << 1))
        if risks is not None:
            rotations.append((fit(design(risks, h))[:2], bytes(indicators)))
    return hits, rotations


def window_counts(intervals, tags):
    b = Counter()
    for iv in intervals:
        e = iv.row.reach
        for r in tags[iv.row.tag].other:
            if e-2*S < r.reach <= e:
                b['recent_end'] += 1
            elif r.start <= e < r.reach <= e+60*S:
                b['pre_crossing'] += 1
                b['pre_reaching_late'] += r.reach > e+S
            elif e < r.start <= e+60*S:
                b['post_start'] += 1
    return b


def expectations(events, hits, tags):
    return tuple(sum(c[j] for iv, c in zip(events, hits) if iv.row.tag in tags)/N for j in (0, 1))


def show_gate(groups, tags, events, hits):
    for name, (ctx, ivs, reasons) in groups.items():
        e = [iv for iv in ivs if iv.event]
        pre, post = expectations(events, hits, ctx)
        print(f'{name}: {len(ivs)} intervals; {len(e)} events; '
              f'{len({iv.row.tag for iv in ivs})} tags; {len({tags[iv.row.tag].date for iv in ivs})} dates')
        print('  ' + '; '.join(f'{r}={reasons[r]}' for r in REASONS))
        floor = f'pooled evidence floor {"passes" if len(e) >= 100 and pre >= 20 else "fails"} (events >= 100; E_rot_pre >= 20)' if name == 'pooled' else (
            f'S04 sign-check floor {"passes" if pre >= 5 else "fails"} (E_rot_pre >= 5)' if name == 'S04' else 'no separate floor')
        print(f'  E_rot_pre={pre:.9f}; E_rot_post={post:.9f}; {floor}')
        w = window_counts(ivs, tags)
        print('  60 s window: ' + '; '.join(f'{k}={w[k]}' for k in
              ('pre_crossing', 'recent_end', 'post_start', 'pre_reaching_late')))


def counts(data, columns):
    return [(sum(x[j] for _, x, _ in data),
             fsum(sum(x[j]*n for x, n in risk.items())/sum(risk.values()) for _, _, risk in data))
            for j in columns]


def show_fit(label, beta, ci=None):
    print(f'{label}: beta={beta}; HR={[exp(b) for b in beta]}', end='')
    print(f'; HR jackknife 95% CI={ci}' if ci is not None else '')


def score(groups, tags, events, hits, rotations, risks):
    h = histories(tags)
    s04 = groups['S04'][0]
    primary = design(risks, h)
    pooled, ci, dominant, without = date_fit(primary, tags)
    show_fit('pooled primary (pre, post, a, w, run, on)', pooled, ci)
    show_fit(f'pooled without {dominant}', without)
    cohort_b = {}
    for name in ('S19A', 'S04'):
        ctx, ivs, _ = groups[name]
        d = [x for x in primary if x[0] in ctx]
        if name == 'S19A':
            b, bounds, _, _ = date_fit(d, ctx)
        else:
            b = fit(d)
            clips = sorted({(iv.row.tag, iv.row.clip) for iv in ivs if iv.event})
            leaves = [fit(design(risk_sets([iv for iv in ivs if (iv.row.tag, iv.row.clip) != c], ctx), h))
                      for c in clips]
            bounds = jackknife(b, leaves)
        cohort_b[name] = b
        show_fit(f'{name} primary', b, bounds)
        reproduction = fit(design([r for r in risks if r[0] in ctx], h, 'unsplit'))
        show_fit(f'{name} unsplit (z, a, w)', reproduction)
        assert round(exp(reproduction[0]), 3) == (0.776 if name == 'S19A' else 0.676)
    band = design(risks, h, 'band')
    bb, band_ci, _, _ = date_fit(band, tags)
    show_fit('pooled band (early pre, late pre, early post, late post, a, w, run, on)', bb, band_ci)
    print(f'band O and E_own: {counts(band, range(4))}')
    for mode in ('no-run-on', 'caller'):
        show_fit(f'pooled {mode}', fit(design(risks, h, mode)))
    for name, (ctx, _, _) in groups.items():
        observed = counts([x for x in primary if x[0] in ctx], (0, 1))
        er = expectations(events, hits, ctx)
        for label, (o, eo), rot in zip(('pre', 'post'), observed, er):
            print(f'{name} {label}: O={o}; E_own={eo:.9f}; E_rot={rot:.9f}')
    tails = []
    for i, label in enumerate(('pre', 'post')):
        lo = (1 + sum(b[i] <= pooled[i] for b, _ in rotations))/(N+1)
        hi = (1 + sum(b[i] >= pooled[i] for b, _ in rotations))/(N+1)
        tails.append((lo, hi, min(1., 2*min(lo, hi))))
        print(f'{label} rotation p_lower={lo}; p_upper={hi}; p_two={tails[-1][2]}')
    if len(events) < 100 or expectations(events, hits, tags)[0] < 20:
        verdict, reading = 'Evidence gap', 'Too few events or expected pre-committed cues.'
    elif (tails[0][2] <= .05 and pooled[0]*without[0] > 0 and
          (expectations(events, hits, s04)[0] < 5 or pooled[0]*cohort_b['S04'][0] > 0)):
        verdict = 'The wearer adjusts to ends the caller could not time'
        reading = 'The wearer holds back.' if pooled[0] < 0 else 'The wearer starts sooner; this does not attribute later holding back.'
    elif (tails[0][2] > .05 and ci[0][0] <= 1 <= ci[0][1] and
          pooled[1] < 0 and tails[1][0] <= .05 and band_ci[2][1] < 1):
        verdict = 'Consistent with caller timing'
        reading = 'Holding back appears after ends the caller could time, but not after ends it could not.'
    else:
        verdict, reading = 'Not separable with these data', 'Neither attribution passed the frozen decision rule.'
    print(f'{verdict}. {reading}')


def synthetic(listener):
    rng = Random(17)
    tag = 'test'
    others, ivs, worn = [], [], []
    # Balance the random pre-committed assignment across the same base rhythm
    # and post-coda opportunities so finite-sample imbalance is not the test.
    cases = [(d, pre, post) for d in range(2, 8)
             for pre in (0, 0, 2, 3) for post in (0, 0, *range(1, 11))]
    rng.shuffle(cases)
    for i, (d, pre, post) in enumerate(cases):
        e = 100*S*i
        duration = d*S
        blocks = [(e-S//2, e+pre*S//4)] if pre else []
        ps = e+S//2
        pe = ps+post*S//2
        if post and (listener or pe+2*S <= e+duration):
            blocks.append((ps, pe))
        if listener:
            while any(y <= e+duration < y+2*S for _, y in blocks):
                duration += S//2
        for start, end in blocks:
            others.append(Row(tag, i, 0, start, end, 2, (), True, None))
        worn.append(e)
        ivs.append(Interval(Row(tag, i, 1, e-S//2, e, 2, (), True, None), duration, True))
    tags = {tag: Tag('', [], others, worn, {})}
    return fit(design(risk_sets(ivs, tags), histories(tags)))[:2]


def self_test():
    h = History([(0, S, Fraction(21, 10)), (1, 2*S, None)], full=True)
    assert h.frame(0, 0, 0, None) == (0, 0, 0, 0, 1, 1)
    assert h.frame(0, S, 0, None) == (1, 0, 0, 0, 1, 1)
    assert h.frame(0, S+1, 0, None) == (1, 0, 0, 0, 1, 0)
    assert h.frame(0, 2*S, 0, None) == (1, 1, 0, 0, 0, 0)
    assert h.frame(0, 3*S, 0, None) == (0, 1, 1, 0, 0, 0)
    assert h.frame(0, S, 0, Fraction(2)) == (0, 0, 0, 0, 1, 1)
    assert h.frame(0, 2*S, 0, Fraction(2))[:2] == (0, 1)
    assert h.frame(0, 3*S, 0, Fraction(2))[2] == 1
    tagged = {'x': Tag('', [[0, 10*S], [20*S, 20*S]],
                      [Row('x', 1, 0, 9*S, 10*S, 2, (), True, None, cluster=0)], [], {})}
    rng = Random(20261221)
    reference = Random(20261221)
    offset = reference.randrange(1000000)*(10*S//1000000)
    rotated = histories(tagged, rng)['x']
    expected_start = (9*S+offset) % (10*S)
    assert rotated.rows == [(expected_start+S, expected_start, None)]
    assert rng.getstate() == reference.getstate()
    lpre, lpost = synthetic(True)
    assert lpre < 0 and lpost < 0, (lpre, lpost)
    cpre, cpost = synthetic(False)
    assert abs(cpre) < .2 and cpost < 0, (cpre, cpost)
    print('Self-tests passed (window edges, rotation, listener and caller worlds).')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', nargs='?', type=Path, help='input directory (not needed with --test)')
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--test', action='store_true')
    modes.add_argument('--gate', action='store_true')
    args = p.parse_args()
    if args.test:
        self_test()
        return
    if args.root is None:
        p.error('the input directory is required unless --test is given')
    payload, books = inputs(args.root)
    a, ai, ar = cohort(*load_s19(payload))
    b, bi, br = cohort(load_s04(payload, books), DATE, s04=True)
    assert (len(ai), sum(iv.event for iv in ai)) == (1002, 959)
    assert (len(bi), sum(iv.event for iv in bi)) == (244, 234)
    assert not a.keys() & b.keys()
    tags, intervals = a | b, ai + bi
    groups = {'S19A': (a, ai, ar), 'S04': (b, bi, br), 'pooled': (tags, intervals, ar+br)}
    events = [iv for iv in intervals if iv.event]
    risks = None if args.gate else risk_sets(intervals, tags)
    hits, rotations = rotation_pass(tags, events, risks)
    if args.gate:
        show_gate(groups, tags, events, hits)
    else:
        score(groups, tags, events, hits, rotations, risks)


if __name__ == '__main__':
    main()
