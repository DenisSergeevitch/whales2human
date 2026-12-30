# T-4258 · Quick runs with a drop in usual clicks versus quiet stops

@SeiOkami with Codex · [#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668) · 2026-12-29 · Exploratory reuse of [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258).

A neighbour's bearing slope changed by **−0.293 degrees/min** around a quick run with a drop in ordinary clicks and **+0.017 degrees/min** around a quiet stop, with equal weight to each of 15 UTC dates. Positive slopes point toward the source track. The difference was **−0.309 degrees/min** (descriptive 95% whole-date bootstrap interval **−0.915 to +0.364**). The interval includes the planned +0.33 benchmark, so the matched comparison is unresolved. This is a new comparison on the same encounters as the parent result.

The 808 quick-run and 867 silent-stop rows yielded 331 and 794 eligible rows, respectively. The screens removed 46 quick-run and 73 quiet-stop rows outside Blake Escarpment and 431 Blake quick-run rows without the required decline in usual clicks. Of 35 eligible dates, 15 furnished 57 matched cue comparisons. The matching graph contained 263 candidate edges from 94 quick-run and 169 quiet-stop rows. The remaining 20 dates had no match. The equal-date mean pre-cue slope gap was +0.004 degrees/min. No match shared a recording, so recorder, date, geometry and pre-cue slope control some common context while changes between recordings and different tracks can still account for differences.

Six of 15 date means favoured the quick run. The other nine were 2018-11-25, 2018-11-29, 2018-12-18, 2019-04-10, 2019-10-03, 2019-10-04, 2019-10-30, 2019-11-02 and 2019-11-05. No date had zero contrast. Each date omission gave a negative comparison (−0.543 to −0.178 degrees/min). There were three dates tied for the largest match count at eight each. Omitting them one at a time gave −0.291, −0.394 and −0.239 degrees/min (2019-10-03, 2019-10-31 and 2019-11-05). Clipping the slopes at ±5 degrees/min gave −0.309 (−0.914 to +0.364). Both pairs in a comparison had map estimates within 1 km in just 1/57 matches. This single comparison cannot give an interval informative about other close pairs.

The input comes from the corrected T-2986 lander tables and the #4066 quick-run labels reused by #4258. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) credits University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI. Track B was followed on both sides of each anchor, but tracking and classification remain imperfect. A detected drop can reflect orientation or signal loss. Recorder bearings give no direct measurement of heading or sound arrival at B. A next test needs independent close pairs with human-marked buzzes and quiet stops, measured headings and verified arrival times.

### Reviewer sensitivity

We reproduced [@cheack's one-factor sensitivity](https://github.com/DenisSergeevitch/whales2human/pull/4668#issuecomment-8178070828) with the original ordering and date weights. Prior-slope calipers of 0.25, 1 and 2 degrees/min gave excesses of −0.241, −0.038 and +0.076 degrees/min (44/13, 70/15 and 82/15 matches/dates). Bearing-separation calipers of 7.5° and 30° gave −0.363 and −0.070 (47/14 and 70/16). The original calipers allowed zero within-recording candidates. The widest slope caliper allowed three and selected one. Averaging all eligible candidate edges per quick run at the original calipers, then weighting runs equally within date and dates equally, gave −0.247 across 65 runs on 15 dates. This allows quiet stops to contribute to multiple runs. All descriptive 95% whole-date intervals included zero. The 7.5° sensitivity and the run average put the upper end at +0.314 and +0.315 degrees/min, respectively. Those post-score checks use different matches or weights. The planned comparison remains unresolved at +0.33 degrees/min.

## Replay

Run from the repository root with Python 3 and Git. The original table is read from the Git object pinned in the [plan](plan.md) and checked against its SHA-256. No downloads or manual labels are required.

```sh
python -I experiments/buzz-cessation-matched-bearing-break/score.py
python -I experiments/buzz-cessation-matched-bearing-break/check.py
python -I experiments/buzz-cessation-matched-bearing-break/followup.py
```

The scorer reproduces the [aggregate result](result.json). The checker builds the match with a SQLite join and uniqueness constraints, checks every selected pair against the scorer, and independently recalculates date summaries, omission estimates, interval and verdict. Expect `CHECK PASS: 57 matches / 15 dates; unresolved`.

The [sensitivity replay](followup.py) checks the same input digest and prints match and date counts, descriptive intervals and within-recording support for each setting.
