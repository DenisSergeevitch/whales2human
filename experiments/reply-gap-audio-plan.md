# Are the 2018 wearer's quick replies missing from the annotation?

Frozen before any S04 audio content was examined. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator; a separate subagent writes the independent recount from this plan alone. Track: `[NEW]`, a check of the [T-124](https://github.com/DenisSergeevitch/whales2human/pull/124) 2018 replication. Related: [#138](https://github.com/DenisSergeevitch/whales2human/pull/138), [#208](https://github.com/DenisSergeevitch/whales2human/pull/208). Analysis: `reply_gap_audio.py`. Recount: `reply_gap_audio_check.py`.

## Why this test

T-124 reports that another whale rarely starts a coda within 2 s after a coda ends. Its [2018 replication](https://github.com/siriusfreak/whales2human/blob/8cfb5a91c729ed128965186296cb033e516f24f1/experiments/reply-direction-2018-plan.md) on the [S04](../SOURCES.md#s04-may-recordings) worksheets found the tag wearer's own quick replies at **28 against 44.5 expected (O/E 0.63, recording interval 0.35–0.89)**. That direction carries no sound travel time, so it is T-124's strongest evidence on new encounters. #138 found no shortage in the 2023 birth encounter.

The S04 worksheets were made with the detector of [Gubnitsky et al. (2025)](https://doi.org/10.1038/s41598-025-97009-z) and then verified manually. The detector reads 7 s buffers, keeps at most 20 transients per buffer and favours fewer clusters. Manual verification of detections does not recover a coda the detector never proposed. Two explanations predict different audio.

- **Missing marks.** The pipeline drops wearer codas that start soon after another whale's coda. The audio then holds loud, unmarked wearer codas concentrated 0–2 s after a non-wearer coda ends. Adding them back removes the shortage.
- **The wearer waits.** Unmarked wearer codas are rare, and no more concentrated 0–2 s after a non-wearer coda than the annotated ones. The shortage stays.

The wearer's clicks are far louder on its own tag than another whale's (the paper's example is 200 times the intensity). A loudness detector can therefore find wearer codas without separating faint voices. Faint non-wearer codas are out of scope, so direction N is not tested.

## Data and already seen

- **Annotations and statistic.** T-124's own code at commit `8cfb5a9` (`reply_direction_2018.py`, `reply_direction.py`, `ipi_roles.py`), fetched and run unchanged, never copied here. Its file list, voice check, pairs, bouts, null and recording bootstrap define everything below. Its rerun on our inputs reproduces 28 vs 44.5 and 34 vs 43.4.
- **Audio.** The S04 FLAC files for the 19 worksheets in that list with `Focal` labels: sw140a 2, 3, 15, 16; sw140b 11, 12, 13, 14, 25, 27; sw143a 1–9. SHA-256 go in `reply-gap-audio.sha256` before scoring. The other eight sw140b worksheets have no `Focal` value and contribute no pairs.
- **Already seen.** T-124's published 2018 counts and gap bins. Our own [T-343](https://github.com/DenisSergeevitch/whales2human/pull/343) 10 s silences on S04. The sample rate, channel count and length of `sw143a_Coda_4.flac` (60 kHz, mono, 44.2 s). No waveform, spectrogram or detection.

## Detector (frozen)

1. Read each FLAC; average channels if more than one. Band-pass 2–24 kHz (4th-order Butterworth, zero phase). Work on the absolute value `|x|`.
2. **Alignment.** Peak of `|x|` within ±2 ms of each annotated click of a voice-checked wearer coda, against `|x|` at 200 random times (seed 20261221). If the median ratio is below 5, search one constant offset in −1 to +1 s (1 ms steps) that maximises the median peak. Use it only if the ratio then reaches 5. Otherwise drop the recording from the audio check and report it.
3. **Threshold.** T = 0.5 × the 10th percentile of those wearer click peaks, per recording with at least 20 annotated wearer clicks, otherwise pooled per tag. Report the share of annotated wearer and non-wearer clicks above T.
4. **Clicks.** Local maxima of `|x|` at or above T, at least 30 ms apart (the larger peak wins).
5. **Candidate codas.** Group clicks with successive gaps up to 1.0 s. A group of 3–15 clicks spanning at most 3.0 s is a candidate. Larger groups are long trains, reported and never counted.
6. **Marked or unmarked.** A candidate is marked if its span overlaps any annotated row of its worksheet, widened by 50 ms on each side, whatever its `Focal` value or voice check. Otherwise it is unmarked.

## Validity gate

Recall is the share of voice-checked annotated wearer codas overlapped by some candidate. The audio check is informative only if recall is at least 0.80 overall and at least 0.80 for the wearer codas whose immediately preceding coda in T-124's list is a non-wearer coda ending 0–4 s earlier, when that subset has at least 10 codas. Otherwise the verdict is **not informative**. The gate and the alignment are computed and committed before any unmarked count is printed.

## Score

For each unmarked candidate, take the immediately preceding coda in T-124's list (voice-checked wearer codas and all non-wearer codas, by start). Only if that coda is a non-wearer coda, set g = candidate start − that coda's end. Bins: overlap (g < 0), **quick** (0 ≤ g ≤ 2, T-124's turn), **later** (2 < g ≤ 4). Do the same for annotated voice-checked wearer codas.

- **Primary.** Unmarked quick count, and its share of quick plus later against the annotated share (one-sided Fisher exact test, unmarked share greater).
- **Rerun.** T-124's `analyse()` on its own codas plus every unmarked candidate as a wearer coda (start = first click, duration = last − first click), with its own seeds.

## Decision

- **Missing marks explain the 2018 shortage:** gate passed; at least 8 unmarked quick candidates (8 more would lift 28/44.5 above 0.8); Fisher p ≤ 0.05; and the rerun gives wearer O/E ≥ 0.8 or a recording interval reaching 1.
- **The shortage is not missing marks:** gate passed; at most 3 unmarked quick candidates; and the rerun keeps wearer O/E < 0.8 with the interval below 1.
- **Inconclusive:** anything else.

Reported, not decisive: threshold factors 0.3 and 0.7; grouping gap 0.7 s; T-124's all-focal-rows version; counts per tag; long trains; a list of every unmarked quick candidate (recording and time) for listening.

## Limits

This checks one annotation pipeline on two dates and three tags. It cannot test the 2014–2016 S19A annotations, which have no public audio here. A candidate can be a wearer coda the annotators left out on purpose, or the wearer's echolocation. The comparison with the annotated wearer codas' own timing guards against a uniform excess of such candidates. Whether the wearer heard the other whale is not addressed.
