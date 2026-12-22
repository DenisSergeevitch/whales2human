"""Refit the #281 continuation forecasts around suspected tag release.

Run with S01 sperm-whale-dialogues.csv and S19A retagged.csv as arguments.
Write aggregate JSON to stdout. Requires Python 3.11+ and NumPy.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_bits as pb
from partner_bits_audit import losses

# Suspected releases in seconds from file start. These are deployment-specific.
# https://github.com/DenisSergeevitch/whales2human/blob/76e9ce978a61d6973c819677d0dc63fc46076192/experiments/dive.py#L37-L47
FLAGS = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090b': 32485,
         'sw106a': 30655, 'sw106b': 32175, 'sw114b': 23390,
         'sw119a': 33470, 'sw119b': 31620}
DEV = {tag[:5]: tag for tag, day in pb.DAYS.items() if day != pb.EXTRA}
EXTRA = {'sw103': 'sw103a'}
# The existing secondary check in partner-bits-checks.md uses these CSV IDs.
CHECK_PAIR = ('2015-03-26', 1685, 1686)


def read_marks(path):
    """Preserve the original CSV line numbers, including a one-line header."""
    if sha256(path.read_bytes()).hexdigest() != pb.S01:
        raise ValueError('S01 file hash does not match the published input')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, raw in enumerate(csv.DictReader(stream), 2):
            rec = raw['REC']
            if rec[:5] not in DEV:
                continue
            t, n = Decimal(raw['TsTo']), int(raw['nClicks'])
            gaps = tuple(Decimal(raw[f'ICI{k}']) for k in range(1, n))
            if n < 1 or not t.is_finite() or t < 0 or any(not v.is_finite() or v <= 0 for v in gaps):
                raise ValueError(f'Bad S01 time at line {i}')
            yield pb.Mark(i, rec, int(raw['Whale']), t, gaps)


def screen(marks, margin):
    """Screen every role on every relevant tag before testing duplicate credit."""
    days, counts = defaultdict(list), defaultdict(Counter)
    for m in marks:
        tag = m.rec[:6]
        c = counts[tag]
        c['initial'] += 1
        if margin is not None and tag in FLAGS:
            cutoff = FLAGS[tag] - margin
            if m.t + sum(m.gaps) >= cutoff:
                c['excluded'] += 1
                c['excluded_role_1'] += int(m.role == 1)
                c['straddling'] += int(m.t < cutoff)
                continue
        c['kept'] += 1
        days[tag[:5]].append(m)
    return days, counts


def select(marks, margin):
    days, counts = screen(marks, margin)
    turns, audit = [], {}
    for prefix, tag in DEV.items():
        subset, stats = pb.select(days[prefix], tag)
        turns.extend(subset)
        audit[pb.DAYS[tag]] = stats
    return turns, audit, counts


def compact(s, models):
    if not s['turns']:
        return dict(turns=0, dates=0)
    return dict(turns=s['turns'], decisions=s['pooled']['decisions'], dates=s['dates'],
                equal_date={k: s['equal_date'][k] for k in models},
                gain=s['equal_date']['gain'], pooled_gain=s['pooled']['means']['gain'])


def detailed(s, models):
    """Omit individual predictions and identifiers from the published totals."""
    out = compact(s, models)
    if s['turns']:
        out.update(
            by_date={day: dict(turns=d['turns'], decisions=d['decisions'], gain=d['means']['gain'])
                     for day, d in s['days'].items()},
            step_gain={k: s['equal_date'][f'k{k}'] for k in pb.STEPS},
            steps=s['steps'], wins=s['wins'], losses=s['losses'], ties=s['ties'],
            sign_flips=dict(hits=s['flips']['hits'], fraction=s['flips']['fraction']),
            omit_fixed=s['leave_one_out'],
            guards={name: compact(group, models) for name, group in s['guards'].items()})
        if 'R' in models:
            out['R_minus_F'] = s['equal_date']['R'] - s['equal_date']['F']
    return out


def subsets(rows, models, routine):
    return {key: routine([r for r in rows if (r['day'] == pb.EXTRA) == transfer], models)
            for key, transfer in [('S01', False), ('sw103a', True)]}


def secondary(turns, ordinary, transfer_gain):
    """Repeat the original post-result checks after selection and fitting."""
    def both(rows):
        return {key: compact(s, 'HF') for key, s in subsets(rows, 'HF', pb.summary).items()}

    filtered = [u for u in turns if (u.day, u.a.row, u.b.row) != CHECK_PAIR]
    if len(filtered) != len(turns) - 1:
        raise ValueError('Expected one turn in the original single-pair diagnostic')
    fixed = [r for r in ordinary if (r['day'], r['a'], r['b']) != CHECK_PAIR]
    extra = defaultdict(float)
    for r in ordinary:
        if r['day'] == pb.EXTRA:
            extra[r['b']] += r['gain']
    contributions = sorted(extra.values(), reverse=True)
    total = fsum(contributions)
    return dict(
        omit_pair_fixed=both(fixed), omit_pair_refit=both(losses(filtered)),
        omit_day_refit={d: both(losses([u for u in turns if u.day != d]))
                        for d in sorted({u.day for u in turns if u.day != pb.EXTRA})},
        training_range=both(losses(turns, clip=True)),
        one_percent_mixture=both(losses(turns, mix=True)),
        transfer_gain=dict(top_share=contributions[0] / total,
                           top_three_share=fsum(contributions[:3]) / total,
                           omit_best=fsum(contributions[1:]) / (len(extra) - 1),
                           step_four_share=transfer_gain['step_gain'][4] / transfer_gain['gain']))


def refit(turns):
    monitor = Counter()
    ordinary = pb.score(turns, None, monitor)
    rotated = pb.rotate(turns)
    shifted = pb.score(list(rotated), rotated, monitor)
    base = subsets(ordinary, 'IHF', pb.report)
    control = subsets(shifted, 'HFR', pb.report)
    main = {key: detailed(s, 'IHF') for key, s in base.items()}
    return dict(main=main, rotation={key: detailed(s, 'HFR') for key, s in control.items()},
                diagnostics=secondary(turns, ordinary, main['sw103a']),
                verdict=pb.verdict(base['S01'], base['sw103a'], control['S01']),
                solver=dict(monitor))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    np.seterr(over='raise', invalid='raise', divide='raise')
    marks = list(read_marks(args.s01))
    # sw103a has no release flag. Its test turns stay fixed, its models are refit.
    extra, extra_audit = pb.load(args.s19a, pb.S19A, EXTRA)
    out = dict(S01=pb.S01, S19A=pb.S19A, flags_seconds=FLAGS, transfer_selection=extra_audit)
    unfiltered, unfiltered_audit = pb.load(args.s01, pb.S01, DEV)
    original = {(u.day, u.a.row, u.b.row): u for u in unfiltered}
    for label, margin in [('original', None), ('flag', 0), ('flag_minus_30s', 30)]:
        dev, audit, counts = select(marks, margin)
        if margin is None and (dev != unfiltered or audit != unfiltered_audit):
            raise RuntimeError('Baseline did not reproduce published extraction')
        turns = {(u.day, u.a.row, u.b.row): u for u in dev}
        if len(turns) != len(dev):
            raise RuntimeError('Unexpected duplicate prediction unit')
        changes = dict(removed=len(original.keys() - turns.keys()),
                       added=len(turns.keys() - original.keys()),
                       retained_with_changed_history_or_group=sum(
                           original[k] != turns[k] for k in turns.keys() & original.keys()))
        out[label] = dict(margin_seconds=margin, tag_counts=counts, selection=audit,
                          changes=changes, **refit(dev + extra))
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
