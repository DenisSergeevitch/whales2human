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
