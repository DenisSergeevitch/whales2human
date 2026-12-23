# T-1034 · Does an ornament precede a change in chorusing, once position is held fixed?

**Pooled over dates, yes, and only after the ornament, not before. Inside one recording date it is not established.** Sharma et al. (2024) report that a coda with an extra final click is followed by a change in chorusing more often than other codas (odds ratio 1.56). The count reproduces exactly. It is not explained by where ornaments sit in an exchange: with position and the coda's own overlap state held fixed, 93 ornamented codas are followed by a change against 79.9 expected (odds ratio 1.58; p = 0.029 once the permutation repeats the whole selection rule, 0.019 as first scored). The same test run backwards in time finds nothing (86 against 85.3, p = 0.99). Those strata let the shuffle move a label from one date to another. With the date added to the strata, 93 compares with 86.5 expected (odds ratio 1.29, p = 0.26), and with the deployment added, 88.7 (1.19, p = 0.44). [Post hoc, after review](#within-a-date-the-excess-is-not-established).

**As a second whale's response, not yet.** The published test never checks who makes the change. When a "pair" must be two different whales, the excess shrinks to 86 against 78.4 (p = 0.16). It is also absent on the six later dates, loses significance without 2 March 2015, and depends on a label file that the paper's own definition does not regenerate.

