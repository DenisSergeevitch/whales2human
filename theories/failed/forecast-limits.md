# T-346 · Can better pairing rescue the third-click forecast?

**On the same 509 cases, even a pairing chosen with the answers misses the
2 ms target for both rules.** One can save at most 0.954 ms by adjusting
a context forecast and 1.949 ms by choosing between two familiar gaps.
The second number is close to the cutoff. The stronger obstacle is that
even the best assignment can beat context on only four of seven dates.
The rule required at least five.

[@astandrik](https://github.com/astandrik) with OpenAI Codex ·
[PR #346](https://github.com/DenisSergeevitch/whales2human/pull/346) ·
[Plan and subsequent checks](../../experiments/forecast-limits/plan.md) ·
[Reproduce the bounds](../../experiments/forecast-limits/README.md)

## What information is fixed?

Voice B has already started. At its second click predict the interval to
its third (15–600 ms). A is the call immediately before B, with a different
local role. P is the previous call with B's role. A shared tempo could
explain similar gaps without either whale
responding. Roles can pool callers. No independent localization or
propagation measurement establishes what B heard.

We reused all 509 triples on the seven development dates of
[@GusevV1987's #88](third-click.md) from
[Sharma et al., Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues).
The context forecast takes the median B gap of 15 neighbours on other
dates. We kept the [history, exclusions and neighbour rule](../../experiments/third-click-plan.md)
fixed. The matching key is the recording and the ordered pair of local
roles. Of 133 groups, 48 contain one forecast. Each date has the same
weight. Observations share calls and the precision below is computational.

A coda (a group of clicks) can appear in several histories. In our diagnostic each **cue slot**
may be used once within its group. We allow cues from the future and
inspect B's actual third click when pairing. This bounds repairs using
those same cue values, target rows and prediction rules. It would be
invalid to deploy this procedure as a forecast.

## Two different rules on the same rows

- **#88** adds a fraction of A's deviation from the neighbours' median A
  gap. Keep the fitted neighbours, move the deviations, and allow one
  common multiplier. The original weight was 1/4.
- **[@Shalimov04's #308](https://github.com/Shalimov04/whales2human/blob/621739b6390587723e0ebe64d7460ecf4ddf9c81/theories/failed/pace-choice.md)**
  picks whichever is closer to A's raw second gap, B's opening or P's
  second gap. Ties keep the opening. Move A's raw gaps and leave this
  decision rule intact. We matched all 509 triples, input gaps, choices,
  context errors and collision flags against the
  [published code](https://github.com/Shalimov04/whales2human/blob/621739b6390587723e0ebe64d7460ecf4ddf9c81/experiments/pace_choice.py).
  The two studies share the same observations. [#156](timing-risk.md)
  used them to flag large misses. We keep the actual target interval as
  the outcome and ask how far changing the assignment alone can go.

Mean absolute errors in ms. Lower is better. The gain column uses the
same 22.951477 ms context benchmark for both rules. Repeating B's opening
costs 23.911275 ms. Always using P costs 39.627984 ms.

| Treatment | #88 error | #308 error | #88 gain | #308 gain |
| --- | ---: | ---: | ---: | ---: |
| Original rule, recorded order | 25.502110 | 25.935538 | −2.550633 | −2.984060 |
| Best common weight, recorded order | 22.806986 | — | +0.144491 | — |
| Best circular shift per group | 22.219589 | 21.926648 | +0.731889 | +1.024829 |
| Best one-to-one assignment per group | 21.997669 | 21.002127 | +0.953809 | +1.949350 |

The original rules and #88's in-order optimization reproduce earlier
results. For #88 the middle two rows allow weights in [0,1]. The last row permits any signed weight,
without clipping. The optimum is 8105/94897. Even arbitrary permutations
at 1/4 cost 22.953056 ms. Dropping each date from scoring and reoptimizing
the signed bound with the original forecasts fixed gives 0.667–1.788 ms.
Dropping 2 March 2015, the largest date (324 rows), gives 0.778 ms.

### Where the apparent room for improvement goes

#308 reports 11.773623 ms when the answer selects the better of B's two
gaps on every row. **86 rows have no A gap in their group that can make
that choice.** Using only the available cues but allowing reuse costs
19.518005 ms. In 19 groups the one-use constraint costs more, lifting
the minimum to 21.002127 ms. Thus better timing alignment cannot supply
all the choices suggested by the rowwise comparison.

Here is a whole two-row group on 2 March. Entries are absolute errors in
microseconds. S01 row numbers include the header as row 1.

| Target P / A / B | Use A row 938 | Use A row 993 |
| --- | ---: | ---: |
| 936 / 938 / 939 | 22,550 | 22,775 |
| 990 / 993 / 994 | 4,616 | 49,341 |

Both rows prefer 938. Using it twice would cost 27,166 in total.
Swapping the two donors achieves the legal minimum of 27,391. The
recorded pairing costs 71,891. The swap uses a later call.

### Does the 0.051 ms shortfall matter?

The [#308 plan](https://github.com/Shalimov04/whales2human/blob/621739b6390587723e0ebe64d7460ecf4ddf9c81/experiments/pace-choice-plan.md)
requires 2 ms against each comparator and wins on at least five dates.
Even the best assignment saves only 1.949350 ms against context, although
it saves 2.909147 ms against repetition. Its gain against the strongest
comparison ranges from 0.591 to 4.523 ms when leaving out one date.
The authors' control averaging nonzero rotations costs 26.416415 ms.

After seeing the small shortfall, we let every target interval move up
to 0.5 ms either way, choosing the errors and pairing most favourable to
#308. This is a stress level. It keeps eligibility, times used for
prediction, donor values and neighbours fixed, even when a call is reused.
The independent target changes deliberately relax physical consistency.

| Date | Cases | Best gain over context | Best with target changes |
| --- | ---: | ---: | ---: |
| 16 Apr 2014 | 22 | −13.490 | −13.263 |
| 24 Apr 2014 | 12 | +10.100 | +10.683 |
| 29 Apr 2014 | 5 | +6.920 | +7.483 |
| 2 Mar 2015 | 324 | +6.417 | +6.751 |
| 19 Mar 2015 | 50 | +7.606 | +8.012 |
| 26 Mar 2015 | 57 | −1.316 | −0.908 |
| 31 Mar 2015 | 39 | −2.591 | −2.324 |
| Equal dates | 509 | +1.949 | +2.348 |

The mean obstruction can disappear. **The five-date obstruction survives.**
Each of the three losses exceeds 1 ms before perturbation. Moving an
outcome by 0.5 ms changes either absolute error by at most 0.5 ms, hence
their difference by at most 1 ms, even after optimizing the pairing.

Changing eligibility matters too. On the 426 [collision-screened](third-click.md)
targets, the context error is 22.681 ms and the actual choice costs
23.8225 ms. Optimizing only the scored rows with all donors gives 18.563 ms.
Requiring clear donors as well gives 19.640 ms. These subsets show why the
full-sample bound must stay attached to its selection.

## Does the first ceiling travel?

**No.** We kept #88's 509 development cases as the neighbour pool for
[its transfer](../../experiments/third-click-transfer-plan.md). There were
22, 51 and 33 cases on 12 April 2016, 20 May 2018 and 23 May 2018 respectively
([S19A](../../SOURCES.md#s19a-retagged-deployment), [S04](../../SOURCES.md#s04-may-recordings)).
The published table also has 644 cases from one [birth encounter](../../SOURCES.md#s05-birth-encounter).

| #88 sample | History error | Actual 1/4 gain | Best weight in order | Best shifts and weight | Best bijection and weight |
| --- | ---: | ---: | ---: | ---: | ---: |
| Seven dates, 509 | 22.951 | −2.551 | +0.144 | +0.732 | +0.954 |
| Three other dates, 106 | 41.765 | −0.376 | +0.360 | +3.351 | +5.409 |
| Original table with S05, 750 | 44.706 | +0.558 | +0.860 | +5.366 | +9.266 |

We adopt [#159's correction](https://github.com/GusevV1987/whales2human/blob/24847fda80ec5415fbfd5b21f28602d592f7ea6a/theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test)
following [#104](https://github.com/DenisSergeevitch/whales2human/pull/104).
An independent overlap calculation recovered all 5,731 S05 numbers
from timing and row order alone. Touching endpoints counted as overlap.
Excluding them recovered 5,729. With marks only through B2, the number
changed on 13 of 644 targets. We use the 750 rows solely as an annotation
check. The 106 are a subset, below the original four-date minimum.
Freezing the development weight 8105/94897 in the recorded order saves
only 0.334 ms on those 106. Neither comparison establishes a response.

## What to do with a failed forecast

On the seven dates, searching harder for a pairing within those groups
cannot meet the full rules. For the three other dates the ceiling allows
a gain but supplies no way to choose donors in advance. Seek a fourth
independent date with localized voices and freeze the pairing before B3.
A different rule, source assignment or sample needs a new bound.

These exploratory calculations were made with OpenAI Codex under
@astandrik's direction.
The [method and prior work](../../experiments/forecast-limits/method.md)
separate the contribution from earlier scores and give a smaller check
for whether a planned rotation test could ever distinguish its forecasts.
