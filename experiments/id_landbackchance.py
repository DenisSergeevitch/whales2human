"""Exact random veto distribution conditional on daily issue counts."""
import csv
from collections import defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def daily(c, w, r):
    weights = {k: Fraction(comb(c, k)*comb(w, r-k), comb(c+w, r))
               for k in range(max(0, r-w), min(r, c)+1)}
    assert sum(weights.values()) == 1
    return weights


def summarize(period, day, rows):
    distribution = {0: Fraction(1)}
    correct_loss = wrong_loss = substitute_loss = 0
    expected = Fraction(0)
    for row in rows:
        c, w, s, kc, kw, ks = (int(row[k]) for k in (
            'correct', 'wrong', 'substitute', 'kept_correct', 'kept_wrong', 'kept_substitute'))
        assert 0 <= kc <= c and 0 <= kw <= w and 0 <= ks <= s
        assert max(c+w, s) <= int(row['queries'])
        r = c+w-kc-kw
        correct_loss += c-kc
        wrong_loss += w-kw
        substitute_loss += s-ks
        expected += Fraction(c*r, c+w) if c+w else 0
        combined = defaultdict(Fraction)
        for k, p in daily(c, w, r).items():
            for j, q in distribution.items():
                combined[j+k] += p*q
        distribution = combined
    assert sum(distribution.values()) == 1 and correct_loss in distribution
    assert sum(k*p for k, p in distribution.items()) == expected
    tail = sum(p for k, p in distribution.items() if k <= correct_loss)
    return dict(period=period, day=day, lost_correct=correct_loss,
                removed_wrong=wrong_loss, expected_lost_correct=expected,
                expected_removed_wrong=correct_loss+wrong_loss-expected,
                removed_substitutes_observed_and_expected=substitute_loss,
                probability_at_most_observed_loss=tail,
                loss_probability=' '.join(f'{k}={p}' for k, p in sorted(distribution.items())))


def main(source):
    periods = defaultdict(dict)
    with source.open(newline='') as f:
        for row in csv.DictReader(f):
            day = row['day']
            if len(day) != 10 or day[4] != '-':
                continue
            group = periods[row['period']]
            assert day not in group
            group[day] = row
    assert sorted(sum(int(r['queries']) for r in g.values()) for g in periods.values()) == [30, 102]
    out = []
    for period, group in periods.items():
        out.extend(summarize(period, d, [r]) for d, r in sorted(group.items()))
        out.append(summarize(period, 'all', group.values()))
    with (HERE/'id-landbackchance.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE/'id-landback.csv')
