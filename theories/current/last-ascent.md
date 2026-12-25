# Which warnings disappear if we drop flat pressure?

@weals-theater with OpenAI Codex · [#531](https://github.com/DenisSergeevitch/whales2human/pull/531) · 21 December 2026 · [First plan](https://github.com/weals-theater/whales2human/blob/65088d2021d4c943f90b0722ef46da8af4bd8196/experiments/last-ascent-plan.md) · [Replay](../../experiments/README.md#last-ascent)

**A flat trace can precede a deep dive.** At the first eligible
minute before 26 of 89 recorded descents, depth varied by at most
25 cm in the preceding 30 seconds. One tag moved through 30 m just
97 seconds after a flat reading and through 100 m 44.7 seconds later.

[@Waland2 in #509](https://github.com/DenisSergeevitch/whales2human/pull/509)
questioned seven forecasts on a possibly loose tag and tried excluding
flat windows as a sensitivity check. The author explicitly allows a
still animal to produce that trace. We tested how often the exclusion
also removes opportunities followed by sustained depth changes.

## Potential recipients before considering another tag

Use 14 [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
recorders across eight dates. These are previously studied data.
No training, caller selection or use of sound in this first check.
Use whole minutes from 600 seconds. Stay in the top 10 m for 30 s.
Both now and 25 s earlier require average pitch ≥−5° in the last
second and less than 1 m increase in median depth over five seconds.
Stop 30 s before each [W02](../../discoveries/dive.md) release flag
from [the original code](../../experiments/dive.py#L37-L40)
or file end. Require the whole follow-up inside that interval.

Look for a first crossing of 30 m in the next 180 s followed by
ten seconds deeper than 20 m. Give each tag and crossing time one
vote. A warning here means an eligible minute before a recorded
crossing. Repeated minutes can refer to the same dive. The two
recorders on one date can also share an encounter.

| Date code | Eligible minutes | Minutes before crossing | Crossings | Flat at first warning | Any flat warning |
| --- | ---: | ---: | ---: | ---: | ---: |
| 061 | 173 | 33 | 14 | 6 | 7 |
| 078 | 198 | 33 | 16 | 4 | 5 |
| 085 | 143 | 12 | 6 | 4 | 4 |
| 090 | 228 | 25 | 11 | 2 | 3 |
| 091 | 229 | 35 | 15 | 6 | 8 |
| 106 | 211 | 27 | 12 | 3 | 4 |
| 114 | 37 | 11 | 5 | 0 | 0 |
| 119 | 66 | 20 | 10 | 1 | 2 |
| Total | 1,285 | 196 | 89 | 26 | 33 |

Five other shallow minutes lacked full follow-up. Of 476 flat
minutes, 59 led to a crossing within three minutes. Dropping any
date leaves 20–26 crossings with a flat first warning. Repeating at
100 m within ten minutes gave 1,278 eligible minutes, 12 too short,
624 warnings and 93 crossings. The first warning was flat for 15,
and at least one was flat for 46. On 061c the range at 3,600 s was
0.237 m. Crossings came at 3,697.0 and 3,741.7 s. This earlier
observation cannot settle what happened near the end of 061c.

### What does 061c contribute?

After review we [recounted 061c from derived rows](../../experiments/README.md#recount-061c-without-the-mat-file)
because the pinned archive file was hard to retrieve. We used the same
selection throughout.

| 061c depth | Eligible minutes | Warnings | Crossings | Flat first | All tags except 061c, flat first / crossings |
| --- | ---: | ---: | ---: | ---: | ---: |
| 30 m | 91 | 16 | 6 | 0 | 26/83 |
| 100 m | 85 | 50 | 6 | 1 | 14/87 |

At 30 m the first warning for the crossing at 3,697 s was at
3,540 s with a 0.298 m range. The flat minute at 3,600 s was
the second warning. At 100 m the one flat first warning was at
14,460 s for the crossing at 15,004.6 s.

On the paired grid below, 061b accounts for three flat minutes
out of eleven and 061c for six of seven. Adding those nine out
of eighteen to the other development pairs gives 17/68 on the
original clocks and 18/70 on the corrected clocks. Neither skip
correction changes the 061 pair. The [motion rows](../../experiments/ascent-061c-motion.csv)
also give the six controls, the disputed ascent and its signed
one-minute turns. These are summaries of the original observations.
They add no independent evidence about attachment.

## Does the motion record help?

For each suspected W02 release, use the last sample deeper than 30 m
in the full trace. Require its preceding 300 s to be entirely beyond
the flag. Use the first eligible shallow minute after that ascent.
Compare with earlier ascents on the same tag, using the first eligible
minute before a subsequent 30 m crossing per ascent. This retrospective
diagnostic deliberately looks beyond the forecast cutoff. It never
uses those samples as outcomes for the earlier minutes.

Compare the square root of summed variances of the three tag-frame
acceleration axes over the ascent window, pitch SD there and pressure
range in the 30 s before the shallow minute. The terminal value gets
one point for each earlier value it falls below, half for ties.
Only 061b, 090b and 119b qualified, with 8, 4 and 7 controls.
106a, 106b, 114b, 119a, 078a and 085a lacked a qualifying terminal
minute. All three measures ranked the terminal value lowest on each
qualifying tag, as did acceleration over the last 60 s. Every
date deletion leaves a tie. **No advantage over pressure** and only
three of five required tags. The comparison remains inconclusive.

On the separate disputed 061c episode, the acceleration measure
(0.01335 in source units) was below all six earlier controls, as
were pitch SD (0.598°) and the shorter acceleration measure.
The first pressure range exceeded all six. One episode, seven
decisions. These sensors share an instrument, and acceleration
contributes to pitch. Neither the flag nor these rankings verify
a release time.

## Which of the actual forecasts lost coverage?

[Additional plan after seeing the broader result](https://github.com/weals-theater/whales2human/commit/d3a98e00e28239207aab27db421cd3ae5a83efc1).
Reconstruct [#509's original minutes](https://github.com/Waland2/whales2human/blob/ec87e784771ac92645f314f6af04aee2b113fd36/experiments/shallow-search/plan.md)
using the other tag's depth and [Marques et al. search-click times](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Use both directions, including the 5 s cutoff, at least eight
0.25–1.50 s gaps in 20 s, the shared-run veto and original clock
offsets. We also apply the development exclusion to the April replay
separately. These minutes overlap the first check.
No change to forecasts, thresholds or the scores in #509.

| Sample | Flat / all minutes | Flat with any later crossing | Positive minutes removed | Crossings affected | Lost every warning |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 17/68 | 11/17 | 4/23 | 2/12 | 1 |
| April replay | 40/66 | 40/40 | 4/11 | 3/6 | 1 |

- The 11 flat development minutes with later crossings lead to five
  distinct first crossings before the cutoff. The six others are on
  061c from 22,620 through 22,920 s. Its first disputed minute,
  **22,560 s**, survives the exclusion. The preceding 30 s span
  3.294 m, even though pressure varies little between the seven
  decision times. The ascent through 30 m ended at 22,434 s.
- On 078c at 14,065.1 s, both warnings (13,920 and 13,980 s)
  disappear. The influential crossing at 24,465.4 s loses 24,300
  and 24,360 s but keeps 24,420 s.
- April's 40 flat minutes lead to six distinct later crossings.
  On 091a at 21,141.6 s both warnings (21,000 and 21,060 s)
  disappear. The crossings at 23,966.9 and 26,898.3 s lose one
  warning each. A later crossing can lie beyond the forecast horizon.

A second implementation rebuilt both panels, using decimal click
times and a separate crossing search. It agreed on the counts,
affected crossings and rankings. This verifies the arithmetic on
the same recordings. The screen changes which dives contribute,
so the filtered forecast score cannot isolate the effect of a loose
tag. Lack of a later dive does not demonstrate release. A release
log or a second view of the attachment is needed before interpreting
these observations as behavior of a known recipient.

## Do the same warnings disappear on corrected clocks?

**Yes for both crossings.** The original table reproduces #509's sample.
[After that result](https://github.com/weals-theater/whales2human/commit/b33a7927feaf554f2668844c08c6cbbd1d60f1c0)
we checked the [sensor skips reported by @lazarevtill in #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
On 078c both pressure and search clicks skip time. On 091a only pressure
does among those two records. Put the missing time back on a common axis
using 9, 11.23, 13 or 17 s on 078c and 11.23 or 11.268 s on 091a.
Keep issue minutes on each potential recipient's original pressure grid.
Exclude any required interval crossing a break. All eight combinations
give the same corrected membership.

| Grid | Flat / eligible | Positive minutes removed | Crossings affected | Lost every warning |
| --- | ---: | ---: | ---: | ---: |
| Corrected development | 18/70 | 4/24 | 2/12 | 1 |
| Corrected April | 40/66 | 4/11 | 3/6 | 1 |

Across both directions on the five date pairs, 894 minutes passed the
shallow screen, 826 had coverage on the other tag. No shallow recipient
window spanned a skip. One other-tag window did. It costs the April
091b minute at 4,440 s. Another minute enters on 091a at 17,700 s.
Both are flat without a crossing in the horizon. April's unchanged count
hides this swap. On 078c two minutes enter at 17,400 and 17,640 s.
Only the latter precedes a target (17,707.3 s) and survives the flat
screen. No missing targets among eligible minutes.

Both lost warnings on 078c are before the skip, so they cannot validate
its size. The 091a case is after it and still loses both warnings. The
same three other crossings lose some warnings. A separate implementation
agreed on all 1,222 minute keys, flat flags and target indices across the
original and eight repeated grids. These reuse the same encounters.
We did not refit #509 or verify caller identity, attachment or hearing.

## Can a steady ascent screen transfer across dates?

**Acceleration failed to beat pitch.** There is a useful distinction
between the last 30 seconds at the surface and the five minutes of
motion on the way up. In the latter window, even a simple measure
of steady vertical speed flagged the disputed 061c ascent and spared
all 94 controls. The tags cannot establish their own attachment
status. This result identifies a segment worth checking against a log.

[Plan after seeing the three-tag result](https://github.com/weals-theater/whales2human/commit/c98efdc984e07f58782e2e02a51cc3ae4b8d4d52).
Keep the original test above. Here remove the surface motion filter.
From the first depth ≥100 m take the first return to ≤10 m. Start a
new cycle only at the next ≥100 m. End the motion window at the last
sample deeper than 30 m before that return. Require 300 s of history
in the cycle. A control must then reach 100 m again and remain deeper
than 20 m for 10 s before the original cut. For W02 use the full-file
last ascent with a window wholly after the suspected release flag.
Use 061c as a separate, previously examined case.

Of 111 cycles on 14 tags, three had short history and four endings
had no label. There were no missing-data losses. All nine W02 proxies
qualified on seven dates. Controls span eight dates. Their label
requires a future dive, so this is a retrospective comparison.

Take the largest W02 terminal value from **other dates** as the
cutoff for each measure. Flag values at or below it. Use the same
acceleration spread and pitch SD as above and the SD of vertical
speed over consecutive 10 s intervals. Score the fraction of W02
proxies flagged minus the fraction of controls lost. For each
component average within tag, then within date, then across dates
with that label. Never flagging scores zero.

| Window and measure | Proxy hits | Miss | Controls lost | Score | Omit one scoring date |
| --- | ---: | --- | ---: | ---: | ---: |
| 300 s acceleration | 8/9 | 106a | 0/94 | .929 | .917–1 |
| 300 s pitch | 8/9 | 106a | 0/94 | .929 | .917–1 |
| 300 s vertical speed | 8/9 | 090b | 0/94 | .857 | .833–1 |
| 60 s acceleration | 8/9 | 085a | 0/94 | .857 | .833–1 |
| 60 s pitch | 8/9 | 085a | 0/94 | .857 | .833–1 |
| 60 s vertical speed | 8/9 | 106b | 0/94 | .929 | .917–1 |

All support requirements passed. At 300 s acceleration missed the
required .05 lead over pitch. Omitting 090 from scoring reverses its
lead over speed (.917 vs 1) with unchanged cutoffs. The 60 s check
recalibrates each measure on the same cycles. Both durations flag
061c on all measures. At 300 s its values were .01335 in tag units,
.598° and .00349 m/s, against .01448, .690° and .01274 m/s.
Neither 061b nor 061c contributed to those cutoffs.

**Why 8/9 is weak evidence.** Only a date containing the global
maximum can incur a miss under this rule. Date 106 has two proxies
and 090 has one, explaining the entire 300 s score difference.
The controls tell us more about what the screen might discard.

[Further challenge after observing 0/94](https://github.com/weals-theater/whales2human/commit/469499afbc451b5cc297c28d912de08fe77cc525).
Apply the unchanged cutoffs to six other 10 Hz tags in the recipient
manifest on disjoint dates. From 34 cycles exclude two short windows
and six unlabelled endings. There were six controls on 097a, two on
100a, seven on 100b, five on 103a, none on 115b and six on 133a.
All measures spared **26/26 controls on four dates** at both window
lengths. Each cell below shows the smallest control value divided by
its applicable cutoff. A value at or below one would flag a control.

| Controls | Acceleration | Pitch | Vertical speed |
| --- | ---: | ---: | ---: |
| Original, 300 s | 4.39 | 2.76 | 2.90 |
| Additional, 300 s | 4.34 | 4.06 | 7.17 |
| Original, 60 s | 3.32 | 2.78 | 2.89 |
| Additional, 60 s | 3.70 | 3.04 | 11.12 |

The closest additional 300 s pitch case was 133a at 9,830.6 s.
An independent implementation checked the cycle counts and scores.
The additional controls come from the same archive. They test
specificity only on repeated deep dives. A shallow animal that
remains still or a final ascent without another dive is outside
this control set. W02 proxies may depend on the same sensor traces.
We cannot estimate true detachment sensitivity, infer a release
time, or use these results to relabel the seven 061c forecasts.

## Does the magnetic vector also turn?

[In #509](https://github.com/Waland2/whales2human/blob/ec87e784771ac92645f314f6af04aee2b113fd36/experiments/shallow-search/README.md#was-the-tag-still-attached)
the disputed 061c ascent had 14.85 turns of unwrapped heading.
We knew this value when specifying the [measurement check](https://github.com/weals-theater/whales2human/commit/dc972a168cacc21cf41a1135c1621ef2f918cee6).
Does the effect depend on converting the axes to the animal frame
or unwrapping the published angle?

**The magnetic vector winds 14.85386 times** about the mean
acceleration direction in the 300 seconds ending at 22,434 s.
The published heading gives 14.85309 turns in the opposite
convention. We compare magnitudes. The difference is 0.00078 turns.
Each minute has the same direction, with 2.83, 2.96, 3.11, 2.95
and 3.00 turns. Taking every tenth sample preserves the count to
eight decimal places. An independent calculation using two fixed
axes in the projection plane reproduces the result.

Use stored [S06](../../SOURCES.md#s06-depth-and-posture) A and M
in the tag frame as described in [S18](../../SOURCES.md#s18-tag-fields).
Project M perpendicular to mean A and sum signed angles between
successive projections. The smallest projected fraction is .768
and the largest step is 3.46°. No A direction deviates by more
than 10° from the mean. The field measurements themselves carry
the pattern, so a discontinuity in the reported heading alone
cannot account for it.

The same stringent test requires at least ten turns, at least one
each minute in the same direction, agreement within half a turn
and stability under decimation within a tenth. Of nine measurable
W02 terminal ascents only 106b passes (19.69 turns). On the same
date 106a has 1.89. Of 94 original and 26 additional controls only
two and one respectively pass the measurement gates. Seven first
fail the projection gate and 110 the tilt gate. The three measurable
controls show at most 0.103 net turns in magnitude, including 0.029
on 061c at 6,384.1 s.

**117 abstentions cannot count as negative controls.** A stable
axis is a strong selection criterion. The heading uses related
sensors, so agreement cannot distinguish tag slip, a free instrument,
animal motion or a changing field. The seven forecasts remain one
episode of uncertain attachment.
