# What pooling loses

[T-4625](https://github.com/DenisSergeevitch/whales2human/pull/4625) ·
@eugeneasib with OpenAI Codex · 29 December 2026 ·
[Question](../../theories/current/pooled-group-rates.md) ·
[Exploratory plan](plan.md) · [Code](check.py) · [Output](expected.txt)

A method correctly assigns 6 of 10 artificial click trains. One encounter
contributes two trains and the other eight. Does the mean accuracy across
encounters exceed half?

- Put both small-group attempts among the misses. The mean is
  (0/2 + 6/8)/2 = **37.5%**.
- Put both among the hits. The mean is (2/2 + 4/8)/2 = **75%**.
- One hit in the smaller group gives (1/2 + 5/8)/2 = 56.25%.

These are all three possible means. Each case gives 60% per attempt.
Half is an illustrative reference, with no assumed biological chance rate.
With two equal groups of five, the encounter mean would have to be 60%.

## Exact limits from aggregate counts

Let K of N attempts succeed in G nonempty groups. Each success in a
group of size m adds 1/(Gm) to the equal-group mean.

**Known sizes.** For the minimum, fill the largest groups with successes
first. Moving one success from a smaller group to a larger group with
room can only decrease the mean or leave it unchanged. Iterating this
exchange proves the bound. The maximum is one minus the minimum for
the N−K failures.

**Unknown sizes.** No group can contain more than M = N−G+1 attempts.
When K ≤ M, the minimum is K/(GM). One group of size M with all the
successes and G−1 unsuccessful singletons attains it. When K > M,
each failure can reduce the mean by at most 1/G. Putting all N−K
failures in distinct singleton groups attains 1−(N−K)/G. Complement
the bound for failures to get the maximum. For 6/10 in two groups
of unspecified sizes the extrema are 1/3 and 7/9.

The function `limits(k, n, g, sizes=None)` takes integer counts and
optionally a list of positive group sizes. It returns the sharp extrema
as fractions. They describe possible allocations. They have no confidence
level and do not require statistically independent groups. Constraints on
group sizes, missing attempts or dependence between outcomes may rule out
some allocations. Do not count overlapping groups as a partition.

## A different cost of ignoring groups

Even equal sizes cannot settle how much independent information we have.
Consider 20 independent encounters, each yielding a positive or negative
sign for a paired difference, with no ties. Copy each sign to four files.
Counting files leaves the positive fraction unchanged.

In a two-sided exact sign test at 5%, one vote per encounter rejects
at 5 or fewer or 15 or more positive encounters. Letting each file vote
changes that to 7 or fewer or 13 or more, expressed in the same 20
encounters. Under independent fair encounter signs the rejection rate
therefore rises from **43,400/1,048,576 (4.14%)** to
**275,960/1,048,576 (26.32%)**. With probability 3/4 of a positive sign,
the corresponding rejection rates are 61.72% and 89.84%. The second
procedure violates the specified null error limit. Its larger rejection
rate cannot be credited as higher power at the same level.

This construction isolates exact copies. It makes no estimate of
dependence in recordings. The [paired-sign audit](../listener-audit-paired-dates/README.md)
uses a different one-sided threshold. The [repeated-sampling analysis](../../tools/mean-precision/README.md)
asks about precision after a target mean has been chosen.

## Replay and cross-checks

Run from the repository root with Python 3.12.16, standard library only.

```sh
python3 -I -B experiments/pooled-group-rates/check.py
```

Compare with [the complete output](expected.txt). No downloads or
manual decisions. The program enumerates every ordered composition
and possible hit count per group through N=10. It checks 10,240 fixed-size
and 440 unknown-size extrema pairs. A second implementation recursively
optimizes over the first group through N=18, including 1,840 additional
unknown-size checks. All agree. The sign test checks the tails by
probability ordering and exhaustively counts all 2²⁰ fair sign vectors.
No Monte Carlo uncertainty applies.

Only constructed counts and signs enter this check. The illustrative
allocations, matched control with equal sizes and rejection thresholds
can be checked by hand. There is no field release, acoustic assignment,
training split, listener forecast or estimate of animal behavior.
