# T-182 · Adding spectral shape did not give reliable names

**Retire this classifier.** On five later dates with usable series
it said unknown for all 87 calls from enrolled whales. It gave a
name to 21 of 137 calls from outside the library. Every name it
issued was wrong. A learned model using only pulse interval got
7/87 right and misnamed 13/137 outsiders on the same recordings.

This is a prerequisite for [T02](../current/shared-rhythm.md).
Following the [local role problem](https://github.com/DenisSergeevitch/whales2human/pull/158)
and [pulse test](https://github.com/DenisSergeevitch/whales2human/pull/166),
we tried identifying the caller on its **own tag**, where named
spectra are available. No recipient was assigned. These results
cannot establish who heard a signal or predict a response.

## What the classifier knows

A coda is a series of clicks. Each click can contain several pulses.
At the end of one annotated coda the model uses three blocks.

- **P** takes the median spacing between pulses inside the first
  three clicks. **T** describes timing between clicks with the
  first two gaps, series duration and count.
- **S** summarizes the shape of the spectrum over 38 bins from
  1 to below 10 kHz, removing level separately for each of the
  first three clicks. The spectra lack phase. We cannot measure
  individual pulse width or recover waveforms here.
- Learn a center for each name, weighting its training days equally.
  Compare standardized features with equal weight per block.
  Accept the nearest name only within a distance learned from
  training calls compared to *other* names. A fifth percentile
  over calls can overweight a prolific animal and need not yield
  5% errors on strangers. No test call sets the threshold.

See the [original plan](https://github.com/ildarshidullin-png/whales2human/blob/8ab6021d344c3df156bcbfe08337b99a7927e399/experiments/acoustic-id-plan.md),
[scorer frozen before replay](https://github.com/ildarshidullin-png/whales2human/commit/468febb798de1b22c73552738e7b1ae7a7f3ec84)
and [commands](../../experiments/README.md#caller-identification-across-dates).
Exploratory throughout. We already knew earlier pulse results.
Each development date was held out once, including all tags that
day. Then we fit on development alone for a historical replay.
The [spent dates](../../experiments/README.md#which-recordings-count)
remain spent. No later result set a parameter.

## Which names count

Use the Dominica Sperm Whale Project recordings as annotated by
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) for
focal status, tag wearer, click timing and pulse intervals.
Require a valid ID and matching nonempty focal name by coda number
in [Beguš et al.](../../SOURCES.md#s58b-spectral-labels), plus
duration within 1 ms. Join [the measured spectra](../../SOURCES.md#s182c-click-spectra)
by that number and click index. A tag hearing another whale cannot
supply that caller's name. These credits share recordings and may
already rely on acoustics. They are proxies without independent
source localization, echo screening or a direct-path check.

| Sequential accounting | Development | Replay |
| --- | ---: | ---: |
| Input series / reported clicks | 2,992 / 17,095 | 941 / 5,270 |
| Outside focal selection | 1,876 | 634 |
| Length outside 4–41 or incomplete gaps | 8 | 7 |
| Competing focal on another tag, all gaps within 2 ms | 90 | 19 |
| Missing valid matched credit | 63 | 57 |
| Invalid pulse | 1 | 0 |
| Eligible series / clicks | 954 / 5,037 | 224 / 1,158 |

No further loss on duration or first-three spectra. Coda 7181
has IPI1 at the sentinel 65535. [#166](https://github.com/DenisSergeevitch/whales2human/pull/166)
counted that abstention among 658 development outsiders. Here all
models require the same complete inputs. On 12 and 24 April 2016
no eligible calls remained, respectively for missing credits and
length or gap exclusions.

Require five eligible calls per training name-day. An outsider
is absent from the **enrolled library**. For example, SOPH has one
development call and does not qualify. Only FORK returns across
development dates. Replay has two returners, TBB and JOCASTA,
among eight enrolled names. Calls within a date are correlated.
There are no independently verified encounters beyond these date
groups to support a population estimate.

## Results and attempts

For each date with known callers compute correct / known, counting
abstentions as misses. Separately compute named / absent on each
date with outsiders. Average dates equally within each rate. The
score averages recall and correct rejection. Always unknown scores
.5000. The table gives raw counts and the date-weighted score.

| Rule | Dev right / 297 | Wrong known | False / 657 | Abstain | Score | Replay right / 87 | Wrong known | False / 137 | Abstain | Score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P | 6 | 0 | 48 | 900 | .4876 | 7 | 14 | 13 | 190 | .5150 |
| P + T | 10 | 7 | 67 | 870 | .4956 | 13 | 0 | 28 | 183 | .4506 |
| S | 2 | 30 | 22 | 900 | .4923 | 4 | 0 | 7 | 213 | .4911 |
| **P + T + S** | **26** | 40 | **22** | 866 | **.5253** | **0** | 0 | **21** | 203 | **.4011** |
| Shift S | 0 | 41 | 37 | 876 | .4812 | 0 | 0 | 16 | 208 | .4102 |
| Fixed pulse rule from #166 | 212 | 1 | 138 | 603 | .6540 | 0 | 0 | 77 | 147 | .2700 |
| Force nearest full model | 100 | 197 | 657 | 0 | .1721 | 19 | 68 | 137 | 0 | .0930 |

Both panels meet the minimum operational check of ten cases per
stratum across two or more dates. Full model recall was **7.42%**
then **0%**, below the required 50%. Its false-name rate went
from **2.37%** to **19.79%**, exceeding the 10% limit on replay.
The apparent advantage over P reversed. A single returning whale
in development also precludes claiming a general gain.

**Could a looser threshold fix this?** Even accepting every
nearest name gives at most 34.42% and 18.59% date-weighted recall.
A rejection threshold cannot change the nearest name. In another
challenge we removed each known caller's center, keeping the
cutoff. The model still named 46/297 in development (10.89% by
date) and 0/87 on replay, where it had already rejected them all.

**Does the spectrum need to come from this coda?** Rotate spectra
forward by half the eligible rows within each tag, then refit.
The 26 development hits disappear. The score advantage over this
control disappears on replay. The rotation keeps wearer and recorder
effects together. A spectrum may vary with coda type or recording
conditions and we cannot separate those from an individual signature.

| Date | Full right / known | Other name on known | Full named / absent | P right | P named / absent |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | — | — | 1/83 | — | 1/83 |
| 2014-04-24 | — | — | 0/29 | — | 0/29 |
| 2014-04-29 | — | — | 0/17 | — | 0/17 |
| 2015-03-02 | — | — | 6/370 | — | 45/370 |
| 2015-03-19 | 4/69 | 5 | 0/26 | 0/69 | 2/26 |
| 2015-03-26 | 20/196 | 35 | — | 6/196 | — |
| 2015-03-31 | 2/32 | 0 | 15/132 | 0/32 | 0/132 |
| 2015-04-01 | 0/41 | 0 | 0/43 | 2/41 | 12/43 |
| 2015-04-07 | 0/15 | 0 | — | 5/15 | — |
| 2015-04-10 | — | — | 14/77 | — | 1/77 |
| 2016-05-12 | 0/31 | 0 | — | 0/31 | — |
| 2016-05-13 | — | — | 7/17 | — | 0/17 |

Omit one scored date at a time with fits fixed. The full score
ranges from .5183 to .5372 in development and .3516 to .4545
on replay. Dropping 26 March, the largest known group, leaves
6.02% date-weighted recall. Dropping one true name at a time gives
**.5229–.5343** in development where defined and .3516–.4567 on
replay. The endpoints in development come from omitting TBB and
PINCHY respectively. Dropping FORK makes development recall undefined.
The replay deficit to P persists under every single deletion, though
removing LAIUS drops the false-name rate to 8.65%. These are
influence ranges.

**Correction [#1167](https://github.com/DenisSergeevitch/whales2human/pull/1167) to [#182](https://github.com/DenisSergeevitch/whales2human/pull/182).**
As [@DenisSergeevitch noted in review](https://github.com/DenisSergeevitch/whales2human/pull/182#pullrequestreview-6451439284),
the original lower endpoint .5245 is the score without ATWOOD.
Omitting FRUIT gives .5238. All 17 eligible calls on 29 April 2014
were TBB’s only development calls. Thus `omit TBB` and
`omit 2014-04-29` remove the same rows and both give .5229 in the
[scorer](../../experiments/acoustic_id.py) output. The fits, predictions
and verdict are unchanged.

### Check the errors

Use S19A row numbers including the header, then coda number, with
`--details`. FORK was recognized at 1343 / 6273 but called PINCHY
at 1292 / 6221 on the same day. At 2590 / 7526 the correct nearest
name TBB was rejected. At 2671 / 7610 pulse alone recovered TBB
but the full model's nearest name was TWEAK. At 2979 / 7915 it
accepted FORK for SOPH. Across replay it gave nine SOPH calls to
FORK, six LAIUS calls to FORK and six LAIUS calls to ATWOOD.

A separate Codex implementation independently joined the three
files, fit the models and reproduced the 1,178 eligible cases
and all nine decision columns. This checks computation on the same
data. The primary script initially stopped on an overlong series
before scoring. Checking length before indexing fixed the error.

A further review found **ten conflicting click counts**. For
example, coda 8305 has six reported clicks and five spectra. The
first three indices exist but might refer to different clicks.
In the [post hoc check](../../experiments/acoustic-id-plan.md#alignment-audit-after-replay--t-182)
we require exact index coverage and refit. Removing eight
development and two later cases gives 26/295 right and 22/651
outsiders named (.5253), then 0/87 right, one wrong known name
and 24/135 outsiders named (.3789). This changes individual errors
without changing the verdict.

### Next test

Obtain matched waveforms from several returning and absent callers
with identities established independently of the measured pulses.
Record the same coda on the wearer and on another synchronized
recorder. Compare within-caller changes across recorders against
between-caller differences on the same recorder, holding out days
and devices. That would separate a recording effect from a caller
effect before using any names to link turns.
