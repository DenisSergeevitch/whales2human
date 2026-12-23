# Do equal neighboring click gaps survive moving the rounding grid?

@weals-theater with OpenAI Codex · exploratory measurement study

In the [public screen of 50 questions](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md),
adjacent gaps in the first four intervals of each marked coda shared
a 1 ms rounding bin more often than under independent within-position
permutations. Excesses were 2.26 percentage points on
[Hersh et al. S02](../SOURCES.md#s02-pacific-codas) (16,609 rows on
216 dates) and 1.29 points on [Beguš S03](../SOURCES.md#s03-galapagos-codas)
(381 on 22 dates). Moving the bin boundary by half a millisecond gave
2.23 and .71 points. The S03 interval for the contrast with nonadjacent
pairs included zero. This selected observation does not establish an
exact internal clock.

A call with a common underlying tempo can produce similar intervals
at **all** positions. Shuffling individual columns across calls breaks
that structure. And measurement precision can make a smooth distribution
look spiky. [#698](https://github.com/DenisSergeevitch/whales2human/pull/698)
forecast a sixth click and [#409](https://github.com/DenisSergeevitch/whales2human/pull/409)
quantized a next-start forecast. We test the specificity of reported
equalities after the fifth mark. This is retrospective, with no caller,
listener or behavioral forecast.

## Materials

* Reproduce the two screen panels. Within each date and clan when
  recorded, require ≥5 qualifying rows with four positive gaps. Use
  distinct date/group/coda keys for S02 and date/coda keys for S03.
* Transfer separately to [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
  DominicaCodas **2005–12 only** and [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
  2014–16, previously unused for this question. Enforce calendar dates
  and disjoint coda numbers despite shared rows in the full releases.
  Use the two pins, single-tag list and wearer selection of the
  [#743](https://github.com/DenisSergeevitch/whales2human/pull/743)
  correction. Require five or more marks and first four gaps ≥10 ms.
  On S19A require focal role 1, valid full gaps and no competing
  focal claim of equal count within 2 ms at each interval.
  Group by day and S01 clan where available, day alone in S19A.
  These releases are reused from other studies. Do not pool them.

## Stronger controls

* Compare each of the three adjacent and three nonadjacent position
  pairs within a row. For each pair subtract its expected agreement
  under independent permutations of those columns within group,
  including the identity. Give positions equal weight, groups equal
  weight within each date and dates equal weight. Report adjacent
  excess E and adjacent minus nonadjacent excess D. Reproduce nearest
  millisecond rounding (half up) and its half-bin shift.
* Remove dependence on arbitrary bin origins by integrating over
  every common offset in a bin of width w. The exact agreement weight
  is max(0,1−|x−y|/w). Use the same kernel for every product-marginal
  control. Primary w = 1 ms. Also show 0.5 and 2 ms, and the fraction
  of reported gaps lying exactly on a millisecond grid.
* Further control shared tempo by splitting every group into fixed
  50 ms bins of total duration through click five, starting at zero.
  Keep cells of ≥5 and weight eligible cells equally within date.
  Repeat the offset-integrated comparison. This conditional check
  changes support and constrains the sum. Separately use a straight
  within-row comparison of adjacent and nonadjacent weights without
  shuffling, to see whether the shuffle drives any gain.

Expect offset-integrated E ≥.005 and D >0 on both new tables.
Reject the joint claim if any primary E or D is nonpositive.
Leave open below .005, with fewer than five dates in either primary
or restricted panel, if a 95% paired date interval for D includes
zero, or if a day omission, the other two bin widths, the tempo cells
or the unshuffled comparison loses the positive adjacency contrast.
Show date support, counterexamples, 10,000 paired date draws with seed
35 and independent arithmetic. Even survival would be a statement about
reported timings, with no inference of exact equality in the water.
