# After loud, soft, loud, soft, how loud is the fifth peak?

27 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

[T-1858](../../theories/current/adeon-timescale-decay.md) found short-term
level similarity informative on ADEON, and [T-176](../../theories/current/alternating-voices.md)
checked alternating roles with pulse intervals. We share no recordings
with either. If two levels recur in turn, the mean of peaks one and
three should beat the mean of all four on the fifth. Under a single
locally stable level with noisy measurements, averaging all four should
win even after selecting apparent alternation. Reversing the predicted
phase gives an additional control on exactly the same histories.

This is a measurement test for future attempts to separate overlapping
trains. We can check whether apparent alternation carries predictive
information before using it to group peaks. One microphone cannot
assign sources, echoes, species, caller, recipient, hearing or movement.
No listener response or progress check is at stake.

## Independent audio

[JASCO Applied Sciences via NOAA NCEI, S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada).
Two tests, no fitting. Only listings, daily presence labels, prior work
and file metadata seen when selecting. Downloading opaque byte ranges
and hashing them before scoring. Each [row](inputs.csv) gives station,
recorder, channel 1, full UTC start and object generation. No offsets.
Use the first 120 s only, with all views of one UTC day kept together.

| Station, recorder | Inclusive 2016 dates | Positive days | Excluded positive days | Files |
| --- | --- | ---: | --- | ---: |
| 4, AMAR373 | Jun 25 – Jul 14 | 17 | Jun 27, 30 and Jul 10, 11 | 624 |
| 6, AMAR508 | Jul 22 – 31 | 10 | Jul 22, 24, 31 | 336 |

Use fully dated YY,Mon,DD rows labelled 1 in the 2026 JASCO
ESRF_stnN_SpermWhale_Presence.csv, SHA-256 in station order

    62c218ea6ff9741714cc3e18169af4903f07aa369ba44e241c4ed222214a11da
    6aab878dd7f05e5832213cabe1a5f0faf2dc56e06faef4e3c0e064e5c6377dc2

Exclude the union of 416 dates from [#3377](https://github.com/DenisSergeevitch/whales2human/pull/3377)
and 195 from [#3397](https://github.com/DenisSergeevitch/whales2human/pull/3397)
and the concurrent missing-beat and secondary-delay lists (43 and 20
dates). Take the first two 8 kHz files by name in every UTC hour.
Verify 2,359,296 bytes from offset zero by SHA-256. Decode samples 0
through 959999. Stop on short reads, wrong rate or channels, changed
digest or duplicate decoded audio. No replacements or midnight crossings.

The launch register does not cover ESRF. No S2184E entry in known faults.
The ledger warns of a presence discrepancy at station 5 in September.
Daily labels here also use future information and only define a retrospective
sample. Other regional surveys or stations may cover these dates.
Animals and conditions may recur. These public files have no exclusive
reservation. Mark all 20 dates spent even on failure.

## Fixed test

1. Use the [#3397 detector and regularity screen](https://github.com/AlexandrYZ/whales2human/blob/cb897dcc3edc82959f42d02a467763c3461042f9/experiments/next-gap-trend/plan.md).
   From sample zero form consecutive 16-sample frames (2 ms, float64
   full scale). Level is 10 log10 of the sum of squared magnitudes of
   rectangular unscaled DFT bins 4–7, flooring the sum at 1e-24.
   Require a unique maximum in ±50 frames and ≥9 dB above the median
   frame level in the two full seconds before the containing whole
   second. Consider frames 1050–59949 inclusive.
2. For each four consecutive marks a,b,c,d, exclude in order any
   absolute sample ≥0.98 from a through d+50 inclusive, gaps outside
   175–500 frames or largest gap >1.25 times smallest, levels that
   fail to separate (both a,c strictly above both b,d or both below
   required), and d+650 >59949. Keep overlapping histories.
3. At the end of frame d+50 forecast the level of the first subsequent
   mark through d+650 inclusive, regardless of its timing. Use arithmetic
   means in dB of a,c (alternation), all four (pooled), b,d (opposite)
   and d alone (persistence). Charge absolute error capped at 12 dB,
   or 12 to all if no such mark. No future exclusions. Save all cases,
   including misses, and daily counts at each step.
4. For each recorder average errors within UTC day then equally over
   days with forecasts. Gain = pooled error minus alternation error.
   Bootstrap daily gains 10,000 times with replacement (sorted days,
   NumPy default_rng(373) reset per recorder, linear 2.5 and 97.5
   percentiles of means). Drop each day in turn. As sensitivity also
   drop each pair of adjacent calendar days together. Report high-first
   and low-first separately. Repeat with disjoint cases, keeping the
   first forecast then requiring a beyond the last kept d+650 per file.
5. Require ≥50 forecasts across ≥5 days per recorder, else inconclusive.
   Require ≥0.5 dB gain on each (half a dB per forecast as a practical
   floor against a 9 dB screen), positive lower bounds and all single-day
   omissions, positive gains on disjoint cases and positive advantage
   over opposite and persistence. With coverage retire this two-recorder
   prediction if either upper bound is below 0.5 dB. Otherwise unresolved
   unless all support checks pass. No cutoff search. Next test on new
   array recordings with independently determined direction per arrival.

Run from root with external DIR. Rebuild decisions independently from
samples and compare all four errors. The first two commands retrieve
and score inputs. The last checks the calculation.

    python3 -I experiments/alternating-level/fetch.py DIR
    python3 -I experiments/alternating-level/score.py DIR
    python3 -I experiments/alternating-level/check.py DIR

## 27 December, before scoring · attribution correction

The 43-date exclusion list above is the preliminary ESRF selection
for [#3582](https://github.com/DenisSergeevitch/whales2human/pull/3582).
I misnamed it missing-beat from the working directory name.
[#3580](https://github.com/DenisSergeevitch/whales2human/pull/3580)
uses different arrays. The 43 dates lie entirely outside both windows,
as do the final 31 in #3582. The 20 station 8 dates are from
[#3579](https://github.com/DenisSergeevitch/whales2human/pull/3579).
No change to selection, rule or inputs.
