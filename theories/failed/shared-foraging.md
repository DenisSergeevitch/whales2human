# Do recent feeding buzzes predict another whale's next minute?

T-95 · [#95](https://github.com/DenisSergeevitch/whales2human/pull/95) · @vezmenov · exploratory, positive update failed

With three individually tagged sperm whales, adding the two others'
recent terminal clicks **increased Brier error from .066767 to .066958**.
It helped one recipient and hurt two. A comparison using clicks ten
minutes further back looked more promising. That gain was small and
ordinary when allowing all six comparisons.

[Plan, thresholds and challenges](../../experiments/shared-foraging-plan.md) · [analysis](../../experiments/shared_foraging.py) · [replay](../../experiments/README.md#shared-foraging)

## Three clocks on one day

[Isojunno et al., S23](../../SOURCES.md#s23-norway-sonar-states)
provide one-minute bins of depth, movement and terminal echolocation
buzz presence. [#89](https://github.com/DenisSergeevitch/whales2human/pull/89)
used this source to test reactions to external sounds. The new
comparison is between whales. The [Dryad variable definitions](https://datadryad.org/dataset/doi:10.5061/dryad.241m4)
and [Teloni et al., Table 1](../../SOURCES.md#s95t-norway-deployment-clocks)
let us align three wearers **without matching their behavior**.

On 18 July 2005 in Norway, add the reported seconds since tag-on
to 13:05:47, 14:43:15 and 16:57:12 UTC for sw05_199a, b and c.
Continue through midnight. One deployment day, three individuals.
Teloni et al. report separate sightings except for a single surface
observation of a and b within a few hundred metres. There are no
continuous pair distances here. Treat each buzz as a possible feeding
attempt attributed to the wearer by the source team. We do not have
individual pulses or recordings to check assignment, echoes, exact
start or reception.

A check **after forecasting** uses positive received sonar levels
(RL) on each pair of tags at nearest minute starts. On a and b,
32/54 minutes with a positive value on either were positive on both.
Moving the comparison by ten minutes in either direction gives
2/76 and 2/84. Tag c had ten positive minutes and no coincidence
with a or b. This supports the a/b alignment at coarse resolution,
leaves c dependent on the published start and cannot establish
exact synchronization.

## How to make a forecast

At the start of B's minute estimate the chance of any buzz in
that minute. Use current depth, recent vertical movement, prior
dynamic acceleration and buzz history, and prior exposure context.
Use neither the retrospective behavior state nor same-minute
activity. Fit the [fixed logistic model](../../experiments/shared-foraging-plan.md#clock-and-eligibility)
on nine **other** recording days. These include later years.
This is transfer across dates, not a calendar backtest.

For each of the other two whales, use the two most recent complete
minutes ending at least one minute before B's boundary. The last
one actually ended 63–117 s before it. This prevents using the
same simultaneous pulse as both cue and outcome. For each of the
four earlier minutes subtract the baseline model's predicted
probability from its buzz indicator. Add half the mean residual
to B's log odds. The alternative shared forecast uses the mean
**predicted** activity on the two tags, centered at training
prevalence. Both adjustments are fixed.

- 9,928 source rows. Nine training deployments have 7,302 rows.
  Exclude 90 for initial history, 20 after gaps and ten with
  missing RL in their histories. Train on 7,182 with 830 positives.
- Unlike the no-gap description in #89's PR body, sw10_149a and
  sw10_150a have 84 and 12 missing minutes respectively. Its
  code checks for missing bins in the scoring windows. This note
  does not revise its counts.
- All 2,626 rows on the three target tags are contiguous within
  tag. Exclude 30 for B history and 632 without the required
  coverage of both companions, leaving **1,964 forecasts, 340
  positives**. Count a minute once, even with multiple buzzes.
  A zero is the archive's explicit category. No gaps filled.

## Primary result

Average minutes within each recipient, then recipients equally.
Lower loss is better. The plan required ≥.001 Brier saving, positive
for every B, robustness to deletions and timing checks and rotation
tail ≤.05. Each tag exceeded the required 300 minutes, 20 positives
and 30 cue minutes. The primary saving was **−.000191**, rotation
tail .864.

| B | Forecasts | Buzz | Buzz given any A buzz | Buzz without | Baseline | Updated | Saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| a | 654 | 60 | 31/329 | 29/325 | .071642 | .071443 | +.000199 |
| b | 652 | 140 | 36/242 | 104/410 | .079187 | .079641 | −.000455 |
| c | 658 | 140 | 49/270 | 91/388 | .049472 | .049790 | −.000319 |

| Forecast | Brier | Log loss, nats |
| --- | ---: | ---: |
| Drop prior own buzz fields | .066978 | .227627 |
| B's own history and exposure | .066767 | .227065 |
| Add other whales' residuals | .066958 | .227509 |
| Reverse the adjustment | .066674 | .226919 |
| Add expected activity only | .066755 | .226749 |
| Expected activity and residuals | .066967 | .227239 |

The unadjusted buzz rate was lower with an A buzz, 14.15% vs
19.25% under recipient weighting. B's own model already expected
15.34% vs 19.71%. Opposite adjustment helped b and c but hurt a.
Its shift tail was .147. No strong evidence for avoidance.

For b at 22:38:15 UTC the update raised .385 to .443 with no
buzz. Five minutes later it raised .331 to .374 with a buzz.
At .5, false alarms stayed at 10, 24 and 30. Misses changed
from 51, 41 and 15 to 50, 43 and 14. The detailed replay prints
all forecasts and both donor times.

## Can one period explain the result?

Dropping any B gave savings −.000387 to −.000060, dropping any
one donor −.000325 to −.000130. Deleting any UTC hour left
−.000235 to −.000109. The positive hours begin at 22, 23, 00,
01 and 04 UTC. Seven others were negative. With no buzz in B's
last three minutes the change was −.000073 (1,407 forecasts).
Requiring no positive RL on any tag in ten prior complete bins
gave −.000187 (1,812). Also trimming 15 minutes per end left
−.000184 (1,756). These checks cannot exclude unmeasured
exposure, prey distribution or persistent dive cycles.

| Donor window | Common minutes | Primary saving on these | Alternative saving |
| --- | ---: | ---: | ---: |
| One minute older | 1,962 | −.000191 | −.000079 |
| One minute newer | 1,962 | −.000191 | −.000007 |
| Ten minutes older | 1,944 | −.000206 | +.000171 |
| Future, diagnostic only | 1,952 | −.000191 | −.000135 |

The older window's individual gains were +.000239, −.000005
and +.000279. Its single-comparison rotation tail was .042.
One-minute perturbations gave +.000056 and +.000123. Deleting
any hour left +.000136 to +.000244. But we looked at six versions.
In **193 of 999** joint rotations, at least one version gained
as much (add-one tail **.194**). This post hoc check includes
the primary, opposite, three lag alternatives and the future.
It cannot cover all exploratory work. Rotations preserve the
within-donor sequence cyclically but disrupt trends. They never
supply forecast inputs. An independent calculation using UTC
datetimes and Newton updates reproduced the count, all 11,784
probabilities within 0.0000002 and the joint tail.

Retire this positive update on this day. Test another simultaneous
deployment with independent clocks, pair distances, movement and
foraging marks before drawing conclusions about coordination.
