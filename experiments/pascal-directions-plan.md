# Does one sonar path predict a change in direction on another?

@vezmenov · 20 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

Two whales searching together may turn or move vertically together.
If one stream of clicks starts arriving from a steeper angle, can
we predict the apparent direction of the next click on the second
stream? A tilting receiver or an echo could create this effect even
with no movement by the whales. Test the **arrival** prediction.
Do not equate arrival angle with a whale's heading, a motion
response, species identification or hearing.

## Independent observations

The [#279 California Current plan](https://github.com/DenisSergeevitch/whales2human/pull/279)
led to a different NOAA archive, [PASCAL 2016](https://doi.org/10.25921/nbme-wn64).
It predates the 2018 files there. Read Keating, Barlow, Griffiths
and Moore's [field report](https://www.boem.gov/sites/default/files/environmental-stewardship/Environmental-Studies/Pacific-Region/Studies/BOEM-2018-025.pdf),
especially sections 2.1, 2.3 and 3.1. The hydrophones are about
10 m apart. Analysts assessed species by file and did not verify
individual sperm whale clicks. Both multipath and distant groups
matter. Unlike [#29](../theories/current/array-pace.md),
[#205](https://github.com/DenisSergeevitch/whales2human/pull/205)
and #279 this test predicts between-channel delays, not intervals.
See also the warnings in [#158](../theories/current/partner-switch.md),
[#195](https://github.com/DenisSergeevitch/whales2human/pull/195),
[#202](https://github.com/DenisSergeevitch/whales2human/pull/202)
and [#241](https://github.com/DenisSergeevitch/whales2human/pull/241).

I have seen the archive listings, deployment descriptions, annotation
schemas and counts by date and station, including first-minute counts,
but no audio or scores. Use only Pm markers in NOAA's
[Adrift compendium](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9)
to select active material. Join by station and filename clock, first
60 seconds half open. Pick the most marked file on each UTC date
with ≥50, ties by highest station then filename. Develop on September
9, 13 and 25 using stations 18, 20 and 27. Exclude all three dates
and stations from testing, then apply the same selection to the
remaining stations. This leaves 18 test files. No replacements.
Build histories from file start. Only issue forecasts in the second
minute with full follow-up. This is exploratory archive selection,
with an untouched waveform check on separate dates.

## Prediction and challenge

- Identify regular paths from past pulses on both channels. Require
  independent waveform agreement at physically possible delays,
  distinct lag bands and no reuse of pressure pulses between paths.
  Exclude a consistent echo copy. Keep both directions when eligible.
  Develop detector and ambiguity rules on the three named pilot files
  only. Commit all numerical rules, tests and failure modes before
  evaluating any further recordings.
- After B has clicked and a more recent A pulse arrives, forecast
  the channel 2 minus channel 1 time delay of B's first return in
  1.5 seconds of the B click. Account for processing lag. Do not
  score if B has already returned. Choose the first eligible A
  once per B interval using only history. Require at least four
  clicks from each path. Print missing and ambiguous returns and
  margins. The matching window must be identical across predictions.
- Compare absolute microsecond error of B's last delay and its
  recent trend with a quarter-step in the direction of the latest
  change in A delay added to B's last delay. Also test the opposite
  direction, a quarter-step on B's own change and within-recording
  shifts of A's changes. Check whether a shared drift accounts for
  any gain and whether an independent source check holds. Include
  an echo or single-source control and a planted two-source example.
- Average within date then across dates with estimates. Require
  at least ten scored returns on each of four test dates on at
  least two stations. Require ≥2 microseconds saved over B's last
  delay, beating trend and controls, positive after each date or
  station omission and a shift tail ≤.05. Adequate support with
  nonpositive saving retires the rule. Otherwise a miss is
  inconclusive. An apparent gain that can be explained by receiver
  motion can at most support a recorder forecast.
- Independently check the joins and key counts or errors. Keep the
  original test, all exclusions, source hashes and a replay outside
  the raw data. Publish no coordinates, tables of original detections
  or audio.

## Pilot inspection before scoring

On the opening 30 seconds, after resampling to 96 kHz and filtering
3.5–24 kHz, I tried interchannel correlations of .50, .65 and .78
with a .05 margin over competitors more than about .2 ms away.
Above .78 in absolute value there were 1,508, 286 and zero candidates
on stations 18, 20 and 27. Moving one channel by 9,611 samples
left 37, 69 and zero. These were preliminary counts with the same
quarter-second block supplying its own noise reference and no path
assignment. The first file had many strong events separated by about
3 ms on the same path. The second showed runs with gaps under .1 s.
Do not treat these as separate regular whale clicks. Use a past-only
noise reference with the stricter screen. Preserve the shifted
channel check. No second-minute forecast examined at this stage.

## First receiver experiment, then stronger ambiguity check

At f8b2ab7 there were 32 scored B returns on 18, none on 20 or
27, and none on shifted channels. Station 18 MAE in microseconds
for last, A quarter step, opposite, B quarter step and median of
the last three B changes was 8.174, 8.689, 8.189, 7.461, 6.171.
There were 1,906 ambiguous links. A pulse fitting two histories
started a new one without terminating either candidate. The
first lag-compatible return could then be attributed to an
unrelated history. This version cannot resolve those links.

Keep detector and predictors. In the revised primary analysis retire
all possible parents at a tie. Use each accepted mark once. Check
the entire active set for subpulses. Require an unambiguous link
back to B on return. Record other possible early returns rather
than jumping to a cleaner match. Add an alternative source check
on histories with consistent lag sign, same polarity across paths,
strong agreement and at least one pair of closely spaced onsets.
An individual making ordinary clicks could still change rhythm.
Test the full procedure on two synthetic trains and again on one
train with a moving reflection. On pilot 20 the file has 343 Pm
marks then none after second 50. For pilot 27 even the whole
file gives just three candidate peaks on the first channel at the
chosen threshold despite 1,936 Pm markers. Keep these files.

## Freeze for the 18 reserved files

The new rule ends every competing history immediately. It admits
more subsequent tracks than leaving old alternatives active. On pilot
18, 235 returns, 78 with the extra check. Last vs A update MAE
8.538 vs 9.534 microseconds. The median of B's own last three
lag changes did much better (5.758). Preserve this secondary
comparison on the reserved files. Neither other pilot supplied a
pair. A single delayed copy in noise passed no pair and two planted
trains yielded 36. Giving two independent trains the same drifting
delays saved over 10 microseconds against Last but lost to B trend.
This is a warning against interpreting any gain over Last alone.

Lock [the program](pascal_directions.py) and the object generations
below before retrieving the remaining audio. Process at 96 kHz,
3.5–24 kHz. Detect energy peaks at 18 times previous block median.
Require cross-channel correlation magnitude ≥.78, agreement ≥.55
on each half, margin .05 against competing lags and 10 times the
second channel reference. Use parabolic refinement
of the absolute peak. Limit integer lag to 662 samples. Test a
9,611-sample channel displacement separately.

Suppress later same-band marks within 20 ms. Link at most 16 samples
from last lag in 1.5 s. Require four clicks with common polarity
and gaps .3 to 1.3 s (largest ≤1.5 times smallest). Require ≥60
samples of lag separation between paths throughout and ≥20 ms
separation between any A and B marks. Reject three cross times
within a 12 ms window at any common shift. Take the first qualifying
A at 50–300 ms after B in the second minute. Forecast at A +20 ms.
Follow the first detected B-band arrival in 1.5 s of B. Count
returns already present by the forecast, competing, sign mismatched
and missing separately. Test the same cases requiring consistent lag
sign, the same polarity and ≥.85 correlation throughout including
the target, plus at least one A/B time gap ≤150 ms in the history.

Compare the latest A quarter-step with Last, its opposite, B's
quarter-step, B's median increment and the median combining B's
three increments with A's earlier two. Use 999 random sets of
nonzero rotations per file, seed 285, plus-one tail. Do not select
winners by the secondary checks. Repeat the key score from row
locators. A same-direction gain without beating trend or in the
presence of unresolved propagation cannot support coordinated turns.

| Station | Object | GCS generation | Bytes | Pilot SHA-256 or reserved GCS MD5 in base64 |
| --- | --- | --- | --- | --- |
| `2` | `1543540773.160821132406.flac` | `1744948114462880` | `29806627` | `M/nNXqRi3/h5l+EXPLao7g==` |
| `11` | `DASBR2_20160901_170400.flac` | `1744914195541031` | `46186110` | `DgX70XJyW8GrVm+AU8x3kA==` |
| `21` | `1677758505.160904200434.flac` | `1744956425673175` | `31270909` | `KRxA3Gv1XUlHHDsBTrNMmg==` |
| `21` | `1677758505.160905105434.flac` | `1744956540727876` | `33325179` | `ItlU5ukN3YUr5kBrpl3e0g==` |
| `12` | `1543540774.160906210146.flac` | `1744922314990857` | `31985683` | `U2l8JfjQDWhXdTfOVfywCw==` |
| `12` | `1543540774.160907025146.flac` | `1744922356408361` | `34559042` | `XtHxKZqIda2MwSwNNEXuwA==` |
| `18` | `DASBR4_20160909_054400.flac` | `1744938404612640` | `48915733` | `1089e364142166e321ca581873b69e1577ae97e03d6d3edba64f205f365c4299` |
| `12` | `1543540774.160910032146.flac` | `1744922998385578` | `31758768` | `k+JGONEBQ1tqCeidxC2UXg==` |
| `11` | `DASBR2_20160911_011600.flac` | `1744917805369322` | `45978204` | `2fkWtbZPGfnTaWJ33qYd2w==` |
| `16` | `1544044581.160912010202.flac` | `1744933549105238` | `36110136` | `7yfpSX0ThrZfZha64/CIzQ==` |
| `20` | `1543540773.160913085711.flac` | `1744952218044664` | `31049247` | `558a32eb6aab681c7d6421e12029bd516b29b0dfb6ca308027d94300fdb3f93a` |
| `16` | `1544044581.160914064202.flac` | `1744934011993211` | `31745750` | `S8NprN4uizGr0JK1K8p8OQ==` |
| `12` | `1543540774.160915182146.flac` | `1744924184738559` | `26855095` | `XWT9INjZYTx18wTaA9x7sQ==` |
| `12` | `1543540774.160917063146.flac` | `1744924503426906` | `34298248` | `RR5RjRnD3ekVVqGs5CNyWg==` |
| `16` | `1544044581.160919053202.flac` | `1744935058458368` | `30737045` | `baTSOQuymH+fklkpl25vhw==` |
| `22` | `1678532634.160923203441.flac` | `1744965282305224` | `37049574` | `lDtO4sQaAc2eaduZkfVHYQ==` |
| `28` | `1544044581.160924235833.flac` | `1744986592111580` | `33030433` | `gp7MJprNiWD6H34PpRtIQA==` |
| `27` | `1677738025.160925002350.flac` | `1744984518144942` | `32562891` | `f2879ed665193f7981c8677e4a97a5e1e372429e2e6e81f2fd683fa3a34724aa` |
| `25` | `1544081436.160926032741.flac` | `1744979099690216` | `32158204` | `aa2PtHGYBoXlqIaV5wDOAg==` |
| `25` | `1544081436.160927061742.flac` | `1744980264773073` | `27219295` | `ILkbGkQg+Fn97LEdobAY+A==` |
| `28` | `1544044581.160928033437.flac` | `1744989846514296` | `30540746` | `8noBrQNZwBFNLGdaggmTyg==` |

## After the single reserved pass

Three of 18 dates, 182 scored, .106 microseconds worse. The
81-case check saved .056 but lost to B history and shifts. Under
the support rule the result is inconclusive. Keep that verdict.
Check the absolute time join independently on all 21 excerpts.
On the three contributing test dates measure whether the initial
minute's Pm annotations lie within 3 ms of a first-channel energy
peak, against displacements of ±0.25 and ±0.50 seconds. Use the
middle 58 seconds to avoid crossing file edges. This checks only
the literal filename clock. For every scored pulse compare the
lag with a separate native-rate zero-phase 6–24 kHz waveform
search, whole physical lag range, 1 ms template and ±25 microseconds
tolerance, then rescore cases passing throughout. These retrospective
checks cannot add a date or establish species or hearing.

## Literal clock failed as an event identifier

The three first-minute joins put 12/83, 25/146 and 51/265 markers
on peaks. The second is below every displaced comparison, so the
filename clock alone cannot credit individual returns. At native
rate 494 of 506 distinct pulses agreed within 25 microseconds.
Removing the 14 affected forecasts changed the sign but saved
only .063 microseconds. The three-date limit remains.

As a clock diagnostic only, fit one offset per contributing file
on Pm times from second 1 through just before 59. Try ±500 ms in
0.5 ms steps, maximizing first-channel peak matches within 3 ms.
Break ties by smallest absolute displacement then earlier offset.
Carry it unchanged to seconds 61 through just before 117. Compare
zero and shifts ±.25 and ±.50 s relative to this fitted offset.
Also compare to actual B return times on the three scored files
using the same tolerance and decoys. Count distinct hits rather
than assigning identities. No selection or change to the forecast.

## Attribution check after the clock fit

Fitted offsets of +7.5, +9.5 and +7.5 ms put 405/415 second-minute
Pm marks on an energy peak vs 88 with zero offset. On the third
file the earlier −.25 s first-minute control changed by one (44
then 45) after changing the arithmetic from direct differences to
search insertion at the tolerance boundary. Check using integers.
Only 105/182 distinct returns had a Pm time within 3 ms after
correction. As a retrospective challenge require both the last
A cue and the B return to have a corrected match. Then require
every mark in the two histories as well. Count the same checks
at the four decoy shifts. Do not assign a species from the match.
