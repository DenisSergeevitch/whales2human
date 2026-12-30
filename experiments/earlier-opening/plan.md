# Does an earlier repeat predict which whale clicks next?

T02 · @ivan-magda with OpenAI Codex · 29 December 2026 · exploratory audit before scoring

**Closest result.** On the same 14 Dominica dates as [#1498](../../theories/current/bout-opening-repeat.md), an earlier repeat should still beat the current one at predicting the next marked role if its advantage reflects information already available, even when we forbid circular wrap, retain episodes with constant cues and give both models the gaps that define both repeats.

A coda is a short series of clicks. [@SeiOkami](https://github.com/DenisSergeevitch/whales2human/pull/1498) found a small gain from knowing if A repeated the opening of its last coda. On 188 selected cases the preceding indicator did better (+.011735 against +.007332). The [original control](../bout_opening_repeat.py) explicitly uses an offline rotation. The first forecast in each group takes its “previous” indicator from the future. Group membership also depends on eventual variation. Finally, the history model already sees the intervals behind the current indicator but can lack those behind the earlier one. We test whether the comparison in [shared rhythm](../../theories/current/shared-rhythm.md) holds with these asymmetries removed. We keep the original rotation and verdict intact.

Read the published scores, code, earlier failures, [log](../../LOG.md), source and encounter registers, open PRs and [data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062). Checked input digests. No new score yet. [#110](https://github.com/DenisSergeevitch/whales2human/pull/110) tests repeated five-click calls. [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) and [#5019](https://github.com/DenisSergeevitch/whales2human/pull/5019) examine annotation faults. [#3754](../../theories/current/overdue-repeat.md) asked about any return after an apparent missed turn. [#2611](../forecast-peeks/README.md) found no future dependence in #1498's 349 current-issue inputs. Here we check its separate control. This audit can resolve which contrasts depend on future information or unequal history. It cannot exclude a response, pass a new progress check or reopen pause or joining.

## Reused views

Use all marked sections, no reserved dates or tuning. One held date per fold, the rest for training, as in #1498. Each row stays together with any excerpts, S06 sensor views and S01 or S28V reannotations. [Register](../../tools/encounters.csv) dates below check the modal date assignment. The last seven are spent and the first seven previously analyzed. Repeated individuals (including FORK on 078a, 085a and 090b) preclude independent-whale inference.

| Date | Tags after sw |
| --- | --- |
| 2014-04-16 | 106a, 106b |
| 2014-04-24 | 114a, 114b |
| 2014-04-29 | 119a, 119b |
| 2015-03-02 | 061b |
| 2015-03-19 | 078a, 078b, 078c |
| 2015-03-26 | 085a |
| 2015-03-31 | 090a, 090b |
| 2015-04-01 | 091a, 091b |
| 2015-04-07 | 097a |
| 2015-04-10 | 100a, 100b |
| 2016-04-12 | 103a |
| 2016-04-24 | 115b |
| 2016-05-12 | 133a, 133b |
| 2016-05-13 | 134a |

Verify these SHA-256 hashes. Store locally outside the repository. Separate table terms unclear. Credit DSWP for field recordings and annotations.

- Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment), [retag.csv](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- Sharma et al., Project CETI and DSWP, [S01](../../SOURCES.md#s01-dominica-dialogues), [DominicaCodas.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv), `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, and [sperm-whale-dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.

## Reproduce the decisions

Follow [the original plan](../bout-opening-repeat-plan.md) and [implementation](../bout_opening_repeat.py) (SHA-256 `609ed93ef87585e2f5b5b3731d66195aeda0ca96d050c4bd63f1131054d993c7`). Times are seconds on one tag, no offset. Use tolerance 1e−9 on time and ratio bounds as below. File header is line 1.

1. Assign each S19A tag the unique modal S01 historical date from codaNUM2018 matches. Restore sw061b00 using the unique S01 dialogue REC for the same tag prefix and exact decimal TsTo. Stop on ambiguity. Within tag and REC order by TsTo then line. Clicks start at TsTo, accumulate up to nClicks−1 positive ICI values in order (40 stored), stop at the first nonpositive. Treat incomplete endings as infinite.
2. B is Focal 1, role 1. A is Focal 0, Whale >1, local to tag, REC and Bout. Missing or conflicting roles are unknown. Flag both focal credits on different tags the same day if nClicks agrees and all 40 stored gaps differ by at most .002 s including tolerance (blank = 0). Require exactly one distinct nonempty focal IDN on the tag. These are retrospective metadata.
3. For each A with a Bout and three marked clicks, issue at third click + .100. Reject any other start from A's start through issue inclusive, across Bouts. Earlier history uses only this Bout before A starts. Require the latest same-role A's third mark before this start and two B starts during the last 60 s to issue, with distinct times and the latest B finished before A starts (strict inequalities by more than tolerance). Exclude disputed histories among these three, and disputed or unknown roles in the preceding 30 s. Reject any of either A's first three clicks within .002 s of any other row's click in this section through issue. Repeat = 1 if both opening gaps lie between .8 and 1.25 times their respective earlier gaps inclusive (±1e−9 s).
4. Score the first start strictly after issue in this section if within four seconds inclusive, in the same Bout, uncontested, assigned and unique (ties within tolerance). Score 1 for B, 0 for another known role. Otherwise keep as unknown, never infer silence or skip to a later outcome. Retain **all issued** rows when looking up a previous cue, including those with unknown outcomes. The earlier outcome is never a feature.
5. History uses natural logs of A's first two gaps and the corresponding two from its prior opening. Take log(1+x) of seconds since prior A start, B recency, last B start interval, absolute difference between the latter two, B and other known role counts over 10 and 30 s including A, consecutive same-role run length through A, within-Bout row rank starting at 1 and age since first start, all as of issue. Add indicators that the immediately prior start was this A or B.

Role assignments, Bout boundaries and duplicate flags are held fixed. They may use later information. We test time order of the indicators conditional on this catalogue. Sample rates, clock drift, filtering delay, echoes, masking, travel times and tag attachment are unverified here. We have no independent arrival times at B. Unknown clock errors could reverse close arrivals. A role may pool whales. No cross-tag ordering or claim of hearing.

## Change one assumption at a time

Group issues by tag, REC, Bout and A role, in source time order. Verify strictly increasing issue times. In each comparison refit on its scored rows, with the same rows and baseline for all three models (history alone, history + current repeat, history + earlier repeat). The outcome plays no part in selecting the earlier cue. Check that truncating the issued stream at each decision leaves the earlier index unchanged.

1. Reproduce 486 issues, 349 scores and the original .000417 gain. Reproduce 188 scores in groups with both repeat values among all issues, using adjacent circular shifts in each direction. The following shift gained .000634. Stop on count discrepancies or disagreement beyond .000001 Brier. Split the earlier minus current advantage, keeping these fits and date denominators fixed, by first versus subsequent issues and changed versus identical indicators.
2. Remove first issues. For the earlier cue take the immediately preceding **issued** indicator, never the group's last one at its beginning. Keep the variation screen for this intermediate diagnostic.
3. Drop the variation screen as well. A group with two issued forecasts now qualifies at the second even if its indicator never changes.
4. **Primary comparison.** Keep step 3's rows. Give the baseline the previous issue's four log gaps (the first four history fields) as well as the current four. Retain shared values in their two positions even when openings overlap. Include log(1 + elapsed seconds between issues). This compares the two binary summaries after supplying the raw information for both. Also test adding earlier on top of current and report the number of misses (predict B at probability ≥ .5).

Use the [original fit](../bout_opening_repeat.py). Minimize logistic loss with each training date weighted one, divided equally over its rows, plus half the sum of squared slopes. Center and scale by weighted training mean and population SD (replace SD < 1e−12 by one). Free intercept. Newton from zero, at most 40 steps, stop after max absolute step < 1e−10, clip logits to ±30 for probabilities. Require two classes in training and at least two dates, otherwise mark comparison unsupported. Score mean squared probability error (Brier) per held date, then average dates equally. Positive gain = lower loss. No fitted parameter uses the test date.

**Prediction and failure.** The earlier indicator will reduce loss versus both history alone and history plus current in separate comparisons (earlier model versus each). The target is the sign of this published ranking. A tie or loss against either defeats it here. Require at least three dates each containing both earlier values and both outcomes as in #1498, else inconclusive. Refit leaving each date out entirely, including 2 March 2015. Report range and flag sign changes. Give descriptive 2.5% and 97.5% NumPy linear quantiles of 10,000 means resampled from the fixed chronological date differences with replacement (default_rng(1498), sample size = date count). Folds share training data.

Try to break a surviving advantage. Separately restrict the primary test to pairs where **both** issued rows pass #1498's source check (at least two positive stored pulse intervals per side, A first three and latest B up to 40, medians differing by > .10 ms + 1e−9). Never bridge an excluded issue. Also compare previous with following repeat on the identical interior rows of step 3 with a next issue, without wrap, using step 3 history. This is an offline control for episode structure. The next issue can depend on the outcome. A reversal with a date removed or pulse screening, or an equal or larger gain for the following cue, leaves the timing interpretation unresolved.

**Catalogue sensitivity.** For comparability the main audit scores #1498's original labels, including doubtful records. Following the [fault list](../../tools/known-faults.md), separately drop pairs from sw106a with issue + 4 ≥ 30,625 s ([possible release](../tag-off/late-codas.md)). Then also drop pairs where either issue's cue, its three history locators (prior A and two B starts) or the current target is in either line column (line, other_line) of an S19A link in [@lemonleks's #3074](../../tools/coda-pairs.md), including partial links. Use the bundled tools/coda-pairs.csv, SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`. Refit step 4 after each restriction without relinking. This deliberately discards even correctly assigned second views. Flag a reversal. The absolute clock errors logged for seven tags do not affect within-section elapsed times. Gaps in the tag clocks and missing marks can still distort the ordering or elapsed intervals.

Run `python -I experiments/earlier-opening/score.py DATA` with the three filenames above in DATA. Include a local --rows listing of all outcomes, exclusions from the comparison, predictions and errors by source line, and independently check the decisive count and fits. Seek new synchronized, localized pairs with movement histories and known coverage before a listener test.

## 29 December, after the main score

The earlier gain remained larger on 156 nonfirst cases in varying groups, but it fell behind when we included 107 cases from constant groups. Those added indicators agree by definition. Did refitting on more training cases reverse the order, or did the mix of evaluation cases do it?

Keep the step 3 fits. Compute current loss minus earlier loss, first on the original 156, then all step 3 rows on those same dates, then all 263. Average by date each time. This path changes training, then within-date evaluation, then date coverage. Compare the first result with step 2, printing contributions to the change from each shared date. No new forecast. As a sensitivity to very small dates, also pool all 263 errors of each primary model without changing its training weights. Keep the planned decision unchanged and stop after this accounting.
