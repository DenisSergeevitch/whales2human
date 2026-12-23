# Can the extra opening mark be traced to a waveform?

T-506 · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

Follow [the review of 71891f21](https://github.com/DenisSergeevitch/whales2human/pull/506#pullrequestreview-6436924047).
We know the [six-history comparison](rhythm-return-checks.md),
[S01](../SOURCES.md#s01-dominica-dialogues) line 893,
[S19A](../SOURCES.md#s19a-retagged-deployment) line 883, their duration
residual, the nominal sampling rate and earlier clip searches. This is
a measurement audit of **one** opening on sw061b, 2 March 2015. No
new split, forecast, listener claim or change to either score.

1. Test whether the 1.40000338 microsecond interval is already present
   in the [Gero workbook](../SOURCES.md#s81a-april-annotations).
   Match AllCodas uniquely by codaNUM2018 5830 and verify tag, local
   start, click count, interval order, duration, and available within-click
   pulse fields. Check the raw stored precision if needed. Compare both
   neighbours (S01 892 and 894) as controls. A unique matching extra
   interval in the workbook rules out first appearing in the later CSV.
   If absent, locate the difference without assuming how it arose.
   Check the other 20 previously reported single-insertion cases by
   the same rule. Use 0.1 microsecond tolerance on compared intervals
   and duration residuals. Report missing and inconsistent joins.
2. Search for the original with a documented file-to-tag clock.
   Check every [WhAM clip](../SOURCES.md#s07-wham-clips) for a possible
   excerpt, including clips with no previous inferred match. Keep raw
   data outside Git. Use the [#81](two-tag-audio-plan.md) band and
   detector (2–18 kHz, 1 ms maxima above six times median per channel).
   Anchor on the first peak. Require peaks at S01 positions 3, 4 and 5,
   deliberately withholding the disputed region near position 2.
   Then count agreement at position 2 separately. Search all offsets
   at ±0.15 ms and ±1 ms. Compare reversed gaps and a decoy delaying
   positions 3–5 by 30 ms. Check S01 rows 56/58 on clips 1258/1260
   around 0.5 s as positive controls. Report counts by distinct file,
   stereo 120 kHz subset, channels and offsets. Check crop length
   (duration + 1 s within two samples) separately. Overlapping files
   and channels cannot count as independent encounters.
3. A time-pattern match alone cannot identify a file. For any tight
   candidate inspect both channels when available, the crop, and
   neighbours where covered. Require provenance and a defensible
   local-time mapping for an original. Count distinct native sample
   indices compatible with the reported separation. Sub-sample
   interpolation, multiple arrivals or annotation artefacts could
   mimic additional marks. Do not infer two emissions from sub-sample
   spacing, reject a quiet arrival on a search miss or count pulses
   inside a click as separate clicks. Without a verified source and
   separable evidence abstain on the physical count. Check the
   decisive arithmetic and retrieval independently before reporting.
