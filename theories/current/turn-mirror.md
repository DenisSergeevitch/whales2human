# Seven of 31 stereo pairs needed clicks after the forecast

T-1474 · [#3717](https://github.com/DenisSergeevitch/whales2human/pull/3717)
· 27 December 2026 · @ormeilu with Codex · [plan](../../experiments/turn-mirror/plan.md)
· [replay](../../experiments/README.md#which-side-at-issue)
· [movement guide](listener-summary.md)

**Can an incoming coda tell us which way a whale already turning will turn
next?** Still open. On the only stereo tag in [#1474](signed-bearing-overlap.md),
the two series could be separated by the original deadline in **24 of
31** selected overlaps. And which side a delay means depends on how the tag
sat and which microphone was on the right. Two installations that fit the
earlier wearer calls equally well give opposite signs on every shared
forecast in the test below.

## What was available one second after the incoming start?

I rebuilt the original 31 cases, including the original posture, follow-up
screen and full-recording calibration. The [parent calculation](../../experiments/signed_bearing_overlap.py)
compares the incoming series A through one second with the **full** series
marked as the wearer B. Its separation rule needs three good clicks from
each and a difference of more than 4 µs between median stereo delays.
Here are all changes when both waveforms and competing marks end at the
deadline. The last column needs only the starts and first two gaps of B.

| A and B lines in [S19A](../../SOURCES.md#s19a-retagged-deployment) | Usable B clicks by issue | Third B mark after issue, ms |
| --- | ---: | ---: |
| 16, 17 | 2 | 52.600 |
| 25, 26 | 1 | 525.917 |
| 27, 28 | 1 | 458.617 |
| 29, 30 | 1 | 514.142 |
| 97, 98 | 1 | 633.200 |
| 99, 100 | 2 | 194.350 |
| 110, 111 | 2 | 160.641 |

These seven failures precede any choice of correlation algorithm. On five
**other** lines (92, 122, 125, 126, 129), the incoming delay after offset
removal exceeds the fitted maximum path difference even allowing another
1.5 µs as in [#2480](../failed/contact-direction.md). A competing peak,
clock bias or wrong geometry could do this. That leaves at most 19/31
under both checks, still conditional on marks, roles and calibration.
Line 129 also has a [missing click](ending-sound.md). The earlier negative
score stands as a retrospective comparison. Its full selection cannot be
made at the stated time from those prefixes.

## Can the wearer calibrate left and right?

The original fit estimates two unknowns, offset and signed travel time
across the microphones. It regresses wearer delay on the forward axis's
projection onto tag y. I recovered −0.987 and +18.498 µs on six recording
blocks. The changing projection comes from the published posture.

Under the [fixed-axis reconstruction](../../discoveries/drifting-posture.md)
the first two dives share one axis through second 7323. Restrict starts
to that interval and all six blocks still qualify. Their median delays
run from −7.812 to +8.333 µs (span 16.146), yet every forward projection
is −0.11586. The two regression columns have rank **one**. A fixed
projection cannot separate offset from spacing or identify channel order.
This is a sensitivity to the frame assumption. Neither the pressure fit
nor those delay changes establish how much the tag actually slid. The
reconstruction uses both dives, so it only enters this audit.

## A separate test with only earlier calibration data

Estimate a swimming axis from acceleration and pressure in seconds
500–3300 of the first dive (ascent R² 0.962). Hold it fixed. For each
later start use the latest five measurable wearer prefixes ending before
A to estimate a local offset. If their median is m and the lateral
projection is nᵧ, any assumed signed baseline b fits offset m − b nᵧ
with identical residuals on those five calls. We tried both signs at
20 µs and checked 17 and 25 µs. This allows offset to vary between
forecasts. Independent channel calibration could rule out some of these
scenarios.

This time we allow separate and overlapping starts. Freeze the prediction
at the 10 Hz tick one second after rounding A's onset down. Compare the
sign over the next five seconds with the side allowed by the stereo cone,
its angular mirror and B's own last second of turning before onset and at
issue. Require at least 1° of turning in the pre-onset second. Use
[one common stereo window](../../experiments/contact-direction/signal_side.py)
per click. Independent channel alignment as in the
[#3710 replica test](https://github.com/DenisSergeevitch/whales2human/pull/3710)
could shift away the lag we need.

| Assumed b, µs | Scored | Side correct | Mirror | Prior | At issue | Side agrees with prior | Side at 10 s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| +20 | 8 | 2 | 6 | 5 | 6 | 1 | 5 |
| −20 | 4 | 4 | 0 | 3 | 3 | 3 | 3 |
| +17 | 6 | 1 | 5 | 4 | 5 | 1 | 3 |
| −17 | 8 | 6 | 2 | 5 | 6 | 7 | 3 |
| +25 | 6 | 1 | 5 | 4 | 5 | 1 | 3 |
| −25 | 4 | 4 | 0 | 3 | 2 | 3 | 3 |

The **4/4** at −20 predicts right every time. Always picking right
ties it. Three were already turning right. At ten seconds, history at
issue wins 4 to 3. On the four shared opportunities, +20 gets 0/4,
−20 gets 4/4. The installations also disagree on all six shared at
17 and all three at 25. Changing the assumed sign can change eligibility
as well as direction. No winner survives the planned comparisons.

| Line | Side at +20 | Prior turn, ° | Turn at issue, ° | Next 5 s, ° | Next 10 s, ° |
| ---: | :---: | ---: | ---: | ---: | ---: |
| 94 | L | +4.24 | +1.80 | +18.97 | +27.06 |
| 96 | L | +5.44 | +3.80 | +7.56 | +11.54 |
| 97 | L | +1.14 | +0.59 | +4.02 | +10.14 |
| 110 | L | +4.78 | +1.66 | +0.06 | −13.49 |
| 125 | R | −3.12 | −0.71 | −4.96 | +2.18 |
| 126 | R | −2.10 | −1.74 | +5.86 | +9.77 |
| 217 | L | −1.98 | −0.94 | +4.58 | −0.06 |
| 219 | L | +4.09 | −1.35 | −4.64 | −10.19 |

Right is positive. Rows 94, 96, 97 and 217 also qualify at −20.
The first six come from REC 3872. Without that block +20 scores 1/2
versus 1/2 at issue. Without 7223 it scores 1/6 versus 5/6. Line 219
was already going left by issue. The 0.06° on 110 counts by plan but
is precarious. As a descriptive cross-check, of the eight only 94
is in the original 31 and clears both audit checks above. The new
screen compares with past wearer calls, so it cannot certify a concurrent
second source.

**Denominators.** Of 218 linked crops, 103/108 wearer and 95/110 other
prefixes yield a lag. For +20 the time and incomplete-mark screen drops
39/110, insufficient marks 3, insufficient clean clicks 4, unstable lag
4, geometry 38, orientation 12 and too little prior turn 2. At −20 the
last three counts are 37, 18 and 1. No missing follow-up on issued cases.
Moving the motion clock −0.5 or +0.5 s gives 1/5 or 3/9 for +20 versus
3/5 or 5/9 at issue. Following tag x instead gives 3/7 versus 4/7.

**Timing.** Following [#3706](https://github.com/DenisSergeevitch/whales2human/pull/3706),
the five-sample trailing heading filter never flags a turn prematurely
on 246 ideal ramps or on the flat control. It detects 2, 5 and 10°/s
after 0.7, 0.4 and 0.3 s respectively, in both directions. A recent
turn can therefore be missed. Replacing later motion and withholding
later prefix estimates left all 8 and 4 decisions unchanged.

## Limits and next test

One reused day, sw061b, 2 March 2015. The same Dominica Sperm Whale
Project observations appear in Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 and Paradise et al. [S07](../../SOURCES.md#s07-wham-clips) a2e5d6d
(both CC BY 4.0), with Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
aab40e2 annotations (dataset terms unclear, link only). Keep S01 and
every other view together. Deleting the day leaves zero observations.
Intervals overlap and a shared dive can drive both animals. Even perfect
agreement gives one date sign. No biological effect size is excluded.

Crops and retrospective labels can miss masked clicks or mix voices.
The clock shifts are stress tests. Direct arrival at the tag, hearing
by B and source identity remain uncertain. Pressure gives a plausible
axis. A change of head or tag orientation can occur without a change
in travel direction. On new dates obtain synchronized tracks of both
animals, surveyed channel order and delays, and continuous audio.
Require both trains at issue, then test whether the **velocity** turn
reverses with source side at comparable depth, spacing and prior motion.
