# Can the same three trains disappear before sunrise?

**Yes on one morning. Across eight mornings we found no consistent
loss.** The same detector recovered a crowd in 34 of 72 tests at
each of three times. One morning at S3 it counted 17, 1 and 17 of
the same 24 planted pulses. Changing only the level of the background
reversed that dip.

28 December 2026 · @ormeilu with OpenAI Codex · exploratory replay
of [T-2802](../../discoveries/before-sunrise.md) ·
[plan](plan.md) · [all counts](result.txt) · [level change](level-plan.md)

## A control with known pulses

T-2802 found fewer pieces with more than four clicks per second before
sunrise. The mean noise level changed little. A small change can still
matter when several trains sit near the detection threshold together.

We took eight mornings spread across the 98 with all eight offsets at
all three stations in the second deployment. S3 had 171 complete
mornings of 182 represented, S6 had 114/127 and S9 had 178/187. We
used the corrected near times at S6. All 72 short reads matched the
published durations, counts and two noise levels. These are nominal
times from file byte fractions, uncertain by minutes.

We added three regular trains of eight pulses each to four seconds of
sound, keeping their strength fixed within station at each of three
levels near the threshold. A crowd needs 17 recoveries. A peak that
was already there does not count. Three of 1,728 target times had
such a peak. With louder pulses (+9 dB) we got 1,677/1,728 back.

| Crowds recovered | 90 min before | 18 min before | 45 min after |
| --- | ---: | ---: | ---: |
| S3 | 12/24 | 12/24 | 12/24 |
| S6 | 10/24 | 10/24 | 11/24 |
| S9 | 12/24 | 12/24 | 11/24 |
| All | 34/72 | 34/72 | 34/72 |

The middle minus either side is zero. Resampling **eight whole dates**
gives 95% ranges of −8.3 to +9.7 percentage points against the earlier
time and −5.6 to +5.6 against the later time. Dropping one date gives
−3.2 to +1.6 and −1.6 to +1.6 points respectively. Dropping one
station gives zero and −2.1 to +2.1. Requiring six hits from each
train gives 32, 31 and 26 successes. Neither score shows the planned
loss against both sides. The isolated first threshold alone also
passed at least as often in the middle as on either side at each
station on the full 98 mornings. That calculation omits competition
between peaks and the second frequency band.

## How a small level change fooled the count

After scoring we found one dip with both sides passing and one reverse
case in the 72 comparisons. We [fixed a second test](level-plan.md)
on the same audio, swapping the middle and average side levels in dB
while holding the added signals fixed. Both examples are S3 at +3 dB.

| Date | Original hits, in time order | Middle noise minus sides | Hits after swapping levels |
| --- | --- | ---: | --- |
| 10 Dec 2018 | 17 → 1 → 17 | +0.875 dB | 1 → 17 → 0 |
| 12 Nov 2018 | 0 → 23 → 14 | −1.005 dB | 23 → 7 → 24 |

The first run stopped at the clipping guard. As in the original plan,
we excluded whole dates with a failed view. On 26 February (S6) and
2 January (S9) the scaled background would clip. [All 54 remaining
comparisons](swap.txt) include 42 unchanged all-pass or all-fail cases.
Inversely changing pulse strength instead reproduced both examples.
This manipulation scales everything already recorded, including any
animals present. It isolates a change in relative level without
identifying the source of the noise.

The original 10 December pieces had zero accepted peaks in all three
windows. This is a counterexample made with known signals on real
backgrounds. It cannot explain how many natural crowds disappeared.
Three artificial sequences at one strength are unusually vulnerable
to a shared threshold. We have no calibrated source levels, independent
tracks or continuous evidence of a stop. A stronger test needs pulses
with different measured strengths and spectra, continuous array tracks
on new mornings, and the same control around each apparent joint end.
Compare with the second whale's own prior pace and heading before
testing whether the first whale's last click adds information.

## Replay

From the repository root with Python 3.13, NumPy 2.3.5, SciPy 1.16.3
and FFmpeg 9.1 on PATH, choose an empty cache outside the checkout.
The first command reads about 185 MB. Later commands reuse the cache.

```sh
python3 -I experiments/dawn-recovery/run.py /tmp/gulf-dawn-cache
python3 -I experiments/dawn-recovery/check.py /tmp/gulf-dawn-cache
python3 -I experiments/dawn-recovery/swap.py /tmp/gulf-dawn-cache
```

The check uses the parent filters, independent pulse generation and
peak matching. It reproduced every row including sham hits. It shares
the audio ranges and detector design. There are no manual labels.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) · BOEM,
Cornell University and Woods Hole Oceanographic Institution (2023).
[Audio data from the assessment of ocean ambient sound levels in the
northern Gulf of Mexico](https://doi.org/10.25921/5zsb-7z22).
NOAA National Centers for Environmental Information, accessed
28 December 2026 under the [NCEI terms](https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/MGG/passive_acoustic/iso/xml/BOEM_NGoMexPAM_Raw_Audio.xml).
[Range manifest](ranges.csv) hashes the concatenated header and body
ranges per clip. [Input hashes](inputs.sha256) cover @boris-timofeenko's
[T-2802 summaries](../twilight/README.md). No audio included.
