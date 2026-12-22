# The last depth change beat the forecast using sonar exposure

T-941 · [#941](https://github.com/DenisSergeevitch/whales2human/pull/941)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory.

[Plan before forecasting](../../experiments/sound-at-the-tag-plan.md)
· [Post hoc limits](../../experiments/sound-at-the-tag-limit.md)
· [Reproduce](../../experiments/README.md#sound-at-the-tag).

Even with a known emitter, does measuring the received signal at the
animal improve our forecast of its next minute of vertical travel?
On seven held deployments, adding the exposure level saved **1.1 cm**
over a model with the schedule and movement history. We required
25 cm. Simply repeating the last change in depth beat the exposure
model by **1.20 m**. That result retires this particular forecast.

## A known source and a specific receiver

Use [Isojunno and the 3S teams' S148M](../../SOURCES.md#s148m-norwegian-minute-records).
The source was an experimental sonar. The target animal carried the tag
approached by the transmitting vessel. Use its first focal session per
mode (continuous CAS, pulsed MPAS or HPAS). Omit repeats including
CAS2. Keep each deployment together across passes and midnight.
Only use the other tag on a simultaneous pass to challenge the
specificity of the measured level. No new field work.

[Isojunno et al. (2020)](https://doi.org/10.1242/jeb.219741) studied
behavioural states, buzzing and fluking. This is a different target.
[#449](https://github.com/DenisSergeevitch/whales2human/pull/449) and
[#478](https://github.com/DenisSergeevitch/whales2human/pull/478)
examined buzz rates, [#878](https://github.com/DenisSergeevitch/whales2human/pull/878)
used the other whale's feeding marks before exposure. Earlier project
work used these deployments. We knew the published results, coverage,
label types and ranges before recording the plan.

The [release README](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt)
distinguishes per-minute maxima from the running maxima named in
Table 2 of the paper. In adjacent full minutes of the selected sessions,
SELmax fell in 326 and SPLmax in 336 of 1,185 finite comparisons.
Neither running column ending in `_incr` fell in 1,241 comparisons.
Use the former two separately. Energy uses the largest single-signal
exposure level in a minute. Pressure uses the largest received sound
pressure level. The archive's SLmax here contains mode labels. We
control the programmed schedule, without a per-transmission output log.

## Which movement came later?

1. Take a full tagged minute inside the exposure interval in etab.
   Leave the next minute for the signal boundary. The article describes
   19 s continuous or 1 s pulsed signals every 20 s. The release does
   not specify how a straddling transmission was assigned.
2. At the start of the third minute predict its signed change between
   first depth readings 60 seconds apart, positive down. Require a
   recorded endpoint by session end and uninterrupted clocks from
   six minutes before the cue. History can extend before the session.
   No selection by depth or by future sound.
3. Grant the released movement and click summaries through the end of
   the intervening minute. Thus even a response in progress can already
   enter the baseline. These are retrospectively processed observations.
   No fitted behaviour states or later session maxima enter the forecast.

| Rows, in exclusion order | 2016 train | 2017 test |
| --- | ---: | ---: |
| Deployments / sessions | 5 / 14 | 7 / 19 |
| Labelled minutes | 574 | 765 |
| Outside session boundaries | 28 | 37 |
| Target beyond session | 28 | 36 |
| Incomplete time series | 0 | 3 |
| Missing level | 6 | 35 |
| Missing movement or click variables among remaining rows | 0 | 0 |
| Used | 512 | 654 |

## Results in metres

Compare zero change and repeating the previous minute with four
corrections to that repetition. History uses depth, recent changes,
pitch, fluking, regular clicks and feeding buzzes. Schedule adds mode
and elapsed minutes with a bend at 20 minutes for the ramp. Energy
and Pressure each add one column to Schedule. Train standardized
ridge models once on 2016, penalty 20. Average absolute error within
deployment then across deployments. Gain is Schedule minus Energy.

| 2017 tag | Minutes | Repeat | History | Schedule | Energy | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 179a | 110 | 26.168 | 25.256 | 25.138 | 25.144 | −.0057 |
| 180a | 102 | 18.116 | 18.051 | 18.472 | 18.455 | +.0169 |
| 182b | 84 | 17.045 | 14.757 | 14.606 | 14.597 | +.0084 |
| 184a | 71 | 10.430 | 9.778 | 9.662 | 9.652 | +.0104 |
| 186b | 108 | 17.269 | 23.939 | 25.554 | 25.561 | −.0067 |
| 188a | 114 | 27.773 | 29.448 | 29.608 | 29.615 | −.0067 |
| 191a | 65 | 11.863 | 13.766 | 14.066 | 14.008 | +.0582 |
| Equal deployment | 654 | **18.381** | 19.285 | 19.587 | 19.576 | +.0107 |

Zero change gave 31.352 m and Pressure 19.579 m. Support requirements
held. The [joint test](../../experiments/sound-at-the-tag-plan.md)
failed on size, consistency (4 of 7 positive, needed 6), comparison
with History and Repeat, and one paired substitution. On sw17_180a
(CAS, cue UTC ms 1498796059200) the whale went 83.30 m deeper.
Schedule predicted 62.60 m and Energy 62.05 m. The extra error of
.552 m exceeded the largest individual saving of .384 m.

- Dropping one deployment left gains from .00278 to .01360 m.
  18 of 128 sign choices across the seven deployment gains were at
  least as high. This is a symmetry reference on seven units. The
  654 overlapping histories cannot supply 654 independent trials.
- Taking every sixth eligible row per session (119) reversed the
  gain to −.01466 m. This thins overlap without eliminating it.
  By mode, gains were −.00843 (209 CAS), +.01115 (220 MPAS)
  and +.02113 (225 HPAS).
- Refitting to predict the minute ending immediately **before** the
  cue with its own earlier history gave +.00356 m. This deliberately
  allows later sound into a past prediction. Its smaller gain still
  leaves movement and geometry as plausible influences on exposure.

## Did the receiver matter?

On 649 windows, substituting each available 2016 level of the same
mode and elapsed whole minute gave 19.67675 m against 19.67234 m.
Average donor errors, keeping all other inputs fixed. Five windows
had no donor. Of 2,994 donor pairs, 1,607 were in the ramp. In 965
of those, elapsed times differed by at least 20 s, a transmission
cycle. These controls approximate the schedule. Averaging absolute
errors over alternatives can itself penalize variable donor levels.

| Focal receiver | Matched | Own level | Other tag level | Observer clock minus focal |
| --- | ---: | ---: | ---: | ---: |
| 182b | 80/84 | 14.3933 | **14.2869** | +18.8 s |
| 186b | 71/108 | **26.6445** | 26.6610 | −7.0 s |

For 182b four other-tag measurements were missing. For 186b no
corresponding MPAS minutes were available on 186a. The offset
preserves at least 41.2 s before prediction, but tags need not
contain the same transmissions. A different tag also changes
distance and orientation relative to the vessel.

## Could shrinkage alone explain the failure?

After seeing the result we [fixed two checks](../../experiments/sound-at-the-tag-limit.md).
Keep Schedule fixed and allow one common multiplier chosen with the
2017 answers. For each window divide the Schedule error (truth minus
forecast) by the proposed adjustment. Its absolute loss is minimized
individually at that ratio. The joint minimum is a weighted median
of ratios, with weights equal to adjustment magnitude divided by
the number of windows on that tag. Zero adjustments have fixed loss.

| Adjustment | Best multiplier | Largest saving | Range of maxima omitting each tag |
| --- | ---: | ---: | ---: |
| Energy forecast minus Schedule | 16.08181 | .07771 m | .01129–.12881 m |
| Level residual after linear projection on Schedule inputs | .16008 m/dB | .03892 m | .00072–.08559 m |

A correlated column can alter the effective ridge penalty. For the
second check remove the linear part of the measured level explained
by the baseline inputs using 2016 only. Even granting hindsight,
neither adjustment reaches .25 m. These ceilings apply only to these
two directions separately. They say nothing about other models or
windows.

Independent Codex code rebuilt the clocks, fits and controls. All
654 held keys and missing-value patterns matched. The largest
disagreement in 7,340 finite values was below 2e−12 m. Enumerating
all coefficient breakpoints reproduced both maxima and all deletions.
This verifies calculations on the same observations.

Order of exposure, other animals, time of day and actual range remain
possible confounders. To test an immediate response, align individual
transmissions to the same arrivals on synchronized receivers, track
range and measure movement from before each arrival. The present
result cannot settle disturbance effects or communication between whales.
