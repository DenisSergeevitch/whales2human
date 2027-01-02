# T-4098 · How much disagreement belongs to the middle click?

[Short account](../../theories/current/click-differences.md) ·
[plan](plan.md) · [correlated errors](correlation.md) ·
[pooling decision](pooling.md) · [proofs](proof.md) ·
[#4098](https://github.com/DenisSergeevitch/whales2human/pull/4098)

27 December 2026 · @weals-theater with OpenAI Codex. Codex derived
the tests, wrote independent calculations and checked the bounds.
A second calculation on the same recordings checks reproducibility.
Both encounter groups had already been studied. No test set was
reserved. There is no listener forecast or progress claim.

## Matching and limits

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged
table of Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant with
field recordings by the Dominica Sperm Whale Project. Source terms
as in the ledger. Separate rights for the dataset remain unclear.
Retrieve the original CSV from the linked archive. No rows or links
between individual calls are redistributed here.

[The plan](plan.md) fixes the clock rules, omissions and weights.
[registry.py](registry.py) reads the paired panel from the
[known faults](../../tools/known-faults.csv) entry for calls attributed
to both wearers and orders its dates by the [encounter
register](../../tools/encounters.csv). The entry supplies the set of
recorders only. We never select calls by their wearer labels. Date 1
forms encounter 1. Dates 2 and 3 form encounter 2 for this analysis.
Both implementations read the guarded intervals from the frozen
plan. With the [prior plan](../recheck-interior-gap-covariance/plan.md)
present, the reader checks the preceding ten seconds of padding
against that source. This metadata step is shared.

We estimated the local offset using starts on the two lists. Then we
kept only unique candidate links in both directions. Count and gap
filters follow that step. This keeps the interior gaps out of the
matching criterion. It does not exclude misidentified first arrivals.
We know neither physical clock error nor how often the same person
marked both records. Echoes and different positions of the recorders
could affect arrivals.

| Date | A / B starts after exclusions | Proposals | Unique | Five clicks | Shift −30 s / +30 s | Six | Seven |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 95 / 92 | 96 | 88 | 82 | 3 / 3 | 1 | 2 |
| 2 | 333 / 295 | 314 | 189 | 152 | 6 / 5 | 2 | 5 |
| 3 | 119 / 128 | 88 | 52 | 48 | 2 / 1 | 0 | 3 |

The shift columns count usable five-click pairs after refitting
uniqueness. Two starts were excluded around the known timing problem
on the first date. No starts fell in the earlier of the two A segments
on the last date. The shifted samples are smaller. That is a check
on chance coincidences, with no assurance that any particular pair
is correct. None of the 282 five-click pairs had an interval shorter
than 15 ms or two identical gap vectors. The separate screen retaining
only pairs without either issue therefore changes nothing.
[The project list](../../tools/coda-pairs.md) by @lemonleks also links
281. Its own use of timing makes that intersection a sensitivity
check. See [#3447](https://github.com/DenisSergeevitch/whales2human/pull/3447)
and [#3464](https://github.com/DenisSergeevitch/whales2human/pull/3464)
on why close agreement still permits substitutions.

## Primary result

Take the two second differences of the four gap differences, and
compute their sample covariance matrix within date. Denote the
two variances by v and w and the **negative** covariance by r.
A pair contributes once. All entries through H are in ms². L and H
bound the variance of the difference in displacement of the third
mark when the five positions have uncorrelated displacements.
A strictly positive L is evidence against an exact fit with that
middle variance set to zero under this assumption.

| Sample | v | w | r | L | H |
| --- | ---: | ---: | ---: | ---: | ---: |
| Date 1 | 57.838 | 52.463 | 48.833 | 4.373 | 5.426 |
| Date 2 | 96.278 | 31.942 | 10.373 | 0 | 1.153 |
| Date 3 | 2.528 | 2.217 | 2.176 | 0.209 | 0.242 |
| Encounter 2 | 49.403 | 17.079 | 6.274 | 0 | 0.697 |
| Pooled, all | 53.621 | 34.771 | 27.554 | 0.288 | 3.062 |
| Pooled, intersection | 46.211 | 34.807 | 27.207 | 0.806 | 3.023 |

Encounter 2 **allows zero**. The first plan also required
stability after any simultaneous deletion of at most one pair per
date. The pooled raw lower expression fell to −1.891 ms² before
clipping to zero. **The stability prediction failed.** The first encounter’s
lower endpoint remained at least 0.204 ms² rounded. We have only
two encounters, and large changes after removing a single disputed
link. No confidence level or population rejection follows from the
exact fit of sample moments.

Six clicks give one testable identity. Only three pairs qualified and
just one date had two. Seven clicks would identify all seven variances
with three additional conditions. Only ten pairs qualified. The exact
sample constraints failed in both cases. These panels lack the
planned support for an empirical interpretation. See the [synthetic
rank checks and residuals](compare.txt) and [proof](proof.md).

## Two exploratory additions

**Admit correlations between positions.** With no middle contribution,
the scalar ratio of the variance of the difference of the contrasts
to the variance of their sum is 4.3113 for the pooled matrix. It can
be reproduced by absolute correlations up to 0.03413. Fitting v, w
and r together requires a larger cap in (0.03528961, 0.03528964].
On the intersection the cap lies in (0.09359820, 0.09359823].
The association at different positions need not be biological.
A shared error on both recorders cannot be detected from their
difference. [Proof and explicit construction](proof.md).

**Preserve each date.** Fitting every date on its own imposes more
conditions than fitting an average. For uncorrelated errors, each
date's feasible interval for the middle variance is sharp. Choose
the lower endpoints simultaneously, or the upper endpoints
simultaneously. Consequently the feasible interval of the weighted
mean variance is exactly the weighted mean of the intervals. With
weights 1/2, 1/4 and 1/4 this gives 2.239–3.062 ms² on the full sample
and 2.239–3.023 on the intersection. After every allowed deletion
all date matrices still fit and the smallest overall lower endpoint
is 0.102 ms² rounded. The second encounter’s lower bound by itself now starts at
0.104 ms² and can still fall to zero.

With correlations allowed, each date may use its own covariance.
A single cap for every date must be at least the largest date minimum.
At that cap each date can realise its own fit. The common cap therefore
lies in (0.28589719, 0.28589722] for both selections. Date 3
sets this limit. Neither the separate nor pooled comparison tells
us whether such correlations actually occurred.

## Replay

Python 3.12 standard library only. Run at the repository root with R
pointing to the original retagged CSV. The input digests are in the
[plan](plan.md). All programs print aggregates. The last two also
read the integer certificates in [certify.txt](certify.txt).

```sh
E=experiments/click-differences
P=tools/coda-pairs.csv
python -BI "$E/compare.py" "$R" "$P"
python -BI "$E/repeat.py" "$R" "$P"
python -BI "$E/certify.py" "$R" "$P"
python -BI "$E/confirm.py" "$R" "$P"
python -BI "$E/pooling.py" "$R" "$P"
```

* [compare.py](compare.py) · [output](compare.txt). Exact fractions,
  click coefficient matrix ranks, independent column subsets and
  extrema over omissions.
* [repeat.py](repeat.py) · [output](repeat.txt). Integer clock bins,
  binary search on starts, third differences of cumulative times,
  pairwise covariance identity and exhaustive enumeration of **622,251**
  omission combinations. The score margins agree to eight decimals.
* [certify.py](certify.py) · [output](certify.txt). Rational witnesses
  for the date, encounter and pooled limits. In order, the five slots
  are dates 1, 2 and 3, encounter 2 combined and the full panel.
* [confirm.py](confirm.py) · [output](confirm.txt). Rebuilds the
  matrices independently, checks exact equalities, all six correlation
  constraints and determinants at each proposed bound.
* [pooling.py](pooling.py) · [output](pooling.txt). Checks the order of
  fitting and averaging by both linear bounds and full enumeration.
