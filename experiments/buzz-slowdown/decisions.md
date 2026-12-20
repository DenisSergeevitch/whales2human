# Decisions · T-402

## Before forecasts

[First commit](https://github.com/9yocat-rgb/whales2human/commit/999d00297e9938127748818854a1ef4f0d781d45)
and [draft #402](https://github.com/DenisSergeevitch/whales2human/pull/402)
preceded pairing any click feature with B's outcome. I used published
scores, inspected field definitions, headers and time and position
coverage. S148M has no coordinates on any of the three 2005 tags.
S299R will supply an estimated track check for 2017 only.

**Replace the half-second movement inputs before scoring.** On
the three development tags I checked whether the half-second bins
were available at fixed times. All 10,077 full bins agreed with
independent detection counts. But the first partial bin was 10 ms
plus the remainder of the *eventual* audited duration modulo 500 ms
in all 125, 191 and 217 series with bins. The final edge fell 10 ms
past the marked end. A 7.6 s mark began with 110 ms and a 7.2 s mark
with 210 ms. Forty marks longer than five seconds had no bins.
Even choosing only completed bins would require an end-dependent
schedule. No score using the planned binned motion has been computed.

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
instead. At each onset take the latest minute start at or before it,
first depth there and changes from the two preceding boundaries.
Use only completed minutes for stroke, pitch, regular clicking and
buzz count. Require two complete minutes in the wearer's own record.
Use the team's recording clock and keep the original joint windows
for the forecast. This costs sub-minute motion resolution. Use S243C
detections in fixed onset-relative intervals as planned. No later
quality or class filter. Keep dates, score, cue and thresholds fixed.

**Test the clock problem separately.** Before checking any other
deployment, predict the same remainder rule for *every* buzz with
an exact onset match and a following full bin inside the release
window, allowing its 10 ms overhang. Compare against assigning the
next such width cyclically within tag, by start time. Count missing
bins, singletons, wrong remainders and tags. One exception disproves
an exact rule. Test on all 21 other tags first, keeping the four
2017 test tags sealed until the forecast run. Only the measurement
check uses those 21 tags. No cross-tag inference about behavior.
Also check the arithmetic consequence at age 9.9 s. With duration
in tenths, any ending in (9.9,10] requires first width 10 ms if
the rule holds. Count misses and false alarms beside rotated widths.
This uses hindsight and cannot be a legitimate forecast.

**Other pre-score checks.** Keep repeated B histories together by
wearer, recompute after retaining only the first B per donor, and
break down by B already slowing versus stable or faster. Check
estimates on prefixes without clipped detections. Check the original
T-246 timing with audited ends and last available individual
detections separately. A positive timing margin cannot show hearing.

The first `phase.py` run stopped before comparison on unassigned
`NA` rows in `btab`. Skip and count rows with all named fields
missing. No change to eligibility or the predicted remainder.

## After the non-test clock check, before any forecast scores

[Phase check](https://github.com/9yocat-rgb/whales2human/commit/620e207c2d7c6e18e4695d6857eb7ed4c1842aa0)
with [parser fix](https://github.com/9yocat-rgb/whales2human/commit/53fab17)
on 21 additional tags gave 1,925/1,933 versus 211/1,933 rotated.
The exact width formula failed. Seven predicted widths exceeded the
observed width by precisely 500 ms. For sw10_150a_103, 7.83250000000044 s
and 0.342499999998836 s round in opposite directions. The original
ten-second diagnostic caught 4/8 with 133 false alarms vs 0/8 with
123 rotated. 886 durations were off the assumed tenth-second grid.

Keep those scores. Check the physical grid using **unrounded**
differences. Require just an unambiguous exact first-bin start
and width, including marks without a second full bin. Count any
remainder more than one microsecond from a multiple of half a
second in (duration + .010 s − width) as a miss. Test on the four
still-reserved tags alongside the frozen formula. Rotate as before.
Count the 9.9 s implication separately for tenth-grid durations.
Measure how often the first full half-second rate after the partial
bin differs from the rate in a fixed [0,.5) window on the seven
paired tags, directly from the individual detection times. Check
the released count too. These checks cannot attribute a behavioral
result to the binning choice.

For the forecast, audit whether any ostensibly active B has its
last detection before five seconds, as a diagnostic only. Use only
data through the decision in the features, including fixed click
windows. Omit the latest donor if its history is invalid and abstain
on that B. No skipping back to older valid histories.

The initial synthetic example for a 600 s lead started the caller
before joint coverage. The eligibility check correctly rejected it.
Moved the invented start later to test the lag in isolation.

## Development

[Frozen training run](https://github.com/9yocat-rgb/whales2human/commit/75728941911926a93ac4ebc3e785bf723a8f8609)
gave 155 endings in 221 decisions using 109 donors. In-sample log
loss rose .242612345 → .243092659. Only 12 decisions had positive
A slowdown, and two B marks had no detections after the forecast.
Deleting one donor can change the sign. Keep all settings. The
optional rate audit then stopped on an unavailable `ltab` rate.
Count missing rates separately without changing timing eligibility.

## Before the two-pair evaluation

The unrounded, wrapped remainder check agreed in 533/533 on the
trio and 1,964/1,964 on the other 21 tags, vs 108 and 211 after
rotation. For the trio 328/533 first full bins differed in count
from the fixed first half-second. Verify on the two reserved pairs.

With little positive slowdown in development, report how demanding
the 1% threshold is. Assume the updated probabilities are exactly
right and calculate the expected log loss of each rule under those
probabilities. The difference is the mean Bernoulli KL divergence.
Also give the chance of clearing the 1% context bar under 10,000
simulations per test day using independent uniforms and then a
common uniform per donor. These are calibration illustrations, not
estimated field probabilities. Check exposure overlap using S101T
Table 3.8, and show results before each first no-sonar approach.
Use the same fitted probabilities. No change to the primary test.

## Reserved evaluation and next challenges

[Local freeze](https://github.com/9yocat-rgb/whales2human/commit/638f4a6b9b2e8f18935ff843f66bb1519f6a7d27)
preceded the one evaluation of both 2017 pairs. The push needed
a retry. Treat both dates as used. The second implementation
independently recovered all 428 training and test rows. July 1
loss rose .494935415 → .497616668 on 82 decisions. July 5 fell
.547721649 → .529248760 on 125. Both cleared support. The gain
failed on July 1 and 1,210 of 1,999 shifts matched or beat the
equal-pair saving. Retire this rule. The refined phase relation
held on 575/575 unambiguous exact starts vs 119 rotated. The
original millisecond formula held on 574/574 with the second bin.

All 12 positive T-246 decisions in 2017 were too early for A's
last detection under the stated assumptions. They include two
hits, one discordant comparison. I saw ten uses of a differing
2017 duration in the new forecast and no missing onset links.
The following are **post hoc**, to challenge the timing and the
favorable July 5 result. No new forecast or test dates.

* Check both labels at matched starts. Count changed targets,
  exclude conflicts, field sessions and B marks without later
  detections. Check each July 2017 T-246 hit via a second time
  join and distance formula. Compare the latest available B-side
  position evidence with S148M and check clocks using marked
  starts per minute. See also [#401](https://github.com/DenisSergeevitch/whales2human/pull/401),
  a separate audit of proximity on the same Norwegian tags.
* Could a different relative clock rescue the timing? T-246
  requires A active at t−5 and B ending by t+5. Even changing
  the clock cannot put ten seconds between those annotated ends
  and retain a hit. Try **every** ordered combination of A marks
  and B marks longer than five seconds on opposite tags per date,
  including out-of-window combinations. Give sound ten seconds,
  plus the gap between the last A detection and A end, plus the
  original stress allowances. Also try sending at A onset.
  Report unresolved and compatible pairs separately. Hold each
  mark's own duration and estimated start position fixed.
* Enumerate all within-caller rotations by direction, preserving
  repeated use. Compare with replacing A's x by that caller's
  mean over distinct selected marks (hindsight, no claim of
  forecastability). Check who contributed the actual slowdowns,
  how signs split by recipient and whether the effect survives
  the above exclusions. Never revise the decision threshold.

## After the all-combinations check

The exact rotation comparison gave 233,253/381,150 as good or better.
Among all pairs, including noncontemporaneous ones, 4,307 on July 1
and 414 on July 5 could not be excluded using the last A detection.
Missing positions left another 453 and 2,585 unresolved. So the
ten-second bound alone does not reject all possible pairings. Ten
forecasts used three marks with conflicting durations.

Two final retrospective checks, without changing forecasts.

* For each possible T-246 hit take the sole 5 s grid point on B
  with the end in (t,t+5]. Solve for the closest relative shift
  that makes A active at t−5 and ended by t−2 and still permits
  arrival by B's end. Allow a full minute either way, as a stress
  case motivated by the resolution of the S148M check. Count
  compatible, excluded and unresolved pairings. Let each pair
  shift separately and ignore absolute coverage, both generous.
  Keep positions tied to individual marks, as in the previous check.
* Identify any additional bouts inside disputed S101B marks in
  S299R. Report sensitivity using last detected clicks in place of
  B end labels on the same recorded predictions where still at risk.
  Check the unrounded phase count independently in decimal arithmetic.

## Clock challenge and final interpretation checks

The two offset calculations agreed. Of 39 July 1 combinations within
a minute, 11 could pass the stressed last-detection test. None of
143 on July 5 could. Every combination in these ranges had a fix
and an A detection. Each of the five disputed btab durations with a
position match contained an additional buzz start in S299R. One
forecast target changed under that release. Using the last detected
click on B instead also changed one target, leaving three B marks
without detections after the decision. The independent decimal check
gave 3,072/3,072 widths versus 438 with the next width on that tag.

Two descriptive questions arose from those checks. Given the very
different ending rates of the July 5 wearers, how many endings after
slowdowns would their own sample rates alone suggest? Hold the number
of slowdowns fixed by direction. This uses the outcomes and is no
forecast. For each of the two T-246 hits on the 2017 clocks, could
sound from the **start** of A's nominated buzz arrive by B's marked
end? Apply the same speed and error allowances. These are post hoc
interpretations of the frozen comparisons.

On July 5 the two observed wearer rates imply 38.746 endings for
the 46 forecasts with slower A clicks. We saw 38. On July 1 the
figures are 0.294 and zero for two forecasts. The two 2017 hits
allowed 23.4 and 31.9 s from A onset to B end, still short by 18.9
and 11.5 km under the favorable assumptions. The two implementations
agree to the reported precision. The last-click sensitivity changes
sw17_186a_57, a different mark from the S299R target change. I also
checked the run times against the text of S101T Table 3.8. The
primary code and scores are unchanged.
