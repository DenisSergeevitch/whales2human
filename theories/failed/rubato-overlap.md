# T-177 · Does overlap make coda-duration matching specific?

Sharma et al. (2024) report *rubato*: overlapping codas from different whales differ in duration by 0.099 s on average, against 0.129 s expected from same-type non-overlapping codas. The paper reads that contrast as imitation. [T-34](https://github.com/DenisSergeevitch/whales2human/pull/34) asked whether a whale follows the tempo it has just heard and found that it did not; this page tests the older contrast itself with a time-matched control.

**Question.** Is an overlapping cross-role pair closer in duration than a same-type, cross-role pair that is nearby in time but does not overlap? Overlap-specific imitation predicts yes.

## Method

Frozen in the [plan](../../experiments/rubato-overlap-plan.md); conventions added after review are listed under [Review correction](#review-correction-2026-12-22).

- [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues, seven development dates (13 tags) and six reserved dates (nine tags from 1 April 2015 on).
- Dominant five-click rhythm only: five clicks whose normalised gap vector lies within 0.06 of (0.346, 0.330, 0.166, 0.158), the median on the development dates.
- For a coda A, take same-type codas B of another role starting in (A.start, A.start + 10 s]: **overlap** (B starts before A ends), **near** (0–3 s after A ends), **far** (3–10 s after A ends). **Strictly later**: B must start after A; exact start ties in the published 0.1 ms resolution are dropped (1 pair on development, 2 on reserved).
- **Disputed focal credits.** A coda credited to role 1 (the tag wearer) on two tags of the same day, with the same click count and every gap within 2 ms on any clock, has two conflicting credits (method of [T-12's review correction](../current/heard-coda.md#review-correction)). Both rows are flagged; pairs touching one are dropped: 109 rows flagged, **26 pairs** on development (6 overlap, 2 near, 18 far — all on 2015-03-31, sw090a/sw090b), none on reserved.
- Outcome: |duration(A) − duration(B)|, where duration is the sum of the annotated intervals.
- Comparison: two-sided permutation of overlap/near labels within tag and within date (10,000 draws), bootstrap 95% CI resampling **dates** (the two tags of one date are views of the same exchange), leave-one-date-out, and baselines: |duration(B) − duration(B's previous coda)| and all same-tag cross-role same-type pairs without a time limit.

## Result

The rule was written after the development dates were inspected (exploratory); the reserved dates were scored once afterwards.

| Split | Group | Pairs | Median abs difference (s) | Mean abs difference (s) | Own previous (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| Development | overlap | 304 | 0.1041 | 0.1197 | 0.0234 |
| Development | near | 425 | 0.1122 | 0.1321 | 0.0338 |
| Development | far | 1,056 | 0.0986 | 0.1187 | 0.0277 |
| Reserved | overlap | 39 | 0.0696 | 0.0754 | 0.0204 |
| Reserved | near | 61 | 0.0780 | 0.0815 | 0.0189 |
| Reserved | far | 135 | 0.0789 | 0.0901 | 0.0233 |

- Development: median(overlap) − median(near) = **−8.1 ms**, permutation p = 0.31 (tag blocks) / 0.29 (date blocks), date bootstrap 95% CI **−16 to +13 ms**, tag bootstrap **−16 to +17 ms**.
- Development means: **0.1197 vs 0.1321 s**, difference **−12.4 ms**, permutation p = 0.097 (tag blocks) / 0.095 (date blocks) — the mean contrast also misses the plan's p < 0.01 rule.
- Reserved: **−8.4 ms**, p = 0.46 / 0.48, date CI **−38 to +20 ms**; means 0.0754 vs 0.0815 s, **−6.2 ms**, p = 0.51 / 0.57. With 39 overlap pairs this split is **inconclusive** under the plan's 40-pair minimum (see below).
- Pooled, descriptive: overlap 343 / 0.0980 s (mean 0.1147), near 486 / 0.1077 s (mean 0.1258), far 1,191 / 0.0955 s (mean 0.1154); **−9.7 ms** by median (p = 0.28 / 0.30), **−11.1 ms** by mean (p = 0.088 / 0.091), date CI **−17 to +10 ms**.

By date (overlap and near medians, difference in ms; a date with both groups needs pairs of both kinds):

| Date | Overlap / near pairs | Overlap (s) | Near (s) | Diff (ms) |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-24 | 10 / 17 | 0.1371 | 0.1262 | +10.8 |
| 2014-04-29 | 2 / 7 | 0.0578 | 0.0271 | +30.7 |
| 2015-03-02 | 106 / 190 | 0.1241 | 0.1448 | −20.7 |
| 2015-03-19 | 19 / 38 | 0.1131 | 0.0508 | +62.3 |
| 2015-03-26 | 82 / 87 | 0.1044 | 0.1227 | −18.4 |
| 2015-03-31 | 85 / 86 | 0.0800 | 0.0798 | +0.1 |
| 2015-04-01 (reserved) | 8 / 12 | 0.0691 | 0.0508 | +18.3 |
| 2015-04-10 (reserved) | 18 / 30 | 0.1117 | 0.0941 | +17.7 |
| 2016-05-12 (reserved) | 12 / 18 | 0.0125 | 0.0440 | −31.4 |
| 2016-05-13 (reserved) | 1 / 1 | 0.1423 | 0.1222 | +20.1 |

- On development dates overlap was *worse* than near on four of six dates with both groups (+0.1 to +62.3 ms) and better on two (−20.7 and −18.4 ms).
- **Without 2015-03-02** the development difference is **+0.8 ms**: the pooled −8.1 ms depends on that one date (198 / 235 pairs remaining).

The paper's 0.099 s is a **mean**, while the headline contrast above is a median; the two are not the same statistic. On the development dates the means are 0.120 s for overlap and 0.132 s for near, close to the paper's figures but not a reproduction of its contrast. Values near 0.099–0.13 s appear everywhere nearby:

- Any cross-role same-type pair within 10 s (n = 2,020): median **0.0983 s**.
- All same-tag cross-role same-type pairs (n = 163,980): median **0.1436 s**.
- Own previous coda: **0.020–0.034 s**, three to four times closer than any cross-role comparison.
- Residual correlation after removing each role's own recent median: 0.44 / 0.30 / 0.34 (development overlap/near/far), 0.44 / 0.47 / 0.35 (reserved), so shared drift is present at all three distances.

Overlap-specific matching was not detected. Duration similarity is set by time proximity and by a whale's own recent duration; the 0.099 vs 0.129 s contrast does not separate overlap imitation from those. On the development dates the interval still allows an overlap advantage of about 16 ms, and the reserved split is inconclusive rather than negative.

**Counterexamples.** Per-tag medians are in the [per-tag table](../../experiments/rubato-overlap-by-tag.csv); the date table above shows the disagreement is not concentrated in one recording.

**What would change the answer.** An overlap advantage of at least 10 ms with p < 0.01. The development dates did not detect it; their date bootstrap still allows an advantage of about 16 ms. The reserved dates have 39 overlap pairs, below the plan's 40-pair minimum, so that split is **inconclusive** (not a failed check); its 61 near pairs meet the minimum. A new recording set with at least 40 overlap pairs would settle it.

## Limits

- Role numbers are local to a deployment and may pool two whales; this is not an identity claim and roles cannot be matched across tags.
- Only the five-click rhythm class is tested; other coda types are not.
- This is a matching analysis, not a forecast: when B overlaps A, A's total duration is not available at B's start. [T-34](https://github.com/DenisSergeevitch/whales2human/pull/34) is the forecast-side test of tempo following.
- The reserved dates were already used by other questions, so they are a one-time check, not a clean holdout. Same recordings as the source paper: a reanalysis, not a biological replication.
- The disputed-credit screen is conservative: it flags a coda only when two tags of the same day both credit it to role 1 with matching gaps; it cannot tell which credit is wrong.

## Review correction (2026-12-22)

After the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/177#pullrequestreview-6431768340) (CHANGES_REQUESTED). The frozen numbers are preserved below for audit; the corrected run is the one reported above.

- **Strict later starts.** The first version admitted tied starts (rows 1999–2000 of sw090a, 3020–3021 and 3073–3074 of sw100b). The definition is "later start"; ties are now excluded and counted.
- **Disputed focal credits.** The first version did not screen cross-tag double credits of role 1. 109 rows are flagged and 26 pairs dropped (6 overlap, 2 near, 18 far, all sw090a/sw090b on 2015-03-31).
- **Date grouping.** The within-tag bootstrap treated the two tags of one date as independent. Uncertainty is now resampled by date; the tag-level CI and the date-level CI are reported side by side, and leave-one-date-out is shown.
- **Effect of the correction on the headline.** Development: −8.7 ms (311/427/1,074) before → −8.1 ms (304/425/1,056) after. Without 2015-03-02 the first version gave −0.52 ms and the corrected version +0.8 ms. The verdict is unchanged; the point estimate is smaller and clearly carried by one date.
- **Independent recount.** The second script ([rubato_overlap_check.py](../../experiments/rubato_overlap_check.py)) re-implemented both screens from the description and matches every count, median and mean; it exits non-zero on any mismatch.

After the second [review](https://github.com/DenisSergeevitch/whales2human/pull/177#pullrequestreview-6460327988) (CHANGES_REQUESTED, 22 Dec):

- **Inconclusive, not failed.** The reserved split has 39 overlap pairs, below the plan's 40-pair minimum, so it is labelled inconclusive there, in `LOG.md` and in `DISCOVERY_REVIEWS.md`.
- **Means beside medians.** The claim that our value reproduces the paper's 0.099 s is removed: that figure is a mean, ours a median. Means are now reported beside medians, with the mean permutation test added to the script (−12.4 ms development, p = 0.097 / 0.095).

## Reproduce

```sh
python3 -I experiments/rubato_overlap.py --dominica "$D/S01/sperm-whale-dialogues.csv" --split dev
python3 -I experiments/rubato_overlap.py --dominica "$D/S01/sperm-whale-dialogues.csv" --split reserved
python3 -I experiments/rubato_overlap.py --dominica "$D/S01/sperm-whale-dialogues.csv" --split all --csv experiments/rubato-overlap-by-tag.csv
python3 -I experiments/rubato_overlap_check.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

[Plan](../../experiments/rubato-overlap-plan.md) · [Script](../../experiments/rubato_overlap.py) · [Independent recount](../../experiments/rubato_overlap_check.py) · [Per-tag table](../../experiments/rubato-overlap-by-tag.csv) · [Shared rhythm](../current/shared-rhythm.md) · [PR #177](https://github.com/DenisSergeevitch/whales2human/pull/177)
