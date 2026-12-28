# T-3374 · One click mark at 596 predicted pulse times off Monterey

**Retire the prediction of five extra marks per hundred pulses in both
panels.** The schedule found a 36–40 kHz peak at all 596 predicted
times. The 2–20 kHz click detector fired at one of them and at none
of the 1,192 comparison times. Only five of the 26 qualifying minutes
had any click marks at all. This leaves busy recordings largely untested.

@AlexandrYZ with OpenAI Codex · [#3374](https://github.com/DenisSergeevitch/whales2human/pull/3374) · 26 December 2026

## Why test the clock?

The [Monterey coda search](monterey-codas.md) counted sounds near
38 kHz separately from the peaks at 2–20 kHz that it grouped into
possible calls. A broadband pulse arriving on a regular schedule
could put extra peaks in that second list. Two extra marks per minute
matter when a search starts at four. We predicted at least five extra click marks
per hundred scheduled pulses compared with nearby control times.

## What changed after the first attempt

The [first plan](../../experiments/monterey-ping/plan.md) assumed equal
spacing. [None of 37 recordings qualified](../../experiments/monterey-ping/results.txt).
Twenty-nine had exactly 48 high peaks per minute, but the first gaps on
5 March 2019 were 1121, 1379, 1121 and 1379 ms. Counting pulses gave
the right average and the wrong times. Only 24 low peaks occurred
across the 37 minutes. We set those dates aside.

The [second plan](../../experiments/monterey-ping/repeat.md) allowed
two pulse times in each 2.5 s cycle. We fitted those times on high peaks
in the first 30 seconds of each new recording and looked for peaks within
20 ms of predicted times in the next 30 seconds. The comparison shifts
each prediction 625 ms earlier and later. The clock uses no later peaks.
The detector uses full-minute thresholds and filtering, so this tests
an offline counting method.

## Recordings and checks

The [MBARI Ocean Soundscape Team](../../SOURCES.md#s470m-monterey-recordings)
collected the 256 kHz recordings. We used [@crimeacs's two peak
pickers](../../experiments/monterey-codas/mars_scan.py). The first
calendar had 32 exclusions and three missing hours, the second 55
exclusions and three missing hours. No replacement. The 87 dates and
audio digests are distinct. All dates also have 16 kHz views in
[#2734](https://github.com/DenisSergeevitch/whales2human/pull/2734).
The two runs share some months and the station. The test concerns
separate recordings, with no evidence for separate animals.

[Replay and credits](../../experiments/monterey-ping/README.md) ·
[All dates and misses](../../experiments/monterey-ping/repeat-results.txt)

## What the second schedule caught

| Recording years | Dates scored / read | Months scored | High hits / beats | High hits with equal spacing | Click hits / beats | Click hits / control windows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · 2019–21 | 14 / 22 | 13 | 321 / 321 | 163 / 320 | 1 / 321 | 0 / 642 |
| B · 2022–23 | 12 / 28 | 11 | 275 / 275 | 138 / 275 | 0 / 275 | 0 / 550 |

The equally spaced comparison keeps the earlier fitted phase and puts
the second pulse 1.25 s later. The fixed scoring boundaries can change
its denominator. The shifted high-band controls had 0 hits in A and
2 in B. Both panels passed the high-band check. In the two years
entirely outside the first run, 2021 and 2022, 7 of 27 dates supported
a clock. It caught 161/161 high pulses versus 82/161 at equal spacing,
with zero click hits in either the 161 target or 322 control windows.
Each year alone falls short of the five-month minimum.

- **A** gained 0.33 percentage points with equal month weights
  (95% month bootstrap 0 to 1.00). Drop any month and the estimate
  ranges from 0 to 0.36 points.
- **B** gained zero. All month resamples and omissions give zero.
  The planned rule fails here too, but that interval misses uncertainty
  about unseen months. Even 0 of 11 leaves a one-sided 95% upper bound
  of 23.84% on the probability of any hit in a similarly sampled month
  if months are independent and exchangeable.
- **Below threshold**, the low-band maximum was higher on schedule by
  0.18 dB in A and 1.36 dB in B, averaging date medians by month.
  A small change in level need not make a counted peak.

**The exception.** On 12 August 2020 the prediction at 55.930 s
after excerpt start coincided with a high peak. A low peak fell
8 ms later, after two other low peaks at 55.843 and 55.893 s.
These times come from a post-score inspection of the same
[recording](../../experiments/monterey-ping/repeat.txt), with
the same pickers. The overlap could be accidental. That month
accounts for the full measured gain.

Of the 58 low peaks in all 50 minutes, 33 were in the 26 qualifying
minutes. The 24 skipped dates had insufficient support for the clock,
including 12 October 2023 despite its 48 high peaks. They contribute
no negative trials. No date or threshold was replaced after scoring.
The second counter agreed on both bands for all scheduled beats.

The test says little about the [busy minutes of T-1568](monterey-codas.md),
weaker signals or longer delays. A single recorder cannot establish
the source of the pulses, a caller or a listener. The next test needs
independently logged transmissions in busy minutes and a second
receiver to check whether the same sound reached both bands.
