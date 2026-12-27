# Faster search clicks gave little warning of a change in the other tag's depth

## Corrected depth forecast

**The small average change switched from harm to help. The prediction
still fails.** Adding the change in A's click pace reduced the error
of predicting a large depth deviation on B by 0.091%. The
[original rule](../../experiments/depth-surprise-plan.md) required 1%.
When B kept a steady pace, the extra information still hurt slightly.

[#3328](https://github.com/DenisSergeevitch/whales2human/pull/3328) · @TeaOwl with Codex · 26 December 2026 · Exploratory correction to
[#784](https://github.com/DenisSergeevitch/whales2human/pull/784).
[Plan](../../experiments/depth-clock-plan.md) ·
[Replay](../../experiments/README.md#t-784-depth-surprise) ·
[Movement and hunting](../current/listener-summary.md) ·
[Listener forecasts](../current/listener-map.md)

At 30 s, forecast whether B will be more than two metres from the
depth predicted by continuing its last ten seconds of travel for ten
more seconds. Keep the same [features and date split](#what-the-forecasts-used).
A shorter median gap on A should raise the predicted risk. Each
date gets one vote. Lower Brier scores mean better probabilities.

### What the clocks changed

Use the same [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [Jacobs et al. pressure series](../../SOURCES.md#s06-depth-and-posture).
Of 5,320 directed opportunities, 4,048 failed the history screen and
48 the duplicate screen. The [078c break](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692)
then removes 97 blocks in both directions, including 64 misses.
This alone reverses the average change (.192997 to .192842, 325
misses). No further blocks fail pressure, depth or follow-up checks.

On April 1 [091a pressure skips 11.23 seconds](next-click.md).
Subtract that duration before indexing pressure after the skip.
No qualifying block straddles it. Keep the two click trains 2,011.47 s
apart on their local clocks. On 091a as B, 25 misses become hits
and 21 hits become misses. On 091b as B no labels change, although
A's movement history changes. The archived depth alongside each
last 091a click now differs from pressure by over 2 m on **129 of
150** blocks (median absolute difference 6.91 m, maximum 19.77 m).
The earlier agreement checked two values with the same timing
error. No other tag had a discrepancy above 2 m.

### Results on 515 blocks

| Held-out date | Misses / forecasts | History | Add A's pace change | A coefficient |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 67 / 250 | .161135 | .161026 | +.02732 |
| 2015-03-19 | 59 / 146 | .236241 | .236767 | +.02857 |
| 2015-03-31 | 103 / 334 | .184432 | .184340 | +.02962 |
| 2015-04-01 | 92 / 300 | .179919 | .178905 | +.01934 |
| Equal dates | 321 / 1,030 | .190432 | .190259 | |

Three dates improve and all slopes are positive. Training prevalence
alone scores .219472. Dropping B's last pace from the full model gives
.189565. Moving A's pace change one eligible block forward cyclically
per recipient and refitting gives .190676. This single decoy also
disturbs relations among A's own gaps. It supplies no significance test.

| Recipient check | Misses / forecasts | History | Add A |
| --- | ---: | ---: | ---: |
| Pace stable within 5% | 177 / 632 | .175254 | .175282 |
| Pace changed more | 144 / 398 | .216658 | .215965 |
| Next bin fails regularity | 48 / 118 | .208206 | .208283 |
| Next bin regular | 273 / 912 | .188407 | .188195 |
| Previous projection missed | 172 / 312 | .245143 | .244358 |
| Previous projection within 2 m | 149 / 718 | .166909 | .166740 |

On 078a at block 17,640 s the error was only 1.67 m but adding A
raised the miss probability from .804 to .906. On 078c at 11,320 s
it rose from .275 to .345 for a real 3.45 m miss. Dropping one test
date gives changes from −.000405 to +.000108. Dropping April reverses
the sign. Refitting without each date gives savings of .000010 to
.000144. Even choosing the best mixture separately after seeing
each date reaches only .190026 (0.21% better than history).
Rebuilding with second-clock shifts of −2 s and +2 s gives .186490
to .186166 on 1,010 forecasts and .197672 to .198213 on 1,020.

Independent integer binning and augmented least squares reproduced
every corrected primary row and probability within 1e−9. These are
four reused dates. Two directions share each block. Neither the
duplicate screen nor pressure identifies which whale produced or
heard a click. Shared dive phase remains plausible. Test new pairs
with timed arrivals and continuous pressure before interpreting
the small change. Missing detections cannot establish silence.

## Original analysis before the two clock repairs

**Retire this forecast.** Adding the other whale's latest change
in regular click pace improved three dates slightly. A larger loss on
19 March 2015 raised the average Brier score from .189344 to .189680.
The required 1% reduction failed. Even choosing the better mixture
of the two forecasts separately after seeing each date could save
only 0.017%. Pressure follow-up retained 139 forecasts for which
the next click bin did not qualify as regular.

@TeaOwl with Codex · exploratory · [Plan](../../experiments/depth-surprise-plan.md)
· [Replay](../../experiments/README.md#t-784-depth-surprise)
· [Dive intentions](../current/dive-intention.md)

## Forecast at the end of three ten-second bins

[#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
studied signed travel and [#687](https://github.com/DenisSergeevitch/whales2human/pull/687)
studied movement. [#775](https://github.com/DenisSergeevitch/whales2human/pull/775)
required continuing regular clicks to score pace. Here we ask whether
faster clicking by A predicts a change in B's path in either direction.
Project B's most recent ten-second depth change forward ten seconds.
Score a miss if observed depth differs by more than 2 m. A shared prey
patch or a turn already underway could explain a miss.

Use 225,059 rows on eight Dominica tags from
[Marques and colleagues, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and 10 Hz pressure from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture).
These are four previously examined dates. Use the second-run clocks
from [#429](https://github.com/DenisSergeevitch/whales2human/pull/429),
adding 1870.17, 2466.84, 1449.72 and 2011.47 s to the second tag
on 119, 078, 090 and 091 respectively. See the April uncertainty in
[#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
Clock estimates are retrospective. Pressure is measured separately
from click detection, on the same tags. Click-linked depth and
pressure may derive from the same sensor.

Take 40 s blocks on the first clock from the block containing the
later first click through that containing the earlier last click.
This retrospective range screen can miss partial coverage at edges.
Round times to nanoseconds. Each history bin on both tags needs six
or more listed clicks, all internal gaps .25–1.5 s. Reject histories
with four or more cross-tag time differences within a common 4 ms
interval inside ±3 s if their count reaches 20% of the smaller
history click count. This could miss echoes or drifting duplicates
and reject chance coincidences. The two wearer labels are provisional.
Neither source proves that B received A's clicks before prediction.

Use each tag's own last pressure sample at or before each boundary.
Apply [T-297](../current/pair-range.md) release stops. Require finite
depth history on both tags, B depth at least 20 m at prediction and
finite B depth ten seconds later. Among 1,224 last history marks
(one per tag per retained block), all click-linked depths were within
2 m of the corresponding pressure sample. The largest difference
was 1.88 m on 078a. This check alone cannot establish precise alignment.

| Pair | Directed opportunities | Irregular or incomplete history | Shared screen | Kept | Misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 1,290 | 1,024 | 16 | 250 | 67 |
| 078a/c | 1,278 | 936 | 2 | 340 | 123 |
| 090a/b | 1,574 | 1,226 | 14 | 334 | 103 |
| 091a/b | 1,178 | 862 | 16 | 300 | 96 |

No further depth, release or follow-up exclusions. Both directions of
612 blocks enter the same date fold. The 389 misses are correlated.

## What the forecasts used

Use current depths, each tag's last three signed displacements and
absolute differences of successive displacements, B's three log
median gaps and A's first two. Add the log of A's second median gap
divided by its third. Positive values indicate acceleration. Train
on the other three dates, standardizing on training rows. Use ridge
regression with penalty 10 on summed squares, unpenalized intercept
and predictions clipped to [0,1]. Controls use training prevalence
or drop B's third log gap from the augmented model. Average squared
probability errors within each date, then weight dates equally.

| Test date | Training prevalence forecast | History | Add A | Drop B's last pace from full | A slope per training SD |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | .200094 | .160622 | .160598 | .160456 | +.00046 |
| 2015-03-19 | .234595 | .220090 | .221564 | .221000 | +.02091 |
| 2015-03-31 | .213451 | .185835 | .185780 | .184799 | +.00186 |
| 2015-04-01 | .217608 | .190831 | .190778 | .190722 | +.00144 |
| Equal dates | .216437 | .189344 | .189680 | .189244 | |

All four dates cleared 30 forecasts with both outcomes. Positive
training slopes on all folds and three test wins met two criteria.
The stable-pace requirement failed along with the overall target.

| Fixed forecasts | Misses / n | History | Add A |
| --- | ---: | ---: | ---: |
| B median changed at most 5% | 224 / 778 | .180134 | .180636 |
| B changed more | 165 / 446 | .209387 | .209317 |
| B still regular in bin 4 | 333 / 1,085 | .185845 | .186207 |
| B failed regularity in bin 4 | 56 / 139 | .220054 | .220181 |
| Prior projection already missed | 209 / 372 | .251477 | .251781 |
| Prior projection within 2 m | 180 / 852 | .162330 | .162680 |

Bin 4 regularity is a retrospective diagnostic. Failures include
incomplete annotation and say nothing definite about silence.
For B on tags a/b (a/c for 078), changes in Brier error in millionths
were +24/−70 on 119, +3357/−409 on 078, −10/−99 on 090 and −6/−101
on 091. The two directions are not independent replications.

## How much did one date matter?

Omitting one test date leaves changes from −.000044 to +.000466.
[After scoring](../../experiments/depth-surprise-check.md) we also
refit after removing each date entirely. Only dropping 078 gave
a saving, .179000 to .178963. The other three deletions raised error
by .000835 to .001230. Shifting the second clock by −2 s gave .189371
to .189288 and +2 s gave .194722 to .195064, each on 1,214 forecasts
with eligibility recomputed. The sign is fragile.

For 078c, block start 11,320 s, a 3.45 m miss became more probable
(.260 to .310). For 078a at 17,640 s, a 1.67 m deviation stayed within
tolerance but the predicted miss probability rose from .792 to .870.
These were the largest improvement and loss on that date.

For history residual r (prediction minus label) and forecast change d,
the squared error of a mixture is (r + wd)². Within each test date
clip −sum(rd)/sum(d²) to [0,1]. This optimistic bound selected history
alone on 078 and the full model elsewhere, yielding .189312. It only
bounds mixtures of these two fixed probability vectors per date.

A second local implementation grouped raw times into bins, screened
delays by ordered differences and used augmented least squares. It
recovered every case, feature and probability. This checks computation
on reused records. A decisive test needs new jointly timed encounters
with independent localization and pressure coverage through detection
gaps.
