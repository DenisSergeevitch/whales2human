# T02 · When the same pulse is easier to find before a call

**A detector found more of the identical inserted pulses before a wearer
start in all 11 clips. The earlier cue helped forecast another start on
May 20 and hurt on May 23.** Retire this forecast. How much of the
observed timing pattern comes from recording or labeling remains open.

@khakhulin with OpenAI Codex · [#908](https://github.com/DenisSergeevitch/whales2human/pull/908)
· [Plan before scores](../../experiments/pulse-recovery/plan.md)
· [Checks and correction](../../experiments/pulse-recovery/checks.md)
· [Replay](../../experiments/README.md#paired-pulse-recovery)
· [Shared rhythm](../current/shared-rhythm.md)

## Why test the recording?

A sperm whale produces a short group of clicks called a coda. In
[#737](https://github.com/DenisSergeevitch/whales2human/pull/737) and
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865), another
voice often started a coda shortly **before** the tagged whale began one.
If the tagged whale's later clicks hide other sounds, equally frequent
arrivals on both sides could still look like a lead. The duration check in
#865 gave little support to masking on earlier recordings.
[#404](https://github.com/DenisSergeevitch/whales2human/pull/404) and
[#888](https://github.com/DenisSergeevitch/whales2human/pull/888) searched
for unmarked calls. Here we know exactly which pulses were added.

**Example.** Take the first pulse of row 3 in `sw140a_Coda_2`. Digitally
add it 475 ms before the start in row 4, then separately 475 ms after it.
Before, the largest change in the waveform is 153 samples (2.55 ms)
before the insertion center, exactly where it is in the donor. After, a
peak 937 samples (15.62 ms) past the center still wins. It is within one
sample of the wearer's second marked click. The later copy fails even
though we know it is present. This example includes existing saturation.

## What the detector missed

Use the May 2018 Dominica recordings from [Gubnitsky, Mevorach, Gero,
Gruber and Diamant](../../SOURCES.md#s04-may-recordings). B is the local
wearer credit and A pools the other rows on that tag. At each eligible
B start, take isolated A first pulses from elsewhere in the clip.
Insert each at 16 distances from 225 to 975 ms, one copy at a time on
each side, retaining the original background. Require the largest
absolute sample change in ±25 ms to stand out above prior noise and land
within ±5 ms. Recovery also requires that the site previously failed
and the peak now lies within 1 ms of the donor peak.

| 2018 | B starts | Paired placements | Recovered before | Recovered after | Only before / only after |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 20 | 99 | 33,568 | 28,927 (86.2%) | 21,675 (64.6%) | 10,037 / 2,785 |
| May 23 | 74 | 13,728 | 11,407 (83.1%) | 9,670 (70.4%) | 3,534 / 1,797 |

These are repeated digital mixtures of **two reused dates**. Artificial
trials share pulses and backgrounds. Removing any one clip left the
before advantage between 13.7 and 23.1 percentage points on May 20 and
11.1 and 20.9 on May 23. At half amplitude it was 24.7 and 13.0 points.
Moving the center 2 s later reversed it, from +21.6 to −5.0 and +12.7
to −3.4 points using the same donors on 33,168 and 13,664 pairs.

**Post hoc challenges.** With a B click within 25 ms only at the later
placement, recovery was 6,782 vs 502 of 7,832 on May 20 and 2,051 vs 65
of 2,240 on May 23. This subset accounts for 8,266 of the 8,989 net extra
earlier detections. Proximity alone cannot identify the cause.

| Paired restriction or detector | May 20 before / after | May 23 before / after |
| --- | ---: | ---: |
| No B click within 25 ms on either side | 22,066 / 20,859 of 25,214 | 9,352 / 9,507 of 11,390 |
| Neither mixture, background nor donor reaches 99.9% of full scale | 22,968 / 18,996 of 26,561 | 9,830 / 9,350 of 11,972 |
| Search only the inner 5 ms each side | 26,647 / 20,985 of 33,568 | 8,715 / 7,699 of 13,728 |
| Plant three clicks, find the first | 26,507 / 19,772 of 30,768 | 10,957 / 9,295 of 13,168 |
| Same mixtures, find at least two | 27,687 / 22,776 of 30,768 | 11,474 / 10,656 of 13,168 |

Away from B marks the sign differs by date. Shortening the search
changes which sites already pass, especially after B (12,546 vs 6,912
before on May 20 and 6,029 vs 5,013 on May 23). Those sites cannot
earn a new detection. A three-click context narrows the gap on both
dates. These checks change the backgrounds or detector. None measures
what a whale heard or what a human annotator would miss.

## Could this explain the marked timing?

Count A first marks 0.2 to under 1 s either side of B. For each B start,
allocate its total marked pairs in proportion to that start's before and
after recoveries. This asks what equal underlying incidence could look like
if the marking process had the detector's sensitivity at these placements.

| 2018 | Marked before / after | Before at equal visibility | Before calibrated | At half amplitude |
| --- | ---: | ---: | ---: | ---: |
| May 20 | 33 / 22 | 27.5 | 31.10 | 31.84 |
| May 23 | 12 / 5 | 8.5 | 9.20 | 9.31 |

All 173 centers had donors and recoveries. Both dates clear the support
floor. Both observed counts exceed calibration, but **neither excess
survives every deletion**. Without 140b 11 it is 24 vs 24.88. Without
143a 7 it is 4 vs 4.51. The observed minus calibrated ranges are
−0.88 to +5.29 and −0.51 to +5.15 pairs. We cannot rule out this rival.
The allocation assumes balanced arrivals over the tested donors and
lags. Marked pulses are themselves selected for visibility. This
sensitivity check leaves the published hazard ratios unchanged.

## Could we forecast B's next start?

Following [#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
and [#864](https://github.com/DenisSergeevitch/whales2human/pull/864),
predict a new marked B start in the next 200 ms. Compare waits at the same
age since B last started in the same clip. Rank them given how many will
return, counting each positive once. Use B's previous spacing and any
recent A click. Multiply that weight by 1.5 for a marked A start 0.2 to
under 0.8 s old that passes the waveform screen. Its last required sample
is at least 175 ms old. The A marks and roles are supplied retrospectively.
The planted pulses never enter the forecast.

| Loss in nats per return, lower is better | May 20 | May 23 |
| --- | ---: | ---: |
| Equal within age and clip | 1.97657 | 2.07110 |
| Add B pace | 1.93045 | 2.13482 |
| Add any recent A click (baseline) | 1.88995 | 2.12130 |
| Baseline plus marked opening | 1.85390 | 2.13272 |
| **Baseline plus screened opening** | **1.85202** | **2.13177** |
| Instead use an opening 2 s older | 1.89880 | 2.12680 |
| Instead use a future opening | 1.88884 | 2.12663 |

The gain of +.03793 on May 20 became **−.01046** on May 23. The equal-date
mean +.01373 clears .005, but the second date loses even to the two time
controls and the simple age comparison. The prior pace rule itself costs
.06373 on May 23. Shifting A by −5 or +5 ms leaves gains of +.03751 and
+.03736 on May 20, −.01046 and −.00074 on May 23. Requiring 250 ms
without a marked B click gives +.03881 (81/1,732) and −.01046 (51/1,572).
Clip deletion ranges are +.02014 to +.08771 and −.01814 to +.000015.

Of 50 and 32 sets with both outcomes, 35 and 17 have variation in the
cue, with 60 and 33 positive waits, above the planned ten. In 143a 3,
4.6 s after the previous B start, the rule favors row 17's wait among
11 waits. Rows 5, 15 and 19 restart instead. The correct subset loses
.204 nats. Omitting this file just changes the date's sign.

## Where the evidence comes from

| Tag and clip | B centers | A pairs before / after | Recoveries before / after | Per side | Returns / decisions | Hits / flags | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 140a 2 | 12 | 6 / 3 | 3144 / 2785 | 3696 | 10 / 244 | 6 / 33 | +0.1076 |
| 140a 3 | 5 | 0 / 5 | 677 / 502 | 800 | 3 / 121 | 0 / 11 | -0.1143 |
| 140b 11 | 18 | 9 / 2 | 3345 / 2691 | 3856 | 14 / 327 | 6 / 13 | +0.1243 |
| 140b 12 | 18 | 4 / 0 | 2393 / 2032 | 2784 | 16 / 402 | 4 / 24 | +0.0679 |
| 140b 13 | 11 | 6 / 1 | 1282 / 1107 | 1472 | 9 / 237 | 5 / 14 | +0.1112 |
| 140b 25 | 35 | 8 / 11 | 18086 / 12558 | 20960 | 30 / 508 | 4 / 82 | -0.0484 |
| 143a 2 | 15 | 0 / 0 | 442 / 375 | 480 | 9 / 424 | 0 / 6 | -0.0132 |
| 143a 3 | 19 | 0 / 4 | 1664 / 1252 | 1760 | 15 / 378 | 0 / 11 | -0.0356 |
| 143a 4 | 4 | 1 / 0 | 108 / 52 | 112 | 2 / 120 | 1 / 5 | +0.1438 |
| 143a 5 | 10 | 3 / 0 | 666 / 553 | 752 | 6 / 193 | 1 / 7 | -0.0359 |
| 143a 7 | 26 | 8 / 1 | 8527 / 7438 | 10624 | 19 / 563 | 4 / 53 | +0.0025 |

Only the 27 launch views can score. The other three worksheets (89 rows)
check credits. Exclude 12 launch clips without both roles (275 rows),
[two disputed clips](../current/gap-transfer.md#three-dates-and-one-alternate-view)
(116) and both remaining clips with conflicting wearer credits (40).
The [nine conflicts](level-delay.md) each have equal click counts and
corresponding gaps within 2 ms across recorders. One ambiguous overlap
remains in 140b 25, B rows 52 and 54. That file contributes 20,960 of
33,568 paired placements. Removing it leaves the May 20 forecast gain
at +.08771. Views of one exchange never provide replication.

Of 327 retained rows, 174 are B. One lacks symmetric audio for planting.
102/110 and 41/43 A openings qualify as donors before local exclusions.
The screen passes 104/110 and 40/43 actual openings vs 9 and 7 at 100 ms
earlier. For the marked before/after pairs it passes 32/33 and 19/22,
then 12/12 and 4/5. There are 91 and 39 eligible three-click donors.

There were 82 returns in 1,839 decisions and 51 in 1,678. Flags
preceded 25/82 and 6/51 returns. Of the B waits, 2 and 1 restarted by
1.2 s, 9 and 18 after 8 s, and 6 and 5 were terminal. Include available
bins of the long and terminal waits. Symmetric coverage removes 6 and
18 bins, zero positive. Earlier history can be truncated at file start.
Missing labels cannot establish silence.

**Limits and next test.** A first click can be mistaken for an echo or
a continuation. Loudness can influence the original role labels
([#748](https://github.com/DenisSergeevitch/whales2human/pull/748)).
We lack independently localized callers, movement histories and separate
encounters for transfer. Test newly synchronized tags with known callers
and continuous review. Have reviewers mark blinded insertions mixed with
untouched clips. Measure sensitivity by arrival order before applying a
forecast that also knows the recipient's motion and the group's activity.

Codex designed, implemented and checked the study. A second program read
the originals, mixed full windows and enumerated returning subsets. All
11 clips agree on eligible forecast counts, hits, flags, recoveries and
the primary gain to printed precision. This checks arithmetic on the same
observations. No independent analyst or new recording is claimed.
