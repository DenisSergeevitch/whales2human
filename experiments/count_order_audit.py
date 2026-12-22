"""Post-result copying and persistence audit. See count-order-checks.md."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import pairwise, permutations, product
import json
from math import factorial, fsum, log2, prod
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count_order as co


def fit(train):
    # Exact rational probabilities make ties independent of floating-point rounding.
    seqs = [b.seq for b in train]
    tokens = Counter(x for s in seqs for x in s)
    pairs = Counter(t for s in seqs for t in pairwise(s))
    triples = Counter(t for s in seqs for t in zip(s, s[1:], s[2:]))
    labels = range(4)
    q = Fraction(2*sum(pairs[b, b] for b in labels)+1, 2*pairs.total()+2)
    p0 = tuple(Fraction(2*tokens[x]+1, 2*tokens.total()+4) for x in labels)

    def smooth(n, prior):
        return tuple((v + 4*p)/(sum(n)+4) for v, p in zip(n, prior))

    p1 = {b: smooth([pairs[b, x] for x in labels], p0) for b in labels}
    p2 = {(a, b): smooth([triples[a, b, x] for x in labels], p1[b])
          for a, b in product(labels, repeat=2)}
    repeat = {b: tuple(q if x == b else (1-q)*p0[x]/(1-p0[b]) for x in labels)
              for b in labels}
    return p0, p1, p2, repeat


def predict(block, fitted, order):
    def mode(p):
        return p.index(max(p))

    p0, p1, p2, repeat = fitted
    s = block.seq
    for j in range(order, len(s)):
        b, x = s[j-1:j+1]
        choices = dict(copy=b, mode=mode(p0), P1=mode(p1[b]))
        if order == 2:
            choices['P2'] = mode(p2[s[j-2], b])
        hit = {k: int(v == x) for k, v in choices.items()}
        r, one = -log2(repeat[b][x]), -log2(p1[b][x])
        yield dict(**hit, changed=int(choices['P1'] != b), better=int(hit['P1'] > hit['copy']),
                   worse=int(hit['P1'] < hit['copy']), R_loss=r, P1_loss=one, gain=r-one)


def summarize(rows):
    n = len(rows)
    totals = {k: fsum(r[k] for r in rows) for k in rows[0]}
    means = {k: v/n for k, v in totals.items()}
    parts = {}
    for key, same in [('repeat', 1), ('switch', 0)]:
        group = [r for r in rows if r['copy'] == same]
        sums = {k: fsum(r[k] for r in group) for k in ['R_loss', 'P1_loss', 'gain']}
        parts[key] = dict(n=len(group), totals=sums,
                          conditional={k: v/len(group) for k, v in sums.items()} if group else {})
        means.update({key+'_'+k: v/n for k, v in sums.items()})
    return dict(n=n, totals=totals, means=means, **parts)


def evaluate(blocks, fixed=None):
    days = sorted({b.day for b in blocks})
    models = {day: fixed or fit([b for b in blocks if b.day != day]) for day in days}
    result = {}
    for order, name in [(1, 'first'), (2, 'second')]:
        rows = {d: [r for b in blocks if b.day == d for r in predict(b, models[d], order)]
                for d in days}
        daily = {d: summarize(group) for d, group in rows.items()}
        pooled = summarize([r for group in rows.values() for r in group])
        eq = {k: fmean(v['means'][k] for v in daily.values()) for k in pooled['means']}
        result[name] = dict(days=daily, pooled=pooled, equal_date=eq)
    return result


def support(blocks):
    def sizes(values):
        return dict(changeable=sum(n > 1 for n in values), corpora=prod(values),
                    histogram=dict(sorted(Counter(values).items())))

    weak = [factorial(len(b.seq)) // prod(factorial(n) for n in Counter(b.seq).values())
            for b in blocks]
    exact = [len(co.alternatives(b.seq)) for b in blocks]
    return dict(blocks=len(blocks), composition=sizes(weak), pairs=sizes(exact))


def exact_extra(blocks, fitted):
    # Only sw103a. Blocks contribute independently with fixed S01 training counts.
    p0, p1, _, _ = fitted

    def bits(seq):
        return fsum(log2(p1[b][x]/p0[x]) for b, x in pairwise(seq))

    n = sum(len(b.seq)-1 for b in blocks)
    observed = fsum(bits(b.seq) for b in blocks)/n
    choices = [[bits(s) for s in sorted(set(permutations(b.seq)))] for b in blocks]
    sample = [fsum(values)/n for values in product(*choices)]
    hits = sum(v >= observed - 1e-12 for v in sample)
    return dict(observed=observed, mean=fmean(sample), minimum=min(sample), maximum=max(sample),
                total=len(sample), hits=hits, upper=hits/len(sample))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Keep results outside the checkout')
    dev, _ = co.load(args.s01, co.S01)
    extra, _ = co.load(args.s19a, co.S19A)
    trained = fit(dev)
    result = dict(main=evaluate(dev), transfer=evaluate(extra, trained),
                  support=dict(main=support(dev), transfer=support(extra)),
                  exact_transfer=exact_extra(extra, trained))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(result['main']['first']['equal_date'])
    print(result['exact_transfer'])


if __name__ == '__main__':
    main()
