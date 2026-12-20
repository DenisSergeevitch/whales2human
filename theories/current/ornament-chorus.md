# T-115 · Does an ornament predict the other whale's change of chorusing?

**A published cross-whale claim survives its strongest rival here, but on
too few independent dates to count as replicated.** After an ornamented
coda, the chorusing pattern changed in 78 of 150 cases against **64.66
expected** from other codas at the same distance from the end of the same
recording's call block (Mantel–Haenszel odds ratio **1.60**, permutation
p = 0.016). Ornaments sitting at sequence ends did not explain it. Two dates
carry most of the excess, and resampling dates gives a range of 0.85 to 2.19
that includes no effect.

## The claim and its rival

[Sharma et al. 2024](../../SOURCES.md#s01-dominica-dialogues) label 151 of
3,840 Dominica codas as **ornamented**: an extra final click on an otherwise
standard rhythm. Their notebook `code/5-ornament.ipynb` states that
ornamented codas "from the leading whale are disproportionately succeeded by
a change in chorusing behavior from the following whale", 93/150 versus
1524/2985 for other codas (Fisher OR 1.56, p = 0.009, codas pooled over all
13 dates).

"Chorusing" is their timing definition. Rows on one recording form a block
while starts are under 12 s apart. Two consecutive starts under 2 s apart
form a pair. A change means the coda's own pair state differs from one of
the next four, **or the coda is the last in its block**.

The same notebook shows that ornaments cluster at the start and end of
sequences. That gives the strongest rival: position alone, plus the credit
for being last, could make ornaments look predictive. A signal predicts that
the excess survives when ornaments are compared with other codas at the same
distance from the block end, without the end credit.

## Test and result

[Plan committed before scoring](../../experiments/ornament-plan.md). We use
the authors' labels unchanged and reproduce their counts exactly. The primary
score drops the end credit and stratifies by recording book × codas remaining
in the block (0, 1, 2, 3, 4, 5+). Labels are permuted 2,000 times within
strata.

| Check | Ornamented | Comparison | Odds ratio |
| --- | ---: | ---: | ---: |
| Published count, end credit included | 93/150 | 1524/2985 | 1.56 |
| Changes that came only from the end credit | 15 of 93 | | |
| End credit removed, no position control | 78/150 | 1340/2985 | 1.33 |
| **Primary: same book and position** | **78/150** | **64.66 expected** | **1.60**, p = 0.016 |
| Without 2015-03-02 (67 of 150 ornaments) | | | 1.32 |
| One tag per date (S3) | 126 ornaments | | 1.96, p = 0.004 |
| Change made by a different role (S4) | 53/150 | 46.89 expected | 1.23, p = 0.15 |

By the frozen rule (OR ≥ 1.30, p < 0.05, above 1 without the largest date),
the claim **survives the position control**.

## Trying to break it (post hoc)

These checks were [written down after the primary score and before running
them](../../experiments/ornament-plan.md#amendment-1--after-the-primary-score-before-these-checks-post-hoc).

| Check | Result |
| --- | --- |
| Compare only within the same block | OR 1.95 |
| Use every other coda as a control | OR 1.52 (3,670 controls) |
| Compare with the same caller's codas | OR 1.72 |
| Are "pairs" two whales? | 1,092 pairs from different roles, 26 from one role |
| Dates above vs below expected | 7 vs 4 |
| **Resample the 13 dates** | **0.85 to 2.19** |

The size of the effect holds under every choice of control. The pairs are
almost all between two whales, so a changed pair state does involve a second
animal. S4 asked for more: that the changed coda itself belong to another
role. That version is weaker (OR 1.23) and not separable from chance here.

The evidence rests on dates. On 2014-04-16, 10 flips occurred against 5.77
expected; on 2015-03-02, 39 against 30.70. Together these two dates hold
about 94% of the excess. Four of eleven dates with a comparison went the
other way. By the rule fixed beforehand the result is **fragile**.

| Date | Ornamented | Flips | Expected |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 14 | 10 | 5.77 |
| 2015-03-02 | 67 | 39 | 30.70 |
| 2015-03-19 | 15 | 8 | 7.47 |
| 2015-03-26 | 14 | 8 | 6.29 |
| 2015-03-31 | 12 | 4 | 4.81 |
| 2015-04-01 | 7 | 2 | 1.44 |
| 2015-04-07 | 3 | 0 | 0.15 |
| 2015-04-10 | 4 | 1 | 2.73 |
| 2015-04-25 | 4 | 2 | 2.57 |
| 2015-05-13 | 5 | 2 | 1.66 |
| 2015-05-14 | 2 | 2 | 1.08 |

On 2014-04-24 (one ornament) and 2014-04-29 (two) neither the ornaments nor
their comparison codas flipped. These two dates are ties.

## Independent check

A second implementation was written blind to our script and outputs, from the
plan and the notebook. It matched every count above: the published 2×2, S1,
S2, the primary 1.6005 (p 0.0155), S4 1.2324 and all per-date expectations.
It added three observations, recorded here unchanged.

- Without 2015-03-02 the odds ratio stays above 1 (1.32), as the rule
  requires, but its own permutation p is **0.18**.
- In **48 of the 78** ornamented flips, the first coda in a different state
  comes from the same local role as the ornament. Pairs join two whales, but
  the change is most often seen on the caller's own next coda.
- Pairs are formed greedily from the left. In 110 runs of two or more close
  starts, one extra coda shifts which codas count as paired, so a state can
  flip by construction. The authors' control window also looks four codas back
  and only three forward. Neither is specific to ornaments, but both make
  "change of chorusing" a coarse outcome.

## What this means, and what it cannot show

The published association is **not an artefact of ornaments marking the end
of a sequence**. It is not yet shown to be a response by the *other* whale:
most flips appear first on the caller's own next coda. It may also be a
property of two recording days, for
example one group or one exchange style that both ornaments and switches in
chorusing. The direction of influence is not established: the "change" can
start before the ornament is heard, because the window includes the
ornamented coda's own pair state. Chorusing is defined from start times in a
partial annotation. It says nothing about meaning.

**Next decisive test.** Freeze this rule (authors' ornament definition,
book × remaining strata, end credit removed) and score it once on ornaments
labelled by another team on new dates, for example the 2023 birth encounter
([S05](../../SOURCES.md#s05-birth-encounter)) after a blind ornament
labelling, or new DSWP recordings. An effect that only depends on the two
dates above should vanish there.

[Replay](../../experiments/README.md#ornaments) · [Log](../../LOG.md) · [Rules](../../AGENTS.md)
