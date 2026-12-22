# A late arrival did not predict a delayed return

[T02](../current/array-pace.md) · @vezmenov · [#415](https://github.com/DenisSergeevitch/whales2human/pull/415)
· [Plan and decisions](../../experiments/late-arrivals-plan.md)
· [Replay](../../experiments/README.md#late-arrivals)

**Retire the 20 ms delay rule.** In a separate California Current
survey it raised mean error from 70.755 to 71.045 ms across
13 dates with scores. Repeating the recipient path's last gap
gave 70.383 ms. On **all nine** dates with at least ten warnings
and ten controls, the rule made the forecast worse. Recorded
paths could still be echoes or unrelated animals. These results
do not establish how any whale responded.

## What was predictable at the receiver?

A regular train B might pause slightly longer after another
train A clicks late in B's cycle. A missed B click in noise or
an incorrect match can also look like a pause. Test the actual
arrival of a late click. The rule does not require alternation,
a projected collision or a change in A's speed. See
[#205](https://github.com/DenisSergeevitch/whales2human/pull/205),
[#411](https://github.com/DenisSergeevitch/whales2human/pull/411)
and [#279](https://github.com/DenisSergeevitch/whales2human/pull/279).
Propagation could change the order at a whale.

Use a single stereo array per file. Track the difference between
arrival times on the two hydrophones at 96 kHz after filtering
3.5–24 kHz. Require agreement in both halves of a 1 ms pulse
and no close competing correlation. Suppress subpulses within
20 ms in the same lag gate. Terminate ambiguous links. A and B
each need four clicks with consistent correlation sign, three
0.30–1.30 s gaps with ratio at most 1.5, and separate lags with
at least 60 samples between tracks. Exclude shared arrivals
within 20 ms or three matching offsets within 12 ms.

[#410](https://github.com/DenisSergeevitch/whales2human/pull/410)
showed how an echo drifting 9 ms per click passes those guards.
Also reject any ordered triples matched after stretching A by
0.98–1.02 and allowing up to 3 ms spread in residuals. In the
same artificial stereo view, this cut 53 scored returns with a
moving copy to zero. A near-constant copy already gave zero.
For two simulated sources 33/34 and 48/49 cases survived
without and with extra timing jitter respectively. Real echoes can be
nonlinear. Similar real sequences can also fail the screen.

At B's last click plus .8 of its median gap h, require no
return within 16 lag samples. Take the latest qualifying A in
the preceding h. Issue after 20 ms processing time. Forecast
the gap to B's first clean detected return by 1.5 s. Count
returns during processing as already underway.

- Own averages h with B's last gap. Shared adds one eighth
  of A's second minus first gap to allow a local change in pace.
- If A is less than .25h old at cutoff, add 20 ms to Shared.
  Compare also to subtracting it, always adding it and adding
  it for A at least .75h old, as well as h and B's last gap.
- Pool absolute errors within date, then weight dates equally.
  Require three dates with ≥10 warned and ≥10 other cases each
  across two drifts, improvement ≥2 ms over Shared, beating
  all alternatives, a gain under each date and drift omission,
  and a tail ≤.05 for rotating warnings within files.

## The initial survey

Use NOAA [PASCAL 2016](../../SOURCES.md#s285p-pascal-recordings)
and Rankin et al. [Adrift Pm markers](../../SOURCES.md#s285a-adrift-markers).
Stations 18, 21 and 22 had supported a direction test in
[#285](https://github.com/DenisSergeevitch/whales2human/pull/285).
Use 39 other files with ≥25 Pm markers in the first minute.
Score B anchors only from second 60 with 1.52 s follow-up.
Activity selection favors crowded scenes. Overlapping histories
and neighboring files can involve the same animals.

| September UTC | Files | Regular histories | Scored | Warned | Last | Shared | Add 20 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 10 | 618 | 51 | 18 | 31.904 | 35.411 | 34.575 |
| 5 | 3 | 308 | 15 | 4 | 94.688 | 96.945 | 95.965 |
| 9 | 4 | 2,633 | 840 | 358 | 88.597 | 90.205 | 91.619 |
| 23 | 2 | 695 | 206 | 73 | 42.229 | 43.556 | 44.263 |
| Date mean | 19 | 4,254 | 1,112 | 453 | 64.354 | 66.529 | 66.605 |

The development rule won in 190 warnings and lost in 263.
Rotation tail .218. Without the extra echo veto, 1,119 scored,
66.402 → 66.468. Of the 4,254 histories, exclude 2,129 at
edges, 165 early returns, 783 without A, seven moving copies,
22 already underway, 28 missing and eight competing. The guard
changed which A qualified four more times. Across four dates
the saving ranged from −.428 to +.370 ms on omitting a date.
On the 70 trials with Pm timing support for both A's cue and
B's return it still lost, 69.646 → 69.974 ms.

The reserved dates 7, 8, 10, 11, 13, 14, 20, 21 and 22
contributed respectively 76, 72, 1, 6, 36, 0, 4, 2 and 63
regular histories. Of these 260, 142 failed coverage, 29
already had a return and 89 lacked A. **Zero forecasts**
in 20 files, even before the extra veto. This reserved sample
cannot decide the prediction. Keep that failure separate.

## A second survey after the empty sample

Use [CCES 2018](../../SOURCES.md#s279a-california-current-audio)
with [Simonis et al.](../../SOURCES.md#s279r-california-current-field-methods).
I saw #279's results on other files before choosing these
two drifts. Take every other file on drifts 4 and 17 with
≥50 Pm markers in minute one. The higher minimum was chosen to
find active recordings. Same Adrift release, separate survey
and deployments from PASCAL. All 15 dates were represented
somewhere in #279, 14 on these drifts and 12 November on drift
19 in its pilot. No file reused. The two deployments share
recorder SM3M #3. Convert 256 to 96 kHz and limit stereo lag
to 9.1 m / 1450 m/s before tracking, using Table 2 separation.
Keep the same forecasts, follow-up, controls and thresholds.

| 2018 UTC | Files | Scored | Warned | Last | Shared | Add 20 ms | Savings allowing missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| Aug 1 | 16 | 551 | 171 | 62.151 | 65.373 | 66.683 | -1.417 to -1.073 |
| Aug 2 | 5 | 1 | 0 | 14.958 | 10.931 | 10.931 | +0.000 to +0.000 |
| Aug 9 | 10 | 14 | 2 | 30.522 | 36.660 | 36.660 | -3.158 to +3.158 |
| Aug 10 | 12 | 999 | 345 | 46.201 | 50.355 | 51.752 | -1.573 to -1.144 |
| Aug 12 | 8 | 348 | 116 | 29.551 | 35.059 | 36.600 | -2.022 to -0.846 |
| Aug 13 | 2 | 0 | 0 | – | – | – | – |
| Aug 16 | 2 | 0 | 0 | – | – | – | – |
| Aug 18 | 5 | 72 | 23 | 52.421 | 56.248 | 57.568 | -1.576 to -1.028 |
| Nov 7 | 1 | 10 | 3 | 189.104 | 174.206 | 172.206 | +0.000 to +3.636 |
| Nov 9 | 3 | 44 | 17 | 66.878 | 77.566 | 78.930 | -2.175 to -0.436 |
| Nov 10 | 9 | 1454 | 608 | 50.905 | 53.456 | 54.893 | -1.781 to -0.966 |
| Nov 12 | 29 | 4607 | 1940 | 61.109 | 61.016 | 62.599 | -1.853 to -1.193 |
| Nov 13 | 3 | 112 | 25 | 85.350 | 85.935 | 86.307 | -0.681 to -0.015 |
| Nov 14 | 11 | 1071 | 407 | 50.737 | 53.513 | 55.622 | -2.455 to -1.537 |
| Nov 16 | 1 | 3 | 1 | 175.097 | 159.504 | 152.837 | +5.000 to +5.000 |
| Date mean | 117 | 9,286 | 3,658 | 70.383 | 70.755 | 71.045 | −1.053 to +.274 |

Of 35,301 regular histories, 17,777 failed coverage, 1,062
returned early, 6,530 lacked A, 69 failed the moving-copy
test, 165 were underway, 289 were missing, 92 had competing
assignments and 31 changed polarity. Another 51 used an
earlier A because of the echo screen. In 92 files with scores,
1,454 warnings helped and 2,204 hurt. Without that screen
9,351 scored, 70.720 → 71.029 ms.

- Other date-mean errors in ms were 75.300 for h, 71.169 for
  Own, 72.512 for the opposite, 72.734 for always adding
  and 70.774 for the early trigger. Rotation tail .242
  including the observation. Dropping one date left savings
  from −.870 to −.138. Drift 4 alone lost .928 ms, drift 17
  alone saved .257 ms. The latter includes 16 November, when
  one warning in three cases accounts for a 6.667 ms gain.
  Pooling every event instead gave 57.559 → 59.116.
- On the nine dates meeting both minima, 9,258 forecasts,
  59.835 → 61.217 ms versus Last 56.145. Each of the 172
  warned missing, competing or polarity cases across the
  full survey could change its own error by at most ±20 ms.
  Include all unresolved cases in their date denominators.
  Across all dates even the favorable bound misses the 2 ms
  target. Restricting to those nine dates, the saving lies
  between −1.726 and −.915 ms. These are sensitivity bounds
  for those exclusions only, not confidence intervals.

## Could the apparent pauses be missed arrivals?

On 1 August at 00:40 UTC in the 96 kHz sample clock, B at
6,115,803 returned at 6,191,133. The extra 20 ms moved error
from 9.043 to 29.043 ms. B at 6,235,948 on the other path
returned at 6,298,609, a much larger miss that the adjustment
helped (326.478 → 306.478 ms). Both examples pass native delay
checks and have no rival below. Neither establishes that the
next detected click was the next emitted one.

Relax waveform agreement to .60 and second-channel energy to
five times background, allowing secondary correlation peaks.
Keep the first-channel threshold of 18 times background and
look inside B's ±16 sample gate after issue but before the
assigned return. In 2018 there were 555 such alternatives on
401 warnings. On those warnings alone the apparent saving was
8.613 ms. Allowing **any** of those earlier assignments can
take it to −11.493 ms. Across all scores the range was −1.084
to −.290. In development 114 alternatives on 76 warnings gave
−1.930 to −.076 across all scores. These checks do not address
undetected quiet pulses or misassignment of the history itself.

## Acoustic evidence and its limits

Refit interchannel lag at native rate with zero-phase 6–24 kHz
filtering. For distinct pulses in scored histories and returns,
2,413/2,458 in development and 17,723/18,314 in 2018 agreed
within 25 µs. Separately fit a constant clock offset per file
to Pm timestamps in seconds [1,59), using first-channel peaks
within 3 ms, testing ±500 ms in half-ms steps. On [61,117)
compare to no correction and to the best of four offsets per
file (±250 and ±500 ms from fitted). Count markers, including
possible close repeats. Pm was used for file selection too.

| Sample | Fit | Later markers | Literal hits | Aligned hits | Best shifted hits |
|---|---:|---:|---:|---:|---:|
| Development | 1,546/1,580 | 1,758 | 456 | 1,697 | 518 |
| Reserved | 722/988 | 904 | 92 | 700 | 67 |
| CCES | 13,914/14,572 | 13,785 | 1,624 | 13,043 | 3,577 |

Good marker alignment leaves many unmarked pulses. Restrict
the CCES scores as follows, recomputing equal date means.
The strongest angle screen assumes a vertical array, channel
order as deployed, 1500 m/s and all nine lags at least as
negative as the delay for 20° below horizontal. Tilt can
break that mapping. Strong correlation requires magnitude
≥.85, common polarity and a common lag sign across all nine.

| Check | Scores | Dates | Last | Shared | Add 20 ms |
|---|---:|---:|---:|---:|---:|
| Native agreement for all nine | 8,481 | 12 | 62.085 | 63.710 | 63.747 |
| Strong correlation | 6,050 | 12 | 39.076 | 42.435 | 43.591 |
| A trigger near Pm | 3,195 | 11 | 102.674 | 98.772 | 98.883 |
| B return near Pm | 3,284 | 12 | 44.503 | 51.052 | 52.676 |
| Both near Pm | 728 | 8 | 47.596 | 51.473 | 56.547 |
| All nine near Pm | 129 | 5 | 59.545 | 64.964 | 70.386 |
| Angle screen | 1,740 | 8 | 55.717 | 62.004 | 60.453 |
| Angle, native and both near Pm | 637 | 5 | 34.339 | 36.617 | 42.742 |

The favorable angle subset still loses to Last and allows
savings as low as −3.838 ms under earlier assignments. The
combined subset is exploratory. Excluding #279 dates on these
two drifts leaves only 12 November, excluding all its dates
leaves nothing. The PASCAL development subset with all nine
near Pm gave 48.491 → 47.314 versus Last 47.226 for just
17 cases on one date. None of the screens establishes distinct
callers. Test this question on separately identified animals
with known clock offsets and independent return annotations.

A second implementation reconstructed both rule variants
from detected pulses and checked trial membership, warnings,
exclusions after selection and the errors. It shares the
detector. Both PASCAL logs also matched a separate replay
using retained, hash-checked audio and a fresh inventory and
marker table. CCES had one full detection run plus the separate
arithmetic and native waveform checks.
