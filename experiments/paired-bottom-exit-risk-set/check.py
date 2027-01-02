"""Replay intervals and verify with an independent, expanded-label calculation."""
import math
import sys
from collections import defaultdict
from decimal import Decimal
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def expand():
    bounds = {r['tag']: (int(r['on_whale_s']), int(r['off_whale_s'])) for r in score.source('deployments')}
    faults = defaultdict(set)
    for row in score.source('faults'):
        first = math.floor(Decimal(row['start_s']) - 1)
        stop = math.ceil(Decimal(row['end_s']) + 1)
        faults[row['tag']].update(range(first, stop))
    data = defaultdict(dict)
    for row in score.source('bouts'):
        tag = row['tag']
        if row['tag_position'] != 'ok' or not any(tag in offsets for offsets in score.DATES.values()):
            continue
        start, end = bounds[tag]
        if tag == 'sw15_078c':
            end = min(end, 16346)
        for s in range(max(start, int(row['start_s'])), min(end, int(row['end_s']))):
            if s not in faults[tag]:
                time = s * 100 + (1123 if tag == 'sw15_091a' and s >= 6432 else 0)
                data[tag][time] = row['phase']
    return data


def timeline(local, offset):
    phases = {time + offset: phase for time, phase in local.items()}
    bottoms, ascents = {}, {}
    entry = None
    for time, phase in sorted(phases.items()):
        previous = phases.get(time - 100)
        if phase == 'bottom':
            if previous == 'descent':
                entry = time
            elif previous != 'bottom':
                entry = None
            if entry is not None:
                bottoms[time] = entry
        elif phase == 'ascent' and time - 100 in bottoms:
            if all(phases.get(time + extra) == 'ascent' for extra in range(0, 6001, 100)):
                ascents[time + 6000] = bottoms[time - 100]
    return phases, bottoms, ascents


def second_at(time, tag, offset):
    local = time - offset
    cut = 643200
    skip = 1123 if tag == 'sw15_091a' else 0
    if cut <= local < cut + skip:
        return None
    origin = offset + (skip if local >= cut + skip else 0)
    return time - (time - origin) % 100


def find_outcome(time, tag, offset, phases):
    previous = second_at(time, tag, offset)
    if previous not in phases:
        raise ValueError('matched index outside valid data')
    for next_second in range(previous + 100, time + 18001, 100):
        if next_second not in phases:
            return None
        if phases[previous] == 'bottom' and phases[next_second] == 'ascent':
            return 1
        previous = next_second
    return 0


