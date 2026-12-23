# A same-type advantage shrinks after removing shared audio

T-1544 · @alitsvin with Codex · [Plan](id-cepstrum-plan.md) at e104214e8

For the two adults on 1+1+3 the proposed representation reached **82.05%**
against 63.62% for the autocorrelation model. It passed the planned
comparison on these 50 clips. The gain did not generalize to all coda
types. After dropping clips that shared audio the method no longer beat
rhythm alone. Do not deploy it as a general recognizer.

## Held dates

Each column gives errors. R uses rhythm. A, E and C add respectively
the original autocorrelation profile, an early cepstrum and the aligned
cepstrum. Both adults come from unit F. As in [#1414](id-pair.md),
train only on the two other shared dates with equal date and ID cell
weight. Average accuracy equally over IDs then dates.

| 2005 | ID | Clips | R | A | E | C |
|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |5560|8|0|5|2|0|
| Jan 23 |5561|9|5|0|4|3|
| Feb 3 |5560|12|7|5|4|4|
| Feb 3 |5561|13|1|4|5|1|
| Feb 17 |5560|6|6|5|4|2|
| Feb 17 |5561|2|0|0|0|0|

| Balanced accuracy (%) | R | A | E | C |
|---|---:|---:|---:|---:|
| 1+1+3 |63.07|63.62|65.35|82.05|
| Omit Jan 23 scores |58.49|61.06|65.38|81.41|
| Omit Feb 3 scores |61.11|63.54|65.97|83.33|
| Omit Feb 17 scores (at least three per cell) |69.60|66.27|64.69|81.41|
| All types (102 clips) |70.25|75.08|61.27|70.58|
| Post hoc, no shared blocks (26 clips) |77.22|74.44|74.17|76.67|

The primary model got 40/50 clips right without balancing. The controls
do not establish a physical explanation. Different types may have
different repertoire cues. A change between subsets is not a formal
interaction test.

## Post-score challenges

Specified in 510784337 after the original comparison. Without rhythm the
aligned cepstrum gave 79.26%. Moving the 10 ms window by −22 or +22 samples
gave 79.04% and 84.94% with rhythm. Moving it 30 ms later gave 43.71%.

Removing both ends of every exact audio match within the primary sample
excluded 24 clips. For 5560/5561 the remaining counts by date were 4/5,
5/6 and 5/1. C made 0/3, 2/0 and 2/0 errors. Its gain over A was +2.22
points, changing sign on two date omissions. Shared excerpts were within
dates, so this is not evidence of train-test leakage. Removing overlaps
changes sample size, balance and conversational context together. Neither
the original nor the reduced set supports independent clip inference.

## Replay

Follow [#1399](id-pulse.md) for S01 DominicaCodas.csv and S07 mono
clips 1–362. Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and scikit-learn
0.22.2.post1. No fitting on held dates. The replay verifies the parent
scripts and prints every error cell. A second implementation using
the same exported click anchors matched the primary and all-type scores.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_cepstrum.py ../inputs
```

Catalogue matches depend on audio landmarks and earlier attribution.
Only two labels, three dates and a closed choice are tested. This
cannot validate missing-caller rejection, true identity or a response.

## Could thinning alone lose the gain?

After seeing the reduced result, refit 999 random subsets of the original
50 clips, sampling without replacement within each of the six date and
label cells to reproduce the remaining counts. Shared audio was allowed.
Both median gains were +7.22 percentage points. The central 90% ranges
were −15.56 to +26.11 points for C minus R and −16.67 to +28.64 for C
minus A. In 303 and 370 draws respectively the gains were at or below
those after the shared-audio exclusion. In 427 draws C failed to beat
at least one of R and A. Losing the advantage was common even without
targeting shared recordings. This does not distinguish an overlap effect
from sampling variability. These are descriptive resamples, not new dates.

## Does it reject missing names?

**No.** After scoring the adult comparison we kept the [#1538 verifier](https://github.com/DenisSergeevitch/whales2human/pull/1538),
including its 0.80 cutoff, lag and rhythm. Only its 30 profile columns
changed. The verifier uses normalized matched gaps, a different rhythm
encoding from the adult comparison. It covers all types.

| Profile | Missing named / 190 | Known correct / wrong / withheld (393) | Earlier-only missing named / 12 | Earlier-only known (132) | 2007 missing named / 13 |
|---|---:|---:|---:|---:|---:|
| Original |20|143 / 2 / 248|8|32 / 2 / 98|3|
| Cepstrum |34|157 / 10 / 226|0|46 / 10 / 76|4|

The masked error rate rose to 17.89% (14.94–20.99% on deleting one
date's scores). Every omission failed the 10% limit. Of the 34 false
acceptances, 12 were 5560, 17 were 5561, one was 5703 and four were
5727 by true catalogue label. All ten wrong known assignments involved
true label 5560. An independent implementation reproduced the counts.

Earlier-only training rejected every first-arrival clip of 5130 but
known precision was 46/56 (82.14%, below 90%). In 2007, 797, 802, 805
and 808 were assigned 5727 on both near-identical channels. Different
equipment, one date and no returning labels limit this comparison.
Do not pool repeated masked trials and naturally absent labels.

For this optional check follow the [transfer instructions](https://github.com/alitsvin/whales2human/blob/e2d8d779d398d99c0bad70ee193d4b777405fda4/experiments/id-verifier-transfer.md#local-replay)
including the #1535 files. Use #1538 at e2d8d779d and #1535 at 1c80172b5
as sibling checkouts. Script digests are checked at runtime.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_cepstrum_open.py ../inputs ../research-id-verifier/experiments/id_verifier_transfer.py ../research-id-outsiders/experiments/id_outsiders.py
```

## Agreement reduces false assignments but misses transfer targets

After both separate scores, require both models to issue the same name.
This rule passed all three masked thresholds even on deleting any one
date's scores. It failed the chronological coverage and 2007 controls.

| Masked date | Missing named | Known correct / wrong / withheld |
|---|---:|---:|
| Jan 23 |4/78|79 / 0 / 155|
| Jan 26 |0/9|0 / 0 / 9|
| Feb 3 |1/47|11 / 0 / 83|
| Feb 7 |0/12|3 / 0 / 9|
| Feb 17 |2/16|3 / 2 / 11|
| Feb 18 |0/28|27 / 0 / 1|
| Total |7/190|123 / 2 / 268|

Known precision was 123/125 (98.4%) with 31.30% correct coverage.
By actual label the correct counts were 2/133 for 5560, 15/105 for
5561, 77/91 for 5703 and 29/64 for 5727. Pooled scores conceal very
low adult coverage. The inputs and training pairs are shared. Agreement
does not give two independent identifications.

Earlier-only agreement rejected 12/12 missing trials but recovered
30/132 known trials (22.73%, target 25%), one wrong and 101 withheld.
Removing Feb 18 leaves just 3/104 correct. The 2007 check named 802 and
808 as 5727 (2/13, maximum one). Both were linked to 5981. No threshold
was changed. Use the same optional replay above for both versions.

## Conditional rejection on March stereo

The frozen agreement rule passed the rejection-only check specified in
939582c91. Compare the 231 mono library clips with sw061b on 2 March
2015. The tag is a different recording setup. On all 141 candidate rows,
IDN 5586 coincides exactly with Focal=1 and IDN 0 with Focal=0.
This is agreement with a table field, **not an independent caller test**.
A rule that always abstains would pass. The two channels share events.

| Channel | Eligible 5586 | Original named | Cepstrum named | Both same | Equal crop components | Omit one 30 s cluster |
|---|---:|---:|---:|---:|---:|---:|
| First |88|28|4|2 (2.27%)|2.33% over 86|1.45–2.86%|
| Second |89|29|6|4 (4.49%)|4.60% over 87|1.49–5.63%|

Both channels had five eligible clusters. Every consensus assignment
was 5130. Clips 1295 and 1403 triggered on channel one, 1291, 1401,
1402 and 1403 on channel two. An independent implementation reproduced
the totals. This does not resolve the failures on 2007 and earlier-only
coverage. The different nominal ID, recording setup and year coincide.

Use the [#914 join](stereo_caller_label.py) and half-second margins.
Of 94 nominal 5586 rows and 47 unspecified rows with 5–10 clicks, one
each had incomplete times (lines 182 and 156). **Control deviation.**
The first extraction encountered repeated anchors. Exclude intervals
at most 6 ms on the four affected unspecified rows (106, 161, 169, 166),
all with gaps under 6 microseconds. No 5586 row changed. After collision,
clipping and mark-count checks, 40 unspecified clips remained per
channel. Agreement proposed three names on the first and one on the
second. Neither correctness nor absence is known for these proposals.

Add the [#914 manifest](stereo-caller-label.sha256) for S19A
(Assayag et al.) and S07 stereo to the replay above. The loader
verifies the manifest before measuring marks. See [code](id_cepstrum_march.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_cepstrum_march.py ../inputs ../research-id-verifier/experiments/id_verifier.py
```
