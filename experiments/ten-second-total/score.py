"""T-1239. Matched ten-second totals on two panels of marked codas."""

import argparse
import random
import runpy
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

records = runpy.run_path(str(Path(__file__).with_name('records.py')))
S = records['S']
Mark = records['Mark']


@dataclass
class History:
    anchor: int
    last: Mark
    a: int
    b: int


class Piece:
    def __init__(self, marks):
        self.marks = marks
        self.starts = [m.t for m in marks]

    def history(self, t, cue):
        # The observation mask is separate from the past-only decision.
        if t-10*S < self.starts[0] or t+11*S > self.starts[-1]:
            return 'edge'
        i, j = bisect_left(self.starts, t-10*S), bisect_left(self.starts, t)
        at = self.marks[j:bisect_right(self.starts, t)]
        if any(m.bad for m in self.marks[i:j]+at):
            return 'flag'
        if any(m.role == 1 for m in at) or (at and not cue):
            return 'occupied'
        before = self.marks[i:j]
        if any(m.role == 0 and m.t >= t-S for m in before):
            return 'recent A'
        b = [m for m in before if m.role == 1]
        if not b:
            return 'no recent B'
        if any(m.end >= t for m in b):
            return 'ongoing B'
        return History(t, b[-1], len(before)-len(b), len(b))

    def censored(self, t):
        return any(m.bad for m in self.marks[bisect_right(self.starts, t):
                                              bisect_right(self.starts, t+11*S)])

    def offsets(self, t):
        return [m.t-t for m in self.marks if m.role == 1 and -10*S <= m.t-t <= 11*S]

    def backed(self, t):
        return any(m.role == 0 and m.t >= t+11*S for m in self.marks)


def duration(h):
    return h.last.end - h.last.t


def clear_window(anchor, used):
    """Closed spans [anchor-10s, anchor+11s] must not even touch."""
    return all(abs(anchor-other) > 21*S for other in used)


def match(h, endings, *, past_used=None):
    candidates = []
    for p, b in endings:
        u = b.end + (h.anchor-h.last.end)
        if past_used is not None:
            if u+11*S >= h.anchor-10*S or not clear_window(u, past_used):
                continue
        elif abs(u-h.anchor) < 11*S:
            continue
        k = p.history(u, False)
        if isinstance(k, str) or k.last is not b:
            continue
        da, db = abs(h.a-k.a), abs(h.b-k.b)
        if max(da, db) <= 1:
            rank = da+db, abs(duration(h)-duration(k)), abs(u-h.anchor), u
            candidates.append((rank, p, k))
    return min(candidates, key=lambda x: x[0]) if candidates else None


def measures(times):
    return (sum(-10*S <= t < 0 for t in times), sum(-S < t < 0 for t in times),
            sum(0 < t <= S for t in times), sum(S < t <= 10*S for t in times),
            sum(10*S < t <= 11*S for t in times), sum(200_000 < t <= 10*S for t in times))


def compare(x, y):
    pre, lead, early, later, _, trim = measures(x)
    base, prior, first, rest, extra, kept = measures(y)
    # If a control starts late, bring its first start forward into second one.
    # This changes its ten-second total only for a first start in (10,11].
    move = early > 0 and first == 0 and rest+extra > 0
    moved = int(move and rest == 0)
    a, b = early+later, first+rest
    return dict(cue=a, control=b, net=a-b, early=early-first, later=later-rest,
                cue_first=early, control_first=first,
                pre=pre-base, lead=lead-prior, mimic=a-b-moved, bound=a-b-extra,
                trim=trim-kept, move=move)


def collect(pieces, audit, details, *, past_only=False):
    endings = [(p, b) for p in pieces for b in p.marks if b.role == 1 and not b.bad]
    used = []
    for p in pieces:
        for m in p.marks:
            if m.role != 0:
                continue
            t = m.t
            h = p.history(t, True)
            if isinstance(h, str):
                audit[h] += 1
                continue
            if past_only and not clear_window(t, used):
                audit['cue window used'] += 1
                continue
            choice = match(h, endings, past_used=used if past_only else None)
            if not choice:
                audit['no match'] += 1
                continue
            _, q, k = choice
            u = k.anchor
            c, d = p.censored(t), q.censored(u)
            if c or d:
                audit['both censored' if c and d else 'cue censored' if c else 'control censored'] += 1
                if details:
                    print('CENSORED', m.tag, m.rec, m.line, t, u, int(c), int(d))
                continue
            audit['paired'] += 1
            x, y = p.offsets(t), q.offsets(u)
            scores = compare(x, y)
            scores['backed'] = p.backed(t) and q.backed(u)
            scores['same_piece'] = p is q
            scores['exact'] = (h.a, h.b) == (k.a, k.b)
            scores['separate'] = abs(t-u) > 21*S
            scores['overlap'] = abs(t-u) < 20*S  # positive duration, ignoring endpoint contact
            scores['disjoint'] = all(abs(a-b) >= 10*S for a in (t, u) for b in used)
            if past_only or scores['disjoint']:
                used.extend([t, u])
            if details:
                print('PAIR', m.day, m.tag, m.rec, m.line, t, u, h.last.line, k.last.line,
                      h.a, k.a, *measures(x), *measures(y), int(scores['backed']),
                      int(scores['disjoint']), int(scores['same_piece']))
            yield scores


