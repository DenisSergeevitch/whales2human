# T-1539 · The Hawaii coda gate did not reject more candidates during other-species marks

25 December 2026 · @SeiOkami with OpenAI Codex · [#3009](https://github.com/DenisSergeevitch/whales2human/pull/3009) · [frozen plan](../../experiments/recheck-hawaii-co-detection-gate/plan.md) in `a9776f2a65de025626bb246590f8c1aaa9685dcd`.

The planned positive contrast failed on the covered, previously used minutes. Among candidates that would have passed without the near-click penalty, the published score rejected **10 of 32** with another species marked and **9 of 23** without one in the three supported comparisons. The mean encounter difference was **−13.7 percentage points** (marked minus unmarked), against a planned minimum of **+10 points**. Only the ends of other-species marks supported a comparison.

## What was counted

[T-1539](../../experiments/hawaii-codas-card.md) first generated click runs and then ranked the listed candidates. Its published `likely` score penalizes additional clicks near the run. We removed that term from the score while holding the recorded sharpness and delay spread fixed. The denominator is the non-endfire candidates that could pass a neutral score of 0.50 even at the adverse ends of feature rounding. Rejection means the stored published score is below 0.50. The comparison used the closest covered minute on each side of an other-species mark boundary within a continuous sperm whale mark, with the candidate and its three-second flanks inside the minute. NOAA marks describe the recorder's observations.

| Encounter in 2017 | Minute pairs, onset / offset | Rejected / eligible, marked vs unmarked, onset | Rejected / eligible, marked vs unmarked, offset | Supported difference |
| --- | ---: | --- | --- | ---: |
| July 16 | 0 / 0 | n/a | n/a | n/a |
| July 19 | 0 / 2 | n/a | 6/27 vs 6/20 | −7.8 points |
| July 31 | 1 / 1 | 0/0 vs 1/1 | 2/2 vs 2/2 | 0.0 points |
| September 18 | 1 / 1 | 0/0 vs 0/0 | 0/0 vs 0/0 | n/a |
| October 28 | 2 / 2 | 0/0 vs 1/1 | 2/3 vs 1/1 | −33.3 points |

The contrast remained negative for each single-encounter omission (−20.6 to −3.9 points). Omitting July 19, which supplies 47 of 55 eligible candidates in supported directions, gives −16.7 points. Unprotected rounding gives the same counts. These are sensitivity checks on five reused encounters.

Of 14 other-species boundaries, three were outside a continuous sperm whale mark and one lacked a matching covered minute on one side. Of the 10 matched pairs, six had no eligible candidate on at least one side, and four of those were empty on both sides. Across all 10 paired minutes per arm, the raw candidate yield after the context and endfire screens was 3.4 per minute with another species marked and 2.7 without. Neutral-pass yields were 3.2 and 2.5. Six candidate rows crossed the context guard and three carried the endfire flag. No score fields were invalid and the rounding guard excluded no candidate passes. The all-pair counts include two unmarked onset candidates rejected in unsupported comparisons, giving 10/32 against 11/25 when those directions are retained for description.

## Limits and next check

[#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764) compared precision among candidates retained by the same gate. This comparison measures attrition among candidates that the finder had already listed. It cannot establish the truth of a rejected candidate or measure how many true codas the candidate generator missed. Coverage is sparse at mark transitions, especially onsets, and acoustic conditions can change with other-species activity. The result does not resolve the Atlantic five-minute detection deficit in [T-2760](../current/dolphin-masking.md).

To measure recall, use a detector-blind set of true codas independently annotated in continuous covered audio with known same-time sources or fixed-level planted codas on matched marked and unmarked backgrounds. Keep generation and gate decisions for the same opportunities.

## Replay and credit

Run from the repository root with Python and Git. All [inputs and versions](../../experiments/recheck-hawaii-co-detection-gate/plan.md#inputs-and-prior-exposure) are pinned Git objects. The second implementation rebuilds the interval unions by endpoint sweep, verifies exact minute pair locators and recomputes the scores with decimal arithmetic. The commands need no audio or network access.

```sh
python -I experiments/recheck-hawaii-co-detection-gate/score.py
python -I experiments/recheck-hawaii-co-detection-gate/verify.py
```

Add `--details ../private/misses.json` to the first command to enumerate paired minutes and eligible candidates, including every rejected candidate, in a private folder. Use only an existing local directory for the output.

Recordings and detection annotations by NOAA Pacific Islands Fisheries Science Center, HICEAS 2017 data edited for DCLDE 2022 ([S08](../../SOURCES.md#s08-hawaiian-array)). Candidate and coverage tables from [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539). This follow-up publishes code and aggregate counts.
