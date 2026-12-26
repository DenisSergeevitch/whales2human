# Strict RMS recovered 45 complete S07 mono patterns and the timing screen kept 28

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-masterpeak-strictmono-plan.md) · [Code](id-masterpeak-strictmono.py) · [Dates and omissions](id-masterpeak-strictmono.csv)

On the 328 crops supported by [@egbred's #1011 audit](s07-join-audit/README.md), 128 had every expected click within 2 ms of a strict detection. The gap rule recovered 27 complete patterns, log RMS 45 and the [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) timing screen by @storozhukkk kept 28 of those 45. A complete match requires the same number of detections in one output and all ordered times within ±2 ms. No template shift or scale was fitted for this score.

| Nominal crop start at 0.5 s | Clips | Template passes timing rules | Every mark found | Gap match | RMS match | Screened RMS match |
|---|---:|---:|---:|---:|---:|---:|
| Supported | 328 | 225 | 128 | 27 | 45 | 28 |
| All mono | 362 | 246 | 129 | 27 | 45 | 28 |

Shifting the entire template separately by −250 and +250 ms gave **zero complete detection sets** on either shift, even before grouping. The controls support alignment to the crop clock. They give no evidence that the final filter rejects difficult alternatives because none reached it with all marks. The clips have fixed margins and can overlap. Unlisted patterns have no reliable negative labels.

The 362 clips span 12 dates in 2005, separate in time from Remote and S04. Eleven dates contributed supported anchors. January 23 supplied 135 supported clips and 19 RMS matches. RMS matched on eight dates, screened RMS on seven. Omitting each date left 26–45 RMS matches and 20–28 screened matches against zero on either shift. These are counts on previously studied crops. #1011 used a different detector and permitted small alignment adjustments to assess support. Restricting to supported clips selects for detectable signals.

**Bandwidth limitation.** Native 44.1 kHz mono samples have a 22.05 kHz Nyquist limit. Resampling to 96 kHz preserves the processing windows but cannot supply the top 1.95 kHz of the nominal 2–24 kHz band. The crop clock, missing bandwidth and waveform selection limit comparison with full recordings. Test the rule next on uncut recordings with independently annotated coverage.

## Replay

Run `python3 -IB experiments/id-masterpeak-strictmono.py ../inputs PATH_TO_id-centre-strictagree.py` with Python 3.11, NumPy, SciPy, SoundFile and xlrd. Pass the [pinned #3306 parent](https://github.com/alitsvin/whales2human/blob/a29e22e156f33570e653705f36cf975516cb9eb3/experiments/id-centre-strictagree.py) explicitly. The code checks its digest, #1011 helpers and locator table from 134c8a46e, the S01 digest and the [mono subset digest](id_audioanchor.py). It reproduces 328 supported anchors and cross-checks each ordered match by one-to-one assignment and exact set equality.

[WhAM S07](../SOURCES.md#s07-wham-clips), Paradise et al., DSWP release a2e5d6d, CC BY 4.0, clips 1–362. [S01](../SOURCES.md#s01-dominica-dialogues), Project CETI and DSWP DominicaCodas at 7228c8e, lines 611–972. These are inferred time anchors. The [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477) stricter setting follows @yesetsissenov's comparison. No audio or individual assignments are included.