def report(panel, rows, audit, *, past_only=False):
    print(panel, 'A starts', sum(audit.values()), dict(audit))
    by_day = {d: samples for d, samples in sorted(rows.items()) if samples}
    all_rows = [x for group in by_day.values() for x in group]
    if not all_rows:
        print('No matches')
        return
    for day, group in by_day.items():
        print(day, len(group), sum(x['cue'] for x in group), sum(x['control'] for x in group),
              'net', round(mean(x['net'] for x in group), 6))
    print('Pairs', len(all_rows), 'dates', len(by_day), 'cue/control totals',
          sum(x['cue'] for x in all_rows), sum(x['control'] for x in all_rows),
          'wins/ties/losses', *(sum((x['net'] > 0)-(x['net'] < 0) == v for x in all_rows)
                                for v in [1, 0, -1]))
    for key in ('cue', 'control', 'net', 'early', 'later', 'pre', 'lead', 'mimic', 'bound', 'trim'):
        estimate = mean(mean(x[key] for x in g) for g in by_day.values())
        print(key, 'equal-date', round(estimate, 6), 'sum', sum(x[key] for x in all_rows))
    print('First-second totals', sum(x['cue_first'] for x in all_rows),
          sum(x['control_first'] for x in all_rows), 'timing moves', sum(x['move'] for x in all_rows))
    if not past_only:
        print('Post hoc history overlap <20 s', sum(x['overlap'] for x in all_rows))
    checks = ['backed'] if past_only else ['backed', 'disjoint', 'same_piece', 'exact', 'separate']
    for check in checks:
        kept = [[x['net'] for x in g if x[check]] for g in by_day.values()]
        values = [mean(g) for g in kept if g]
        print(check, sum(map(len, kept)), len(values), round(mean(values), 6) if values else None)
    means = {d: mean(x['net'] for x in g) for d, g in by_day.items()}
    retained = [d for d, g in by_day.items() if any(x['separate'] for x in g)]
    if retained and not past_only:
        print('Before separation on retained dates', sum(len(by_day[d]) for d in retained),
              round(mean(means[d] for d in retained), 6))
    print('Post hoc pooled per pair', round(mean(x['net'] for x in all_rows), 6))
    if not past_only:
        for minimum in (2, 3):
            days = [d for d in means if len(by_day[d]) >= minimum]
            print('Post hoc dates with at least', minimum, 'pairs:', len(days), 'dates,',
                  sum(len(by_day[d]) for d in days), 'pairs,',
                  round(mean(means[d] for d in days), 6) if days else None)
    if len(means) > 1:
        print('Omit date', {d: round(mean(v for k, v in means.items() if k != d), 6)
                            for d in means})
    if panel == 'S19A':
        rng = random.Random(73710)
        values = list(means.values())
        draws = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
        print('Date bootstrap', round(draws[249], 6), round(draws[9749], 6))


def run(args):
    if args.past_only:
        print('T-1239 final check: past controls, disjoint closed spans within each recording')
    grouped = defaultdict(list)
    for marks in records['streams'](args.root, args.inventory):
        m = marks[0]
        grouped[m.day, m.tag, m.rec].append(Piece(marks))
    if args.details:
        print('PAIR day tag recording A_line cue_us control_us previous_B_line reference_B_line',
              'A_before A_reference',
              'cue_pre10 cue_pre1 cue_early cue_later cue_edge cue_trim',
              'ref_pre10 ref_pre1 ref_early ref_later ref_edge ref_trim',
              'backed disjoint same_piece')
    for panel in ['S19A', 'S04']:
        rows, audit = defaultdict(list), Counter()
        for (day, tag, rec), pieces in grouped.items():
            if day.startswith('2018') == (panel == 'S04'):
                rows[day].extend(collect(pieces, audit, args.details, past_only=args.past_only))
        report(panel, rows, audit, past_only=args.past_only)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--inventory', action='store_true')
    parser.add_argument('--past-only', action='store_true',
                        help='rematch to earlier controls, with no overlapping full spans')
    run(parser.parse_args())