**Not the first test of this claim here.** [#115](https://github.com/DenisSergeevitch/whales2human/pull/115) by @vdor, opened a day earlier, already reproduced the published counts and tested position; the plan for this page wrongly said no pull request had. See [Corrections after review](#corrections-after-review).

Exploratory reanalysis of the recordings the paper used · [plan](../../experiments/ornament-change-plan.md) frozen in `c74cb53`, scorer in `2c1bbce`, both before any ornament statistic was computed here · @sergey-nechaev · [#1034](https://github.com/DenisSergeevitch/whales2human/pull/1034)

## The claim

> "Compared to unornamented codas, ornamented codas from the leading whale are disproportionately succeeded by a change in chorusing behaviour from the following whale (Fisher's exact test, two-sided, odds ratio 1.56, p = 0.009)." — Sharma et al. 2024, [S01](../../SOURCES.md#s01-dominica-dialogues)

This is the one published result with the form this repository looks for: a specific sound, then a change in another whale's behaviour. The same section reports that ornaments sit at the beginning and end of call sequences, where chorusing starts and stops whatever is called. That is the rival tested here.

## What the published test computes

Read from the authors' notebook as text; nothing was executed.

- **Block:** consecutive rows of one deployment with less than 12 s between starts. There are 254.
- **Flag:** two consecutive codas that start less than 2 s apart are both flagged 1. Whale identity is not used.
- **Change after a coda:** the opposite flag occurs among the next four codas, the block's final coda excluded, **or the coda is the last of its block**.
- **Comparison:** 150 ornamented codas against 2,985 others that have no ornament within four positions.

So the test names no leading or following whale, and every block-final coda counts as a change.

## Result

| Step | Ornamented | Others | Odds ratio | p |
| --- | --- | --- | --- | --- |
| R0 · published test, reproduced | 93/150 | 1,524/2,985 | 1.56 | 0.0094 |
| C1 · block-final codas removed | 78/135 | 1,340/2,801 | 1.49 | 0.027 |
| **C2 · position and own flag held fixed** | **93 vs 79.9 expected** | | **1.58** | **0.019** |
| C3 · the same test backwards in time | 86 vs 85.3 expected | | 1.02 | 0.93 |

R0 matches the notebook count for count, including both position tables (41/594/100/2,893 and 37/598/104/2,889). Ornaments are block-final more often than other codas (10.0% against 6.2%), but removing those codas changes little.

C2 permutes the ornament label 10,000 times within ten strata: five position classes (first, positions 1–3, middle, the four before the last, last) by the coda's own flag. The excess sits mid-block. After an unpaired ornamented coda there, a pair appears within four codas in **20 of 22** cases against 318 of 486 for other codas. After a paired one, pairing stops in 29 of 45 against 634 of 1,192.

**Frozen reading: survives.** The plan required C2 above 1 at p < 0.05 and C3 at p ≥ 0.05. Under the plan's strata, position does not account for the published result, and the association runs forward in time. The frozen p values in this table are not calibrated for the whole selection rule; the repaired ones are in the next section and give the same reading. **The plan's strata do not hold the date fixed.** When they do, the excess is no longer distinguishable from chance ([below](#within-a-date-the-excess-is-not-established)), so the frozen reading says that position does not explain the pooled result, not that the excess exists within recordings.

## Corrections after review

Added after review of [#1034](https://github.com/DenisSergeevitch/whales2human/pull/1034). The frozen scorer and its output are unchanged; [review script](../../experiments/ornament_change_review.py).

**The C2 permutation did not test the stated null** (found by @RenatBogdanov). The published rule drops an unornamented coda that has an ornament within four positions. The frozen step C2 applied that rule with the observed labels and then shuffled the labels inside the set it had already chosen, so which codas were in the set depended on the labels being shuffled. Two repairs, both run after the result was known:

| | Forward | Backwards |
| --- | --- | --- |
| C2 and C3 as frozen | 93 vs 79.9, p 0.019 | 86 vs 85.3, p 0.93 |
| **B · labels shuffled over every coda, exclusion redone in each of 10,000 shuffles** | 93 vs 79.9; shuffled excess averages +0.3, 95% −11.1 to +12.0; **p 0.029** | 86 vs 85.3, p 0.99 |
| **A · every unornamented coda compared, no exclusion** | 93 vs 81.4, odds ratio 1.49, **p 0.034** | 86 vs 86.6, p 0.92 |

The selection moved the null very little (an average excess of +0.3 codas), and the reading under the frozen rule is the same with either repair. The evidence is weaker than first reported: p near 0.03, not 0.019. The same repairs on the other rows:

| | B forward | A forward |
| --- | --- | --- |
| Two roles required (C6) | 86 vs 78.4, p 0.23 | 86 vs 79.8, p 0.28 |
| Seven development dates | 81 vs 67.4, p 0.015 | 81 vs 68.6, p 0.014 |
| Without 2 March 2015 | 48 vs 41.4, p 0.13 | 48 vs 42.4, p 0.18 |

Backwards, none of these is below p = 0.5. On the synthetic worlds of the section below, repair A reads "survives" in 6 of 200 worlds with ornaments and switches at block edges and no link, 2 of 200 with smooth edges, 191 of 200 with a planted effect and 0 of 200 with unstable stretches. Repair B was not calibrated on synthetic worlds.

### Within a date the excess is not established

Found by the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/1034#pullrequestreview-6453536789) and recomputed here after the result was known. The ten frozen strata are position by own flag. A shuffle inside them can move an ornament label from one date to another, and dates differ both in how often ornaments occur and in how often chorusing changes.

| Strata | Forward | Odds ratio | p, exclusion redone | p, as the frozen step | Backwards |
| --- | --- | ---: | ---: | ---: | --- |
| Position × own flag (frozen) | 93 vs 79.9 | 1.58 | 0.029 | 0.019 | 86 vs 85.3, p 0.99 |
| **× recording date** (124 strata) | **93 vs 86.5** | **1.29** | **0.26** | 0.21 | 86 vs 89.0, p 0.53 |
| **× deployment** (196 strata) | **93 vs 88.7** | **1.19** | **0.44** | 0.41 | 86 vs 89.3, p 0.45 |

About half of the pooled excess (13.1 codas) is a difference between dates. What remains inside a date (6.5 codas) or a deployment (4.3) points the same way and cannot be told from chance. Finer strata also leave fewer comparisons, so this does not show the excess is absent within recordings. It shows it is not established there.

**Priority.** The plan says no page or open pull request here had tested the claim. That was wrong. [#115](https://github.com/DenisSergeevitch/whales2human/pull/115) (@vdor, opened 2026-12-20) had already reproduced 93/150 against 1,524/2,985 from the authors' labels and notebook, held position fixed with a different endpoint and strata (78 vs 64.7 expected, odds ratio 1.60, p = 0.016), found that two dates carry the excess and that a change made by another role is not significant (53 vs 46.9, p = 0.15). This page is a second, independent recount that reaches the same two conclusions with other strata; what it adds is the test run backwards in time and the label recomputation. The plan file keeps its original sentence, as frozen.

**Who makes the change** (reported by @abarsegov in review, not recomputed here). Keeping this page's strata, the excess of +13.1 changes splits into 0 at block ends, +17.8 first marked on the ornament's own role, +0.1 on another role by the end of the ornamented coda, and **−4.8 on another role later** (28 against 32.8 expected). [#392](https://github.com/DenisSergeevitch/whales2human/pull/392) (@9yocat-rgb) reports that of the 93 changes 15 are block ends and 48 first appear on the same role, and that a forecast of the other whale's return timing from extra clicks was unstable. [#116](https://github.com/DenisSergeevitch/whales2human/pull/116) (@crimeacs) audits the pairing step. **That does not show the change is made by the caller alone.** The [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/1034#pullrequestreview-6453536789) splits the +17.8 on the caller's role, not recomputed here: +7.7 comes from new pairs joined by a different role (20 against 12.3 expected), +3.7 from pairs within one role and +6.4 from pairing that stops. A flag on the caller's next coda can appear because another role joined it. What these counts support is narrower: **the change is first marked on the caller's role, and the responder is not identified.** [@abarsegov's plans, scripts and sensitivity results](https://github.com/abarsegov/whales2human/blob/1cf89ad51b87360890018612daacb1429a3ec02c/experiments/ornament-association.md).

## What it rests on

The plan fixed these four checks in advance and said they would not change the reading. They limit what the reading means.

**Two roles (C6).** Of 1,280 pairs of consecutive codas within 2 s, 42 are two codas from one role. Requiring two different roles gives 86/150 against 1,515/2,985 on the published test (odds ratio 1.30, p = 0.13) and 86 against 78.4 within strata (odds ratio 1.30, p = 0.16). Backwards: 81 against 84.0.

**Dates (C4).** Odds ratios within strata, for dates with at least five ornamented codas:

| Date | Ornamented | Observed vs expected | Odds ratio |
| --- | --- | --- | --- |
| 2014-04-16 | 14 | 10 vs 8.8 | 2.00 |
| 2015-03-02 | 67 | 45 vs 39.5 | 1.57 |
| 2015-03-19 | 15 | 10 vs 8.2 | 1.89 |
| 2015-03-26 | 14 | 9 vs 8.5 | 1.25 |
| 2015-03-31 | 12 | 5 vs 6.6 | 0.53 |
| 2015-04-01 | 7 | 4 vs 4.1 | 0.91 |
| 2016-05-12 | 5 | 2 vs 1.7 | 1.43 |

Five of seven are above 1; six dates have too few ornaments to say anything. The seven development dates give 81 against 67.4 (odds ratio 1.79, p = 0.006). The six later dates give 12 against 12.4 (odds ratio 0.92), with only 22 ornamented codas in informative strata. Keeping one deployment per date leaves 81 against 69.1 (odds ratio 1.67, p = 0.021), so second tags on a date are not what carries it.

**Labels (C5).** The paper defines an ornament as the final click of a coda with one more click than the nearest preceding or following coda within ten seconds. Applied to each role's own codas, that sentence marks 214 codas. Only 126 of them are among the authors' 151; 25 of theirs are not marked and 88 others are. With the recomputed labels the published test gives odds ratio 1.26 (p = 0.12), and the excess within strata is the same size forwards (119 against 107.4, p = 0.08) and backwards (125 against 113.9, p = 0.09). The result belongs to the authors' label file, which involved choices the paper does not state.

## Post hoc

Written after the frozen run; [script](../../experiments/ornament_change_posthoc.py). None of it changes the reading.

- **One date left out.** Without 2 March 2015, which holds 67 of the 150 ornamented codas: 48 against 41.4, odds ratio 1.49, p = 0.11. Without 19 March 2015: p = 0.057. Without any other date p stays below 0.05. The backwards test is null in all thirteen.
- **Which change.** A block ending: 10.0% of ornamented codas against 6.2% of others. A pair appearing: 22.7% against 17.0%. Pairing stopping: 29.3% against 27.9%. Most of the difference is pairs appearing and blocks ending.
- **Why 42 pairs matter.** An ornamented coda is itself a member of 5 of the 42 same-role pairs: 6.0% of their members, against 3.9% of all codas. Nine ornamented outcomes differ between the two flags (6.0%, against 2.0% of other codas); eight lose their change. In five of the nine the same-role pair ahead is the ornament's own caller. Part of the published excess is one role calling twice in quick succession near its own ornament, which is not a second whale changing anything. Whether those pairs are real double calls or two whales under one role label, the table cannot say.

## Does the control work?

On synthetic exchanges with a known rule, 200 worlds per rule:

| Rule planted | Published test flags | Stratified reading "survives" |
| --- | --- | --- |
| Ornaments and state switches both at block edges, no link | 200/200 | 7/200 |
| Both fall off smoothly from the edges, no link | 199/200 | 15/200 |
| Edges, plus an ornament makes the state switch next | 200/200 | 178/200 |
| Ornaments favour stretches where the state flips often | 200/200 | 0/200 (read as unstable stretch, 200/200) |

The published test cannot tell any of these apart. The stratified test with its mirror can, with a false "survives" rate of 3.5% when position effects are step-like and 7.5% when they are smooth, because five position classes are coarse.

## Limits

- **Same recordings as the paper.** This is a reanalysis. It checks a published analysis against a rival; it is not a replication and says nothing about other populations.
- **All 13 dates**, as in the paper. Six are spent in this repository ([F04](../failed/dive-state.md)); no setting was chosen on any date.
- **One coda is the unit of the published test.** Codas in one block are not independent. The date table is the fairer view, and it says five of seven.
- **A flag flip is an annotated timing event.** A recorder is not a listener, role labels are annotations, and a missing annotation is not silence.
- **p near 0.03 with a false-positive rate of a few percent on the synthetic rivals** is modest evidence. The frozen p = 0.019 was not calibrated for the whole selection rule (see the corrections above).
- **The two-sided permutation p** (distance from the permutation mean), the seed and the scored reading of the label sentence were fixed in the scorer commit, after the plan and before the run.
- **My hand-worked example in the self-test was wrong twice** before the scorer was committed: I had miscounted which codas the notebook's window admits. The code followed the notebook; the expectations were corrected. No threshold or definition changed.
- No discovery changes and no progress-bar check moves: a timing pattern on reused recordings.

## What a decisive test needs

1. **Two roles in the flag, fixed first.** Prediction: within position and state strata, more changes after an ornament (odds ratio above 1, p < 0.05), none before.
2. **A label rule that can be recomputed**, stated before the recordings are read. The nearest-neighbour reading used here is one candidate; it did not show a direction on these recordings.
3. **Recordings with roles that are not in S01**, enough for roughly 150 ornamented codas. The six later dates hold 25.
4. **The responder identified**: the change scored only when a role other than the caller starts or stops overlapping.

Until then, a forecast that uses ornaments on these recordings should report the two-role version beside the published one.

## Replay

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/ornament_change.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
python3 -I experiments/ornament_change_posthoc.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
python3 -I experiments/ornament_change.py --self-test --calibrate 200
python3 -I experiments/ornament_change_review.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
python3 -I experiments/ornament_change_review.py --calibrate 200
```

Fixed seeds, standard library only; a few seconds, a few seconds, and about a minute and a half. The label file is a pickle and is never unpickled: the scorer walks its opcode stream and accepts only a flat list of 0 and 1.

[Plan](../../experiments/ornament-change-plan.md) · [Replay](../../experiments/README.md#ornaments-and-chorus-change) · [Log](../../LOG.md) · [Source](../../SOURCES.md#s01-dominica-dialogues)