def verify(expanded, shift):
    counts, matches = {}, []
    for date, clocks in score.DATES.items():
        clocks = {tag: clock + (shift if i else 0) for i, (tag, clock) in enumerate(clocks.items())}
        labels = {tag: timeline(expanded[tag], offset) for tag, offset in clocks.items()}

        def bottom(tag, time):
            return labels[tag][1].get(second_at(time, tag, clocks[tag]))

        exposed, pool = [], defaultdict(list)
        for a, b in permutations(clocks, 2):
            _, a_bottom, a_ascent = labels[a]
            _, b_bottom, _ = labels[b]
            for time, a_start in a_ascent.items():
                b_start = bottom(b, time)
                if b_start is not None and b_start <= time - 6000:
                    exposed.append((time, a, b, a_start, b_start))
            if not a_bottom or not b_bottom:
                continue
            start = max(min(a_bottom), min(b_bottom))
            stop = min(max(a_bottom), max(b_bottom)) + 100
            for time in range(start // 3000 * 3000, stop, 3000):
                a_start, b_start = bottom(a, time), bottom(b, time)
                if a_start is not None and b_start is not None and max(a_start, b_start) <= time - 6000:
                    pool[a, b].append((time, a, b, a_start, b_start))
        counts[date] = len(exposed), sum(len(q) for q in pool.values())
        used_bouts, used_onsets = set(), set()
        for case in sorted(exposed):
            time, a, b, a_start, b_start = case
            if (a, time) in used_onsets or (b, b_start) in used_bouts:
                continue
            best = None
            for candidate in pool[a, b]:
                t, _, _, c, d = candidate
                if c == a_start or d == b_start or (b, d) in used_bouts:
                    continue
                differences = (abs(t - c - time + a_start), abs(t - d - time + b_start))
                if any(delta > 30000 for delta in differences):
                    continue
                proposal = sum(differences), candidate
                if best is None or proposal < best:
                    best = proposal
            if best is not None:
                control = best[1]
                used_onsets.add((a, time))
                used_bouts |= {(b, b_start), (b, control[-1])}
                outcomes = [find_outcome(t, b, clocks[b], labels[b][0]) for t in (time, control[0])]
                matches.append((date, case, control, *outcomes))
    return counts, matches


def independent_bounds(matches):
    cases = defaultdict(list)
    for date, _, _, a, b in matches:
        key = '2015-03-31/2015-04-01' if date in {'2015-03-31', '2015-04-01'} else date
        cases[key].append((a, b))
    if len(matches) < 8 or len(cases) < 3:
        return None, {}
    low = {key: sum((a or 0) - (1 if b is None else b) for a, b in rows) / len(rows)
           for key, rows in cases.items()}
    high = {key: sum((1 if a is None else a) - (b or 0) for a, b in rows) / len(rows)
            for key, rows in cases.items()}
    return ((sum(low.values()) / len(cases), sum(high.values()) / len(cases)),
            {key: sum(value for k, value in low.items() if k != key) / (len(cases) - 1) for key in cases})


def matched_string(matches):
    return f'{len(matches)} matches across {len({score.group(m[0]) for m in matches})} groups'


def run():
    expanded = expand()
    all_scores = {}
    for shift in (0, -1500, 1500):
        counts, matches = score.run(shift)
        if (counts, matches) != verify(expanded, shift):
            raise ValueError(f'interval and expanded recount disagree at shift {shift}')
        stats, bounds, omissions = score.summarize(matches)
        other_bounds, other_omissions = independent_bounds(matches)
        if (bounds is None) != (other_bounds is None) or (bounds is not None and not all(
            math.isclose(float(a), b, abs_tol=1e-12) for a, b in zip(bounds, other_bounds)
        )) or omissions.keys() != other_omissions.keys() or any(
            not math.isclose(float(value), other_omissions[key], abs_tol=1e-12) for key, value in omissions.items()
        ):
            raise ValueError(f'score bounds disagree at shift {shift}')
        all_scores[shift] = bounds, omissions
        print(f'Clock shift {shift / 100:+.0f} s: {matched_string(matches)}')
        for date, (eligible, controls) in counts.items():
            n = sum(m[0] == date for m in matches)
            print(f'  {date}: {eligible} eligible exposures, {n} matched, {eligible - n} unmatched, {controls} control windows')
        print('  by group (matched, exposed hits, control hits, exposed censored, control censored):', stats)
        if bounds is not None:
            print('  group-equal bounds (pp):', *(f'{float(v) * 100:+.2f}' for v in bounds))
            print('  omit-one lower bounds (pp):', {k: round(float(v) * 100, 2) for k, v in omissions.items()})
        if shift == 0:
            print('  matched indices in aligned seconds (donor, recipient, exposed, control, exposed hit, control hit):')
            for date, case, control, a, b in matches:
                print(f'  {date} {case.donor} {case.recipient} {case.time / 100:.2f} {control.time / 100:.2f} {a} {b}')
    primary, omitted = all_scores[0]
    if primary is None:
        print('Decision: inconclusive, insufficient matched support')
    elif primary[0] >= Decimal('0.10') and min(omitted.values()) > 0 and all(
        all_scores[shift][0] is not None and all_scores[shift][0][0] > 0 for shift in (-1500, 1500)
    ):
        print('Decision: descriptive excess')
    elif primary[1] < Decimal('0.10'):
        print('Decision: below target')
    else:
        print('Decision: inconclusive')
    print('Independent expanded-label recount agrees')


if __name__ == '__main__':
    run()
