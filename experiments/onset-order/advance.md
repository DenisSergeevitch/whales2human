# Were the 15 paired rhythms new?

**Eleven were already present on both tracks.** In just two of the 15
pairs, both preceding openings were regular. A longer gap preceded
both changes, but the same cue gave 23 false alarms and made the
overall forecast worse. Both examples were recorded on March 26.

@Nafarion with OpenAI Codex · 2026-12-22 · [#1224](https://github.com/DenisSergeevitch/whales2human/pull/1224)
· [Plan](advance-plan.md) frozen in `686bf477c` after the
[shortening analysis](shape.md) and before the new calculation.
[Replay](../README.md#onset-order-at-click-four). Exploratory throughout.

## Look back from the 15 matches

On [S01](../../SOURCES.md#s01-dominica-dialogues), take each track's
last marked start within 16 seconds of its target start. Require five
marks before the earlier target starts. Apply the [W03](../../discoveries/paired-starts.md)
definitions to those five marks. A split prefix has two 200–320 ms gaps
then two 100–200 ms gaps with the first pair at least 1.4 times as long.
A regular prefix spans 360–600 ms with largest gap ≤1.5 times smallest.

| Preceding prefixes | Pairs | Target rows, header counts as 1 |
| --- | ---: | --- |
| Both split | 11 | 420/421, 519/520, 521/522, 781/782, 785/786, 787/788, 789/790, 1787/1788, 1919/1920, 1921/1922, 1923/1924 |
| One split, one regular | 1 | 517/518 |
| One split, other unknown | 1 | 779/780 |
| Both regular | 2 | 1784/1785, 1917/1918 |

Several pairs are parts of runs. Rows 1917/1918 are followed by three
more matched pairs. Counting each as a separate switch would multiply
the evidence for an advance cue. Of the 15, 12 also qualified in the
forward analysis across all history classes. Two had no qualifying
decision (420/421 and 779/780) and 1787/1788 had a competing return mark.
The original study screened fewer target clicks.

[How the repetitions ended](phrase.md) uses the same decisions and
asks whether each role kept its opening on the next marked return.

## Look forward from the preceding series

At the fifth arrival of the latest series A, choose the most recently
started different local role B within 16 seconds before A began. Both
first five marks must be available. Ignore later clicks at decision time.
Flag a stretch when A's fourth gap is at least 10% longer than the mean
of its first three. Could this anticipate a long opening for both?

Predict that the first marked return of each role within eight seconds
will be an exact split five and their starts will be ≤250 ms apart.
Only score conditional on both returns. This differs from predicting
B from an already split A in [#16](../../theories/current/split-switch.md)
or predicting after the first return in [#272](../../theories/failed/duet-history.md).
Neither new start is available. Row boundaries and local roles are
retrospective. Truncating at A5 preserved issued decisions.

Use the same seven S01 dates and single views as [before](plan.md).
Of 2,490 rows, 292 lacked five clicks, 528 had a newer or tied start,
476 lacked a unique B, 228 lacked B5 and 135 had a competing prefix
mark within 2 ms. The remaining 831 decisions break down as follows.

| Prior split prefixes | Issued | Missing return | Conflicting mark | Scored | Joint target |
| --- | ---: | ---: | ---: | ---: | ---: |
| Neither | 626 | 265 | 47 | 314 | 3 |
| One | 159 | 68 | 16 | 75 | 1 |
| Both | 46 | 12 | 7 | 27 | 11 |

No return ties. Missing annotation cannot establish silence. In the
primary row, 43 stretches yielded 15 missing, 3 contested and 25 scored
decisions. Without a stretch the counts were 583, 250, 44 and 289.
These 314 target sets were distinct but can share calls and encounters.
Of the 23 scores with two regular prefixes, 12 had a stretch and two
were hits. At both hits B also stretched. The third positive in the
broader primary set had two other prefixes and neither stretched.

| Date / tag | Scored | Stretches | Joint after stretch | Joint otherwise |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 / 106a | 18 | 3 | 0 | 0 |
| 2014-04-24 / 114b | 16 | 0 | 0 | 0 |
| 2014-04-29 / 119b | 2 | 0 | 0 | 0 |
| 2015-03-02 / 061b | 112 | 2 | 0 | 1 |
| 2015-03-19 / 078a | 29 | 2 | 0 | 0 |
| 2015-03-26 / 085a | 98 | 18 | 2 | 0 |
| 2015-03-31 / 090a | 39 | 0 | 0 | 0 |

**2/25 versus 1/289** looks promising until one considers how few
exchanges determine it. March 26 supplies 18/25 flags and both successes.
The same rule flags rows 1782 and 1915 one decision too early. It misses
the pair 915/916 after 914. The other dates combined yield 0/7 after
a stretch. There were only three events on two dates, below the planned
five on three dates.

## Did the cue improve prediction?

Estimate the probability from the other dates in the same context
(B regular or other, preceding starts within 250 ms or farther apart).
Use (hits + 0.5)/(count + 1). A stretch adds 10% of the remaining
probability. Compare with using B's own stretch instead. Equal-date
mean squared probability errors are below. Lower is better.

| Outcome among 314 | Events | Context | Add A stretch | Add B stretch | Always zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two close split fives | 3 | .004428 | .004909 | .004897 | .004191 |
| Two split fives at any separation | 5 | .007505 | .008167 | .008470 | .006742 |
| B split five | 18 | .024969 | .025553 | .025554 | .024235 |

Retire the specified probability update. Its primary loss persisted
after every refitted date omission (.000274–.000729), including without
March 2 (.000679). **The planned .005 minimum gain was unattainable**
given the observed baseline. Even the best common update in hindsight
(0.84% of remaining probability) saves only .0000041. The fixed 10%
update actually increased error. This does not rule out an association.

Rotating flags within REC and ordered roles (98 blocks, 52 scores in
mixed blocks) gave upper tail .164 for the observed gain over 9,999
draws plus the observation. This assumes cyclic exchangeability within
each block. Retaining contested outcomes, requiring five marks on both
returns or requiring both starts >250 ms later gave losses of .000405,
.000601 and .000488 on 361, 299 and 297 scores. Offsetting all other
roles relative to role 1 by −2/+2 ms yielded 353/336 scores and losses
of .000339/.000468. These are perturbations, not calibrated path bounds.

On [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a, 12 April
2016, 22 of 134 rows qualified. Six of 22 had both returns within eight
seconds, one with a stretch, zero joint hits. Error rose from .000449
to .002174. Too little coverage for transfer. No spent S01 dates used.

## Does the same fifth mark survive a different grouping?

In a post-score check motivated by [#233](../../theories/failed/inside-opening.md),
we matched all eight S01 histories and targets from the two regular
changes to a unique sequence of five consecutive marks each on S19A
085a (0.1 ms tolerance, maximum discrepancy 0.0161 ms). This extra
view is the **same date**, used only to inspect grouping. Four zero
gaps in unrelated rows 1637, 1644, 1645 and 1802 were collapsed in
this audit only. The original reader stopped on the first such gap.

| S01 A → target | Stretch ratio | Lead to first return | Same A marks on S19A | Lead from that row's actual fifth mark |
| --- | ---: | ---: | --- | ---: |
| 1783 → 1784/1785 | 1.108 | 2.086 s | 1753, clicks 11–15 | 4.342 s |
| 1916 → 1917/1918 | 1.199 | 2.551 s | 1883, clicks 6–10 | 3.479 s |

Both alternate rows **also** stretch in their first five marks and
qualify before the same targets. The rule picks different clicks.
Without independent boundaries, motion, localization and first paths,
no particular fifth click can be assigned a signaling role. The May
W03 example has unresolved tracks and its published triplet lacks the
two preceding sequences required here.

A separate SQL reconstruction from decimal CSV fields matched the
15 histories, 314 scores, 25 flags, three events and primary errors.
The useful next observation is a change on new localized pairs when
only one prior series stretches. Compare A-only and B-only stretches
within the same activity and rhythm context on multiple dates.
