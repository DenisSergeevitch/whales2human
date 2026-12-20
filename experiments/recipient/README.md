# Replay the missing-annotation check

[What the counts mean](../../theories/current/annotation-coverage.md) · [Original bet](../recipient-plan.md) · [Overlap with other studies](../../theories/current/dive-windows.md#related-forecasts)

## First pass without waveforms

Use Python 3.12 with NumPy 2.4.6 and SciPy 1.15.3. From the repository root, follow [one-minute departures](../README.md#one-minute-departures) for `D`. Keep original data outside the checkout. For this pass use S01, the 22 S06 MATs and the [S19A table](../../SOURCES.md#s19a-retagged-deployment) under the original local folder name `S14`. The three optional forecast commands are in the same setup. The independent audio replay below also uses [S2B](../../SOURCES.md#s2b-click-spectra) in `S13`. The folder names remain unchanged for existing replays.

```sh
O=$(mktemp -d)
P=.venv/bin/python
"$P" -IB experiments/recipient "$D" "$O/run"
"$P" -IB experiments/recipient/omissions.py "$D" "$O/run" "$O/audit"
cmp "$O/audit/operator/cuts.csv" experiments/recipient/blind-cuts.csv
"$P" -IB experiments/recipient/blind.py "$O/audit/operator/key.csv" "$O/audit/rater/review.csv"
"$P" -IB -m unittest discover -s experiments/recipient -p 'test_*.py'
```

Use fresh output paths. This pass **takes the 47 inferred placements as input** from [wham.csv](wham.csv). It merges overlapping file times on each recorder before intersecting them with the [134 broad windows](windows.csv) and the original matched seconds. It writes `windows.csv` and `sides.csv` under `$O/audit`. Look for R029 and R030 (26.4111 and 12.6925 s), W0270 on descent and W0124 on ascent (7.0091 and 17.8845 s). W IDs refer to the full 350-job schedule. Empty file lists denote unknown audio coverage.

Expect 81 pairs and 3,462 s each way. Count one if any coda's fifth arrival falls inside the selected seconds. Also count any annotated click in those seconds or in the full minute. For the second timing table require four positive intervals. Compare the two indicators on every side. Print the 1–5 minute splits for both panels, then repeat with full sensor coverage and with just the surface-side intervals. At a crossing time *t*, the flanks are [*t*−300, *t*−60) and [*t*+60, *t*+300) seconds. A pair of flags always reads descent then ascent. Only the first start of a coda enters these flanks.

## Blind audit

The [cut list](blind-cuts.csv) is for **the operator**. Obtain continuous sound for those intervals separately. Times use the sensor file clock in seconds, right edge excluded. Check clock alignment, recorder attachment, gaps, noise and audibility before cutting. Keep all channels. Never fill gaps with silence. A 60 s scoring window can fit where a 70 s clip does not. The full schedule skips just the unavailable clip, keeps the measurement and counts only complete pairs. Both file edges are tested.

1. Keep the operator key and the published results away from raters. Give each rater only ID-named files and a fresh copy of `$O/audit/rater` with [neutral instructions](RATER.md). The V IDs are shuffled independently of the W schedule.
2. Each rater independently records fifth arrivals relative to the clip start in [5, 65) s. Use `COMPLETE` only for adequately reviewed minutes. Use `PENDING`, `NO_AUDIO` or `UNCLEAR` otherwise. Agree on disputed series before opening the key. Keep the original forms.
3. Run the `blind.py` command above with the agreed CSV as its last argument. It applies the original depth masks. The untouched form must give **56 pending, zero checked targets, INCOMPLETE and a null tail**. An altered key, malformed IDs or times outside the interval fail. Incomplete review or failure to recover a previously positive side blocks the tail calculation.

The draw uses Python's `random.Random(394281694615756675606713)` and 17 of the 70 unmarked ascents ordered by event ID. It includes the 11 already marked ascents, pairs each with its descent, then shuffles the 56 jobs. The seed was drawn locally before sampling. The key hash pins that draw. This checks possible missing ascents in this archive under the [stated assumptions](../../theories/current/annotation-coverage.md#what-a-blind-check-could-settle). It cannot estimate population rates. Do not swap in other clips or extend the sample after seeing the count.

## Rebuild the clip index from sound

Use the [#133 download instructions](../README.md#clip-boundary-check) for `$D/S07` containing all original WAVs numbered 1–1501 from [WhAM](../../SOURCES.md#s07-wham-clips). With the previously prepared `$O/run`, run the following command. It checks the WAV bytes, rebuilds the index and compares it byte for byte with the submitted CSV.

```sh
"$P" -IB experiments/recipient/wham.py "$D" "$O/run" "$D/S07" "$O/wham.csv"
```

Alternatively use the two public Hugging Face Parquet parts below **instead of the command above**. This requires PyArrow only for extraction. Use a new WAV folder. If the host changes the Parquet packaging, the original pinned WAVs remain the reference.

```sh
"$P" -m pip install pyarrow==26.0.1
for i in 0 1; do
  curl -fLsS "https://huggingface.co/api/datasets/orrp/DSWP/parquet/default/train/$i.parquet" -o "$O/$i.parquet"
done
"$P" -IB experiments/recipient/wham.py "$D" "$O/run" "$O/wav" "$O/wham.csv" --unpack "$O/0.parquet" "$O/1.parquet"
```

The timing and spectral searches precede the join to dive times. Both use the same recordings. We checked the following failure modes.

- **Duplicate audio.** Propose alignments from local maxima in channel one. Check the entire overlap on all channels, ≥50 ms with ≥16 distinct first-channel values. Reject inconsistent offsets. Expect 599 pairs, 793 affected files and 1,029 groups including singletons. Four zero files (377–380) cannot anchor a placement.
- **Timing.** Compare series with ≥5 clicks and all gaps ≥15 ms. Require total length plus a second within two samples, then peaks on every arrival within ±2 ms, at least 20 dB over median energy (2–30 kHz capped at 0.43 times sample rate), residual spread ≤1 ms. Of 144 unique links, three also passed a reversed or rotated interval sequence. Reject them. With no duration or suffix test, seek the first five on each channel against all eligible prefixes including reversed controls. The initial check, including support from a second timing anchor in the same shared group, covered only 1.43 s inside the broad windows. The follow-up used 3–20 kHz, ≥half the local peak amplitude within 10 ms and ≤0.25 ms spread. It agreed on 133/141 anchors. The two timing rules together covered 37.75 s. A shared segment transfers an offset only within its exact PCM group.
- **Spectra.** Calibration used 20 first clicks before 390 s on 061b, outside the review windows. Omit the entire earlier 120 kHz block through WAV 1257. Use first-channel local peaks and a 3.5 ms Hann window around each (2 ms before, 1.5 ms after), zero-padded to 512. Match fine log-power structure in bins 8–170 to 7,168 published spectra. Demand correlation ≥.95 and a ≥.025 margin over the next spectrum. Require ≥2 increasing click numbers in a series, then check a common offset to within 1 ms. Of 114 ordered clip–series links, 112 in 111 WAVs passed, representing 72 series. Mirrored frequency and reversed order controls gave zero. Two discrepancies (1365 and 1369) were outside the matched seconds. For 111 links with a preliminary timing estimate the maximum difference was .142 ms. Absolute clock error is unknown. Spectra alone covered 38.33 s of the broad windows and added 1259 to the timing set.
- **Countercheck on the selected material.** Hide each marked series in turn and suppress peaks from 3 ms before through 40 ms after the remaining marks. Require peaks ≥35 ms apart, ≥20 dB above median and within 30 dB of the maximum. For a chain also require five consecutive peaks and gaps ≤500 ms. Compare ±2 ms recovery and repeat at 20 and 40 dB below peak. This checks a detector on selected clips. It cannot certify silence or measure detection on missing intervals.

## Reconstruct overlap with other proposals

The [#94 replay](../README.md#review-windows) uses its pinned table. For the other two comparisons download the [#172 event CSV](../../SOURCES.md#s2l-listener-events) and place the additional file `sw14_114aprh10.mat` from [S06 v2](../../SOURCES.md#s06-depth-and-posture) in `$D/S06`. It is only needed to reconstruct [#155 eligibility](../../SOURCES.md#s2d-dive-eligibility).

```sh
curl -fLsS https://raw.githubusercontent.com/Introvert7x/whales2human/b035137dfec9df7a4180c7254ee8700cae44588d/experiments/t01-listener-events.csv -o "$O/172.csv"
"$P" -IB experiments/recipient/related.py "$D" "$O/run" "$O/172.csv" "$D/S06/sw14_114aprh10.mat"
```

Expect 475 rows, 468 distinct keys, six individually assigned positive windows and two crossings. The pressure-only reconstruction has 141 eligible stays, 78 scored. One-to-one matches with our crossings number 47 scored and 33 abstained. See [the comparison and limits](../../theories/current/dive-windows.md#related-forecasts).
