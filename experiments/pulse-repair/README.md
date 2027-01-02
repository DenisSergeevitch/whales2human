# The same five half intervals get a different weight after row repair

T-5018 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The original 5.6% reproduces. The transfer test fails.** Three large
disagreements in the repaired rows lack a reading. Reweighting the old
decisions gives 6.1%, with **no new half interval observed**. Keep the
5.6% in [Same clicks, different pulse measurements](../../discoveries/pulse-views.md)
tied to the original rows and the first microphone. Use the new case
locators below to finish a future blinded audit.

We remeasured the [S07 stereo recordings](../../SOURCES.md#s07-wham-clips)
of sw061b, March 2, 2015. [T-748](../../theories/current/audio-ipi.md)
compared the interval between pulses in a click (IPI) from the waveform
with the median of the IPIs in [S19A](../../SOURCES.md#s19a-retagged-deployment).
We tested the effect of [T-4592's proposed repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592).
The target is a **view** labelled `Focal = 0` with both measurements,
including low-confidence audio. [Caller labels](../../theories/current/caller-label-summary.md)
are uncertain. Neither sensor identifies the source here. Reuse of one
encounter gives no test of other dates, the disputed paired tags, a
recipient, hearing or a response.

[Instructions and credits](sources.md) · [Results](result.txt) ·
[Original scorer check](check.txt) · [Channel check](channel.txt)

## What reproduced

We kept [the original plan](plan.md) and
[implementation notes](implementation.md). Of 219 files, 218 match
the expected order and duration to two samples. Clip 1390 has no match.
The stricter duration and click check retains 177. Its first sample
gives 4 table errors in 4 decisions from 6 large disagreements sampled
out of 25, hence 25/79 × 4/4 = 31.6%. T-748 then read every remaining
large disagreement on the broader join.

For each paired view, take the absolute difference of the two estimates.
Treat up to 0.10 ms as correct, above 0.10 through 0.25 as small and
above 0.25 as large. A judgment is a point or range read from a coded
waveform plot. Round each estimate to four decimals in ms. Allow the
larger of 0.08 ms and 3% around a point, or extend a range by 0.03 ms
at either end. A wrong table value from 0.44 to 0.56 times the midpoint
is a half. Weight each disagreement stratum's error fraction among
decisions by its share of the paired views. Ambiguous and absent
judgments contribute no decision.

| Channel one | Paired | Large | Large read / decided | Small | Small read / decided | Table error | Audio error | Table halves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 99 | 29 | 29 / 26 | 6 | 4 / 3 | 22.53% | 16.90% | 5.63% |
| Click repair | 100 | 30 | 29 / 26 | 6 | 4 / 3 | 23.08% | 17.31% | 5.77% |
| Click and row repair | 101 | 32 | 29 / 26 | 5 | 3 / 3 | 24.37% | 18.28% | 6.09% |

All three rows use the same 26 large decisions. Only the table was
wrong in 11, only audio in 6 and both in 9. Five table errors were
halves. All three decided small disagreements had both estimates within
tolerance. The half estimate is therefore 5/26 multiplied by 29/99,
30/100 or 32/101. The last two rows **extrapolate** to new disagreements
whose error rates may differ. T-748's original 2.5–11.1% half interval
reproduces by weighting only the large stratum's Wilson limits.
Including a Wilson upper limit for 0/3 small gives 14.5%. These are
weighted summaries of stratum limits with dependent observations and
selective adjudication. They have no established joint coverage here.

## How the reading key was recovered

**Recovery from case numbers alone failed.** The first draw mixed S04
and S07, then shuffled all 43 cases. The six S04 pools consumed random
draws before S07. [cases.py](cases.py) keeps the least total pool size
reaching each identical generator state, since that leaves every
feasible continuation available. Of 33 possible states, four yield the
15 published S07 positions. These give three assignments of the 38
cases including the later census. They differ on 28 cases. Only B
matches all published scores. Score agreement alone cannot choose a key.

After seeing that failure we [specified a second check](may-plan.md)
before scoring repairs. We remeasured [S04](../../SOURCES.md#s04-may-recordings)
on May 20 and 23, 2018, solely to recover sample sizes. Of 847 rows
in 30 worksheets, 604 have binary roles across 22 recordings and 538
have both measurements. Control (≤0.03 ms), large and small pools are
61, 90, 33 for role 0 and 121, 17, 39 for role 1. Use unrounded gaps.
The nearest gap to the control cutoff is only 0.00001180 ms away.
These sizes select **B**, also when using [T-748's sampler](../audio_ipi_audit.py)
on the combined measurements. Dropping one labelled file at a time
gives B in 13 cases and different case positions in six. Three more
omissions keep all S07 positions but change the key. Omitting
`sw143a_Coda_1` or `_2` gives A and omitting `_7` gives C.

For readers without S04, the conditional comparisons below show the
half estimates and changes in percentage points from each map's own
baseline. A and C fail the original numerical gate. They illustrate
the ambiguity of partial inputs. [Full output](result.txt) includes
the two error estimates for every map.

| Map | Original | Click repair | Both repairs |
| --- | ---: | ---: | ---: |
| A | 4.507% | 4.615% (+0.109) | 4.874% (+0.368) |
| B | 5.633% | 5.769% (+0.136) | 6.093% (+0.460) |
| C | 3.380% | 3.462% (+0.082) | 3.656% (+0.276) |

## Which views changed

Keep each original waveform. Start a part at 0.5 s plus its onset
difference from the original row. All filter windows fit. The original
1,321 marks have 1,305 distinct strongest peaks counted within views.
Reconstructing the listed gaps and dropping repeats below 1 ms can also
restore later marks previously omitted by `nClicks`. The repaired 1,311
marks have 1,311 distinct peaks within views. Seven rows change with
the click repair and two more with splitting. The other 211 or 209
views match exactly on each channel. All four split parts fail the old
length check. Using [S01](../../SOURCES.md#s01-dominica-dialogues)
onsets for new rows gives the same counts and rates.

* S19A line **106** goes from agreement to large on channel one.
  Removing a duplicate changes both estimates despite retaining the
  same four distinct peaks. Line 156 goes from abstention to agreement.
* Line **175**, formerly a small disagreement with an ambiguous reading,
  becomes two large disagreements on five clicks each. The other split,
  line 176, has role 1. All three new large views are low confidence.
* Keep an archived reading only for an unsplit view with the same set
  of distinct peak samples on its channel. Discarding all readings on
  affected lines also leaves the weighted estimates unchanged.

The planned stability rule requires 5.6% rounded, a reading even if
ambiguous for every large view, and decisions in every occupied
disagreement stratum. Both repairs fail the first two conditions.
The **weighted table warning** (≥20% with weighted 1.96 Wilson lower
limit above 10%) survives. It holds after each of 100 omissions of a
component containing a paired target. We formed 148 components by
overlap of nominal clip intervals, keeping both parts together.
The table estimate after both repairs ranges from 23.31 to 24.80%
over those omissions. These are dependent pieces of one encounter.

The warning is sensitive to what remains unread. Assuming agreements
correct and allowing all eight unresolved disagreements either way,
there are 5–13 possible halves, 20–28 table errors and 15–23 audio
errors in 101 views. **20/101 = 19.80% misses the warning** even with
a 14.34% Wilson lower limit. One more table error suffices. The original
minimum was 20/99 and the click-only minimum 20/100. If unread agreements
can also fail, only two adjudicated agreement controls remain fixed.
The respective worst-case ranges expand to 5–75, 20–90 and 15–85 of
101. These are separate arithmetic bounds.

## Can the table and channel two agree while both miss the reading?

Before repair the channels have 99 paired target views each, 98 in
common. Just 23 large disagreements are common to sets of 29 and 30.
After both repairs the respective counts are 101 and 100 paired, 100
common, and 32 and 31 large, 25 common. The 62 clicks flagged for
overload by [T-3608](../../theories/current/coda-two-listeners.md)
are in 15 role-1 clips. That partial list cannot clear all role-0 clips.

Eight channel-two agreements with the table have a decision from
channel one. Three conflict with it. We checked all three in a
[separate exploratory test](channel-plan.md). An alternative filter
implementation, analytic Fourier mask and FFT autocorrelation reproduced
all six mean curves within 10⁻⁶ and the same winning samples. Forcing
both channels to use either channel's anchors leaves each contrast.

| Clip / case | Channel 1, ms | Channel 2, ms | Outside the archived reading on channel 2 |
| --- | ---: | ---: | --- |
| 1322 / 113 | 1.042 low | 3.039 low | Audio only, 0.031 ms beyond tolerance. Only channel one divided the initial peak by three. |
| 1388 / 103 | 1.995 low | 2.588 confident | Table only. The initial peaks already differ. |
| 1408 / 33 | 2.653 confident | 1.205 low | Both. Channel two selected the first eligible lag. |

In **1408**, the channels' click anchors differ by at most one sample.
In the initial mean autocorrelation search on channel two the peak at
lag 144 (1.2 ms) interpolates to 1.197818 ms. Excluding only lag 144
in that search selects 318 instead. The refined median becomes
2.654304 ms, confident, within tolerance of the archived point. This
is the only changed median among 436 channel measurements. Dropping
click 4 or 5 in turn still gives 1.214603 ms on channel two with
either search. All ten omissions by channel are in [channel.txt](channel.txt).

Selection and reference both depend on channel one. The
[renderer](../audio_ipi_cases.py) showed up to four individual clicks
and peaks of the same mean autocorrelation used by the estimator,
without disclosing its answer. Agreement with this reading can arise
from shared input. The example establishes sensitivity to a search
boundary. It cannot validate a changed estimator or resolve true pulse
spacing, overlap, internal reflections or a surface echo. A fresh test
would need independent readings of both channels, the three new views,
and controls sampled from agreements.
