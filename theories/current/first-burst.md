# T-1137 · Which companion moved first after a possible feeding call?

**No direct arrival could be verified.** In a separate check of the
published plots, the nearer whale made the first rapid vertical move
in 16 of 33 comparisons. Choosing the whale already moving faster got
17 right. In five of six cases that initially appeared to allow ample
time for sound to travel, the movement began earlier than the speed
threshold suggested.

@SergeyRolich with OpenAI Codex · [#1137](https://github.com/DenisSergeevitch/whales2human/pull/1137)
· [T01](dive-intention.md) · [advance plan](https://github.com/SergeyRolich/whales2human/blob/b20fb08a303ef32b023ddf56f700eed1a4c86371/experiments/first-burst-plan.md)
· [split and amendments](../../experiments/first-burst-plan.md)
· [replay](../../experiments/README.md#t-1137--first-vertical-burst)

## What the records let us time

On September 11, 2002 the [SWSS and WHOI teams](../../SOURCES.md#s174g-gulf-trio)
recorded three whales together in the Gulf of Mexico. [Johnson,
Miller and Tyack](../../SOURCES.md#s344j-simultaneous-tags)
described ranging with clicks recorded across tags. The overlap
and dive traces support three attached instruments in the scored
interval. The [attachment clock discrepancy](../failed/measured-companion.md)
precludes confident assignment to instrument suffixes.

We found no accessible continuous waveform set with synchronized
motion, independently identified emitters and direct arrivals on
both other tags. The [Azores deposit](../../SOURCES.md#s744a-azores-click-trains)
lists data for a single tag, sw17_196a. The [Dominica clips](../../SOURCES.md#s07-wham-clips)
lack per-file deployment clocks. Neither entered the score.
For the Gulf trio we could recover depth, range and possible feeding
symbols. The figures do not establish which pulses reached which
receiver. There is no way here to inspect clipping, echoes, masking,
filter delay or first arrivals. All 164 marked source minutes
therefore fail the direct-arrival test.

This is one encounter outside #798, #906, #912 and #1136 but reused
by [#174](../failed/gulf-ascent.md), [#344](../failed/measured-companion.md)
and [#351](../failed/closing-range.md). No training or reserved
date. Removing this encounter leaves no data. The new question
concerns the first sustained fast movement up **or** down.

## A check using the figures

Take the [#199](../../experiments/trio_choice.py) template score
of at least 31 on SWSS Figure 5.7.6. The symbols may represent
creaks, rapid series of feeding clicks. The caption has no explicit
symbol key. At roughly three pixels per minute we use one indicator
per source minute. No visible symbol cannot establish silence.

Use [Marques and Thomas, LATTE V2](../../SOURCES.md#s344l-three-tag-distances)
Figure 1 on a three-second grid. Following #344, add 37,732 seconds
to LATTE time and map SWSS top, middle and bottom to B, C and A.
The join uses depth agreement across the recording, so the test is
retrospective. No future motion enters the decision once the mapping
is fixed. Range estimates may themselves depend on later data.

For each possible caller and local minute 675 through 928, predict
at minute end that the companion closer at minute start moves first.
Require all depths at least 100 m at start, both ranges present and
separated by at least 100 m. Apply #344's 20 m vertical and triangle
checks. Require both depth traces from 30 seconds before the minute
through 60 seconds after its end. A burst has three consecutive
three-second changes in the same direction totaling at least 6 m.
Reject either companion already completing one in the last 30 seconds
through decision. Use the first qualifying starting step on or after
decision with all three steps in follow-up. Compare with the larger
absolute depth change over the last nine seconds.

| First exclusion or result | Marked | No symbol |
| --- | ---: | ---: |
| Source minutes | 164 | 598 |
| Depth | 25 | 221 |
| Missing range | 0 | 49 |
| Ranges too similar | 10 | 51 |
| Recent burst | 82 | 180 |
| Missing peer history or follow-up | 0 | 0 |
| Retained | 47 | 97 |
| Neither moved fast enough | 14 | 45 |
| Nearer first / resolved | 16/33 | 21/52 |
| Prior pace correct / resolved | 17/33 | 28/52 |

No simultaneous starts. Of 33 marked comparisons, only nine had
both companions cross the threshold. The nearer led in five of
those. The remaining 24 had one qualifying movement. Seventeen
of 47 retained marked windows also had a burst entirely within
the 30 seconds before minute start. Adjacent windows can describe
the same dive. Shared prey, airgun exposure and prior movement
remain alternatives.

The nearer led in 5/10 for A, 7/13 for B and 4/10 for C. Dropping
each source in turn gives 11/23, 9/20 and 12/23, spanning 45–52%.
Half would give 16.5 of 33. Taking the mark from one minute earlier
or later gives 10/23 or 12/27. These checks retain the same whales.

## Did the sound have enough time?

Allow emission as late as minute end plus 30 s of timing uncertainty.
Add the longer of the two plotted start ranges divided by
[1500 m/s](../../SOURCES.md#s-lr-coverage-search). This conservative
comparison for a fixed geometry is a scenario. Neither that geometry
nor the 30 s clock allowance is calibrated. At 1400 m/s with 60 s
allowance the horizon cannot possibly resolve order.

In the six cases clearing the first scenario, we traced the winning
movement backward after scoring, following same-direction steps
until a break or the start of available history. No burst straddled
the decision in these six. Times are seconds relative to decision.

| Source and local minute | First peer | Burst start | Direction began |
| --- | --- | ---: | ---: |
| C 778 | Far | 42 | 30 |
| A 814 | Near | 33 | 27 |
| A 817 | Near | 51 | 21 |
| A 851 | Near | 42 | 30 |
| C 913 | Far | 33 | 33 |
| B 924 | Far | 45 | −63 |

Only C 913 still cleared the modeled margin. A, about 1500 m
away, moved first. B, about 294 m away, never reached the threshold
in follow-up. The remaining margin of about two seconds is smaller
than one depth sampling interval. Even that order is unresolved
without better clocks. B 924 illustrates why a threshold crossing
can be a poor proxy for initiation.

**Inconclusive.** The planned test needs three independent dates
with ten resolved verified events each. Obtain continuous sound
and motion on all three wearers with independent emission assignments,
bounded clock drift and direct paths separated from reflections.
Compare the latest possible direct arrival with the earliest movement
onset. Require the nearer to lead at least 60% of the time and beat
both comparisons on every date. See the [inventory proposal](paired-data.md).
