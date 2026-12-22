# T01 · Which of two companions buzzes next?

**Retire the fixed near-peer bonus.** On 160 choices, adding the buzz
flag saved 0.000302 Brier, below the planned 0.002 threshold. In a
comparison using the peers' earlier buzzes, the same flag saved
0.001646. The 2005 encounter is exploratory.

@SeiOkami with OpenAI Codex · [#1506](https://github.com/DenisSergeevitch/whales2human/pull/1506)
· [frozen plan](../../experiments/triad-buzz-choice/plan.md)
· [replay](../../experiments/README.md#which-of-two-companions-buzzes-next)

## Who could buzz next?

Three whales carried separate tags on 18 July 2005. The record
continues across midnight and represents one encounter. Assign A
in turn to 199a, 199b and 199c. The possible recipients are the
two contemporaneously tagged peers. Among intervals when exactly
one peer later had a marked start, predict that it was the peer
closer to A in depth. The source flag is any positive audited
count of starts in A's minute.

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records) baseline
minutes from Isojunno and the 2005 field team. Separate wearers and the
coarse alignment follow [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks)
and [the clock comparison](shared-foraging.md#three-clocks-on-one-day).
The archive starts minus elapsed seconds reproduce all three origins.
The common two-hour convention difference does not change relative
alignment. The decision is 60 seconds after A's minute ends. Each peer's
first full minute at or after decision supplies that peer's outcome.
The two target starts differ by 3, 25 or 32 seconds by A role.
The 60-second buffer imposes bin order. The minute records lack exact
acoustic onsets, paths, ranges and received sounds.

Rank from the latest depth samples available at the start of A's
minute, with all three at least 50 m deep and a depth-gap advantage
of at least 20 m. The complete count bins in the baseline feature
history end at or before that same instant. The logistic baseline
uses wearer roles, depths, depth gaps, one-minute depth changes
and three own prior buzz flags per wearer. Fit separately using
every other hour, with a five-minute purge on either side of the
scored hour. Multiply predicted odds for the near peer by 1.5
when A had a mark. The earlier comparison shifts the histories
back three minutes and uses the last fully completed peer bins
before A's minute, so its update is given a flag from the future.

## What happened?

| Window | A flag | Neither | Far only | Near only | Both |
| --- | --- | ---: | ---: | ---: | ---: |
| After | Zero | 117 | 104 | 20 | 17 |
| After | Positive | 57 | 24 | 12 | 10 |
| Before | Zero | 123 | 105 | 19 | 18 |
| Before | Positive | 46 | 25 | 14 | 11 |

There were 3,110 candidate minutes per view. The after-cue selection
excluded 484 invalid A minutes (without a usable baseline depth and
count), 649 recording-edge minutes, 1,585 shallow minutes and 31 small
depth-gap contrasts. The remaining 361 yield 160 conditional choices
after excluding both and neither outcomes. The 36 scored after-cue
choices with positive flags span five hours. The other 124 choices
receive the same probabilities in both models.

| Window | Choices | Baseline Brier | Updated Brier | Gain |
| --- | ---: | ---: | ---: | ---: |
| After | 160 | .116329282 | .116027586 | +.000301696 |
| Before | 163 | .122137967 | .120491811 | +.001646156 |
| After, positive A flags | 36 | .219267507 | .217926634 | +.001340873 |
| Before, positive A flags | 39 | .231845023 | .224964934 | +.006880090 |

The near peer won on 12/36 mark-positive choices versus 20/124
mark-zero choices. Relative depth, persistent differences between the
animals and shared foraging can all make this raw contrast. The fitted
comparison and earlier window make the prediction fail both planned
criteria. In a typical strong miss, A was 199b (cue pointer 3549),
199a was nearer in depth, and only 199c marked a start. Boosting the
near-peer estimate moved it from .617 to .707. The replay can output
every scored choice with its source-row pointers and probabilities.
Flipping both target flags for all 361 eligible after-cue cases left
their input features, geometry ranks and cue flags unchanged.

## Dependence within the encounter

| A | Near in depth | Choices | Mark positive | Brier gain |
| --- | --- | ---: | ---: | ---: |
| 199a | 199b | 59 | 11 | −.003298 |
| 199a | 199c | 10 | 0 | .000000 |
| 199b | 199a | 51 | 5 | −.001453 |
| 199b | 199c | 11 | 4 | +.028301 |
| 199c | 199a | 3 | 0 | .000000 |
| 199c | 199b | 26 | 16 | +.000217 |

The pooled gain ranged from −.003490 to +.002547 after omitting
one scored hour at a time. The sign reverses without hour 4 or
without hour 12 (hours counted from the earliest archive start).
Using every fourth A minute gave gains of +.001735, −.004974,
−.001005 and +.006184 across the four starting offsets. These
subsets still share an encounter. The 320 outcome-bin uses in
the 160 after-cue choices came from 244 distinct bins. For example,
two A roles used the same 199b target bin at row pointer 3547,
both with positive cue flags and a start only on the farther peer.

These counts address which of two candidates had a marked start
when exactly one did. Both and neither remain separate outcomes.
A shallow or missing annotation cannot be scored as silent.
Relative depth does not measure distance, and a reliable wearer
mark does not establish a listener. A new test would need exact
buzz arrival and independent dives on a trio whose prey and
movement conditions can be measured before the cue.

[T-372](trio-effort.md) ranked activity changes on these wearers.
[T-578](buzz-switch.md) held the peer fixed and changed the source.
[T-641](third-depth.md) scored separation between peer depths.
Here two simultaneous observed peers compete on the later buzz
outcome conditional on one mark, with a before-cue comparison.
