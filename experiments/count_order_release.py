"""PR #284. Repeat the count forecasts under two suspected release cutoffs.

Run next to count_order.py, count_order_audit.py and count_order_repeats.py
with Python 3.12 and NumPy 2.3.5. Supply the original S01 dialogue and S19A
retagged CSV files in that order. Only aggregate JSON goes to stdout.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import json
from math import log2
from pathlib import Path
from statistics import fmean
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import count_order as co
import count_order_audit as audit
import count_order_repeats as repeats

# File seconds from experiments/dive.py, lines 37–47, upstream commit
# 76e9ce978a61d6973c819677d0dc63fc46076192. No cutoff on unlisted tags.
FLAGS = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090b': 32485,
         'sw106a': 30655, 'sw106b': 32175, 'sw114b': 23390,
         'sw119a': 33470, 'sw119b': 31620}
TAGS = {t[:5]: t for t in co.DAYS if t != 'sw103a'}


def retained(tag, end, margin):
    return margin is None or tag not in FLAGS or end < FLAGS[tag] - margin


def select(source, margin):
    """Filter before credit checks, with each tag's own cutoff. Keep original IDs."""
    recs, others = defaultdict(list), defaultdict(list)
    counts, removal = defaultdict(Counter), Counter()
    with source.open(encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec, tag = r['REC'], r['REC'][:6]
            selected = TAGS.get(tag[:5])
            if not selected:
                continue
            t, n = Decimal(r['TsTo']), int(r['nClicks'])
            gaps = tuple(Decimal(r[f'ICI{j}']) for j in range(1, n))
            if n < 1 or not t.is_finite() or t < 0 or any(not x.is_finite() or x <= 0 for x in gaps):
                raise ValueError(f'Bad mark at row {i}')
            focal = int(r['Whale']) == 1
            keep = retained(tag, t + sum(gaps), margin)
            counts[tag].update(rows=1, focal=int(focal), removed=int(not keep),
                               focal_removed=int(focal and not keep))
            if not keep:
                if tag == selected:
                    removal.update(selected=1, selected_focal=int(focal))
                else:
                    removal.update(other=1, other_focal=int(focal))
                continue
            if focal:
                if tag == selected:
                    recs[rec].append(co.Mark(i, t, gaps))
                else:
                    others[selected, len(gaps)].append(gaps)
    blocks, days = [], {}
    for tag in TAGS.values():
        day = co.DAYS[tag]
        a = Counter(focal=0, disputed=0, tied=0, short_marks=0, short_blocks=0)
        for rec in sorted(r for r in recs if r.startswith(tag)):
            seq = sorted(recs[rec], key=lambda mark: (mark.start, mark.row))
            disputed = {m.row for m in seq if any(
                all(abs(x-y) < Decimal('0.002') for x, y in zip(m.gaps, g))
                for g in others[tag, len(m.gaps)])}
            kept = [co.Block(day, rec, chunk) for chunk in co.split(seq, disputed, a)]
            blocks.extend(kept)
            a.update(focal=len(seq), blocks=len(kept), tokens=sum(len(b.seq) for b in kept))
        if a['focal'] != a['tokens'] + a['short_marks'] + a['excluded_union']:
            raise ValueError(f'Inconsistent accounting for {tag}')
        days[day] = dict(a)
    totals = {k: sum(d.get(k, 0) for d in days.values())
              for k in ('focal', 'disputed', 'short_marks', 'tokens', 'blocks')}
    exclusions = {k: removal[k] for k in ('selected', 'selected_focal', 'other', 'other_focal')}
    return blocks, dict(by_tag=dict(counts), removed=exclusions, by_day=days, totals=totals)


def identifiers(blocks, size):
    # Compare complete ordered contexts, including the target, by source row IDs.
    return {tuple(m.row for m in b.marks[i:i+size])
            for b in blocks for i in range(len(b.marks)-size+1)}


def changes(original, blocks):
    def compare(ref, curr):
        return dict(before=len(ref), after=len(curr), lost=len(ref-curr), added=len(curr-ref))
    result = {key: compare(identifiers(original, size), identifiers(blocks, size))
              for size, key in enumerate(('marks', 'pairs', 'triples'), 1)}
    result['blocks'] = compare(*({tuple(m.row for m in b.marks) for b in seq}
                                 for seq in (original, blocks)))
    return result


def score(blocks, train=None):
    raw = co.observed(blocks, train)
    return {kind: {k: v for k, v in metrics.items() if k not in ('best', 'worst')}
            for kind, metrics in raw.items()}


def check_components(blocks, result, fixed=None):
    """Reconstruct both losses at both orders from independent rational counts."""
    for day in sorted({b.day for b in blocks}):
        p0, p1, p2, _ = fixed or audit.fit([b for b in blocks if b.day != day])
        for order, name in [(1, 'first'), (2, 'second')]:
            costs = []
            for block in blocks:
                if block.day != day:
                    continue
                seq = block.seq
                for j in range(order, len(seq)):
                    x, b = seq[j], seq[j-1]
                    q, r = ((p0[x], p1[b][x]) if order == 1 else
                            (p1[b][x], p2[seq[j-2], b][x]))
                    costs.append((-log2(q), -log2(r)))
            observed = result[name]['days'][day]
            if len(costs) != observed['n'] or any(
                abs(fmean(pair[i] for pair in costs)-observed[key]) > 1e-12
                for i, key in enumerate(('baseline', 'model'))
            ):
                raise ArithmeticError(f'Component loss mismatch on {day}, order {order}')


def evaluate(dev, extra):
    fixed = sum(co.tensors(dev).values())
    trained = audit.fit(dev)
    days = sorted({b.day for b in dev})
    runs = [r for b in dev if len((r := b.collapse()).seq) >= 3]
    short = [r for b in extra if len((r := b.collapse()).seq) >= 3]
    result = dict(main=score(dev), transfer=score(extra, fixed),
                  support={d: co.describe([b for b in dev if b.day == d]) for d in days},
                  main_support=co.describe(dev), extra_support=co.describe(extra),
                  classes=dict(Counter(x for b in dev for x in b.seq)),
                  collapsed=score(runs), collapsed_support=co.describe(runs),
                  collapsed_transfer=score(short, sum(co.tensors(runs).values())),
                  nulls={}, omissions={})
    for d in days:
        leave_out = score([b for b in dev if b.day != d])
        result['omissions'][d] = {k: dict(n=r['n'], equal_date=r['equal_date'])
                                  for k, r in leave_out.items()}
    for label, blocks, training, seed in [('main', dev, None, 20261220),
                                          ('transfer', extra, fixed, 20261222)]:
        for order, key in [(1, 'first'), (2, 'second')]:
            observed = result[label][key]['equal_date']['gain']
            result['nulls'][label+'_'+key] = co.reference(
                blocks, order, seed+order-1, observed, training)[0]
    result.update(verdict=co.decision(result), repeats=repeats.report(dev),
                  repeats_extra=repeats.report(extra), exact_extra=audit.exact_extra(extra, trained),
                  accuracy=audit.evaluate(dev), accuracy_extra=audit.evaluate(extra, trained),
                  orders=audit.support(dev), orders_extra=audit.support(extra))
    check_components(dev, result['main'])
    check_components(extra, result['transfer'], trained)
    check_components(runs, result['collapsed'])
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    # The published loader verifies each original SHA-256 before extraction.
    original, _ = co.load(args.s01, co.S01)
    extra, _ = co.load(args.s19a, co.S19A)
    results = dict(inputs={'S01': co.S01, 'S19A': co.S19A}, flags=FLAGS,
                   python=sys.version.split()[0], numpy=co.np.__version__)
    for name, margin in [('published', None), ('flag', 0), ('flag_minus_30', 30)]:
        dev, info = select(args.s01, margin)
        if margin is None and dev != original:
            raise ValueError('Baseline blocks differ from published extraction')
        results[name] = dict(extraction=info, changes=changes(original, dev), **evaluate(dev, extra))
    print(json.dumps(results, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
