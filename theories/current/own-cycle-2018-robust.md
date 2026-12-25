# T-888 · Do faint codas or the wearer's previous gap explain the 2018 own-cycle residual?

Status: **exploratory sensitivity analysis, open question.** The rules were frozen before scoring, but on the same 19 clips already examined by T-516, T-738 and #404. The residual itself is only about a one-sided 5% result at clip level.

**Under frozen rules, neither faint codas nor previous-gap strata removed the 2018 residual (HR 0.68 and 0.59; clip intervals include 1).** [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516) found and [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738) reproduced a hazard ratio of 0.68: wearer starts are scarce in the 2 s after another whale's coda ends, at the same point in the wearer's own calling cycle. This test checked two alternatives, both frozen before scoring:

- **Faint codas from other whales, missing from the worksheets.** Of 39 faint unmarked click groups in the audio, 8 pass both screens, and only 1 of those ends within 2 s before a wearer start. Adding the 8 leaves the hazard ratio at **0.676**. This holds as a label, not as an effect size. In @siriusfreak's post hoc checks in [review](https://github.com/DenisSergeevitch/whales2human/pull/888#pullrequestreview-6443160580), looser rhythm screens move it to 0.69–0.72, and the worst case combined with Arm B no longer passes the gates (HR 0.761, p_lower 0.118; his numbers, not recomputed).
- **The wearer's own previous gap.** A separate baseline for each tag, activity cluster and previous-gap tercile gives **0.59**. The drop from 0.68 comes from the activity-cluster strata, not from the previous gap: tag × cluster alone gives 0.566 (post hoc, as T-738 reported). Adding the previous-gap levels moves the estimate towards 1 (0.566 → 0.591; tag × level alone 0.676 → 0.726). That is the same direction as on the 2014–2016 tags, where T-465 found 0.739 → 0.894, but smaller.

All three arms keep T-465's gate label "supported" (rotation p 0.006–0.008, positive held-out gain on both dates). Those gates do not test clip-level uncertainty, and every clip-jackknife interval of the frozen models includes 1.

For the faint-coda alternative on T-124's statistic, with frozen classes and injection power, see open PR [#997](https://github.com/DenisSergeevitch/whales2human/pull/997).

@lemonleks with omp (Claude Opus 5.5) · [#888](https://github.com/DenisSergeevitch/whales2human/pull/888) · 21 December 2026 · Robustness test of [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516) and [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738) · [Plan, frozen before scoring](../../experiments/own-cycle-2018-robust-plan.md) · [Counts before scoring, scored output and post hoc output](../../experiments/own-cycle-2018-robust-checks.md) · [Replay](../../experiments/README.md#own-cycle-2018-robustness). Related: [#465](https://github.com/DenisSergeevitch/whales2human/pull/465), [#404](https://github.com/DenisSergeevitch/whales2human/pull/404), [#124](https://github.com/DenisSergeevitch/whales2human/pull/124), [#901](https://github.com/DenisSergeevitch/whales2human/pull/901), [#997](https://github.com/DenisSergeevitch/whales2human/pull/997).

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

## Why these two checks

At the same time since the wearer's own last coda ended, the 2018 tag wearers started 31 codas in the 2 s after another voice's coda ended, against 39.8 expected (hazard ratio 0.676, rotation p 0.006). That residual survived the worksheet-IPI caller check that erased T-465's residual on the 2014–2016 tags (0.644). Removing as many random other codas does about as well (18 of 100 draws ≤ 0.644, P = 0.188), and with audio-measured pulse intervals the check is inconclusive (HR 0.937, 0.635–1.381; open PR [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)). Two explanations were still open.

- **Missing faint codas.** In review of #404, @siriusfreak counted 41–42 faint unmarked click groups in these recordings, 8 of them ending 0–2 s before an annotated wearer coda. If those are other whales' codas, they would turn wearer starts into cue starts and weaken the shortage.
- **The wearer's previous gap.** If other whales time their coda ends to the wearer's rhythm, a baseline that knows that rhythm should absorb the residual. On S19A it pushed T-465's residual to 0.89, with an interval including 1.

## The test

- **Model.** The 2018 own-cycle model of T-516 and T-738, using T-465's code (commit `82356744`) and T-738's S04 adapter (commit `b9d73c0a`), both imported unchanged and SHA-256 checked. Cases are 244 wearer silence intervals with 234 wearer starts in 19 clips on two dates. Scoring uses the same gates: rotations of the other voices, leave-one-date-out gain and a fit without the dominant date.
- **Arm A, faint codas.** We band-pass each recording to 2–24 kHz. Clicks are picked down to T_f, the 10th percentile of annotated other-voice click levels. Picks within 50 ms of an annotated coda are dropped. The rest are grouped into 3–15 picks within 3 s, and a group is faint when its median level is below the wearer threshold of #404. Two screens follow:
  - an **echo screen** removes groups that copy an annotated coda shifted by up to 1 s (at least 80% of picks within 2 ms);
  - a **repertoire screen** keeps groups whose rhythm matches an annotated coda with the same click count, every interval within a quarter of it or 30 ms.

  Validated groups are added as other-voice codas before the intervals are rebuilt.
- **Arm B, previous gap.** The previous gap runs from the end of the wearer's previous coda in the clip to the start of the coda that opens the interval. It is known when the interval begins. Cuts at the terciles, 3.10 s and 4.33 s, give three levels, plus a fourth for no previous gap. Each tag × activity cluster × level gets its own baseline.
- **Rule, fixed in advance.** An arm "explains the residual" if the hazard ratio is at least 0.90 and the rotation p exceeds 0.05. The residual "survives" if T-465's gates still return supported.

## Faint codas

| | Count |
| --- | ---: |
| Unmarked click groups at the faint threshold | 42 |
| Loud (#404's subject, not added) | 3 |
| Faint | 39 |
| Removed as echoes | 0 |
| Rhythm matches an annotated coda | 8 |
| **Validated faint codas** | **8** |
| Validated faint codas ending within 2 s before a wearer start | **1** |

The 8 come from sw140a_Coda_3 (1), sw140a_Coda_15 (3) and sw140b_Coda_27 (4). They are 1–56% as loud as the wearer threshold. Their times are printed by the replay command, for listening. The repertoire screen does the work: it rejects 31 of the 39 faint groups, and on the 241 annotated other-voice codas it would reject 26 (11%). The echo screen removes none, and it would flag 1 annotated coda.

## Results

| Model | Cue starts (O) | Expected at equal own time (E_own) | Hazard ratio | Clip jackknife | Rotation p | Held-out gain (20 May, 23 May) | T-465 gate label |
| --- | ---: | ---: | ---: | --- | ---: | --- | --- |
| Primary (T-516 / T-738) | 31 | 39.77 | 0.676 | 0.430–1.064 | 0.006 | +0.0072 (+0.0111, +0.0024) | supported |
| **A: validated faint codas added** | 32 | 40.63 | **0.676** | 0.435–1.052 | 0.008 | +0.0068 (+0.0112, +0.0014) | supported |
| A worst case: all 39 faint groups added (reported only) | 36 | 41.95 | 0.760 | 0.490–1.179 | 0.030 | +0.0008 (+0.0053, −0.0046) | supported |
| **B: tag × cluster × previous-gap level** | 31 | 40.50 | **0.591** | 0.332–1.053 | 0.006 | +0.0100 (+0.0102, +0.0098) | supported |
| B secondary: tag × previous-gap level (reported only) | 31 | 37.76 | 0.726 | 0.514–1.027 | 0.010 | +0.0054 (+0.0045, +0.0066) | supported |
| **A + B** | 32 | 41.50 | **0.589** | 0.330–1.053 | 0.008 | +0.0101 (+0.0104, +0.0099) | supported |

**Readings as frozen:** A, B and A + B all read "residual survives", which by the plan means T-465's gates still return "supported". **Overall, as frozen: the 2018 residual survives both explanations.** That label says the gates pass. It does not say the effect is established at clip level (see Limits).

- **Faint codas barely touch it, as screened.** Adding the 8 validated codas adds one cue start (O 31 → 32) and 0.86 to E_own, and the hazard ratio stays at 0.676. Fitted on each date alone, it is 0.645 on 20 May and 0.745 on 23 May; the primary gives 0.648 and 0.745.
- **The worst case does not bound the faint-coda alternative.** If every one of the 39 faint groups were a real coda from another whale, 5 more wearer starts would become cue starts. The hazard ratio rises to 0.76 and the held-out gain nearly vanishes, turning negative on 23 May. It still passes the gates only because, with two dates, one positive date is enough. Combined with Arm B it no longer passes (see below).
- **The previous gap moves the estimate towards 1, not away from it.** See the next section.

### Where Arm B's shift comes from (post hoc, added after review)

@siriusfreak pointed out in review that the frozen comparison credited the previous gap for what the activity clusters did. The scorer's `--posthoc` mode, added after scoring and run once, fits the primary dataset under each of the four strata. Same model, gates and rotations as above; output in the [checks file](../../experiments/own-cycle-2018-robust-checks.md#post-hoc-strata-verbatim).

| Strata (post hoc run) | Starts with a cue contrast | O | E_own | Hazard ratio | Clip jackknife | Rotation p |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| tag (the primary) | 220 | 31 | 39.77 | 0.676 | 0.430–1.064 | 0.006 |
| tag × previous-gap level | 176 | 31 | 37.76 | 0.726 | 0.514–1.027 | 0.010 |
| tag × activity cluster (T-738's same-cluster check) | 141 | 31 | 45.55 | 0.566 | 0.354–0.904 | 0.002 |
| tag × cluster × previous-gap level (Arm B) | 81 | 31 | 40.50 | 0.591 | 0.332–1.053 | 0.006 |

- The drop from 0.676 to 0.591 comes from the activity-cluster strata. Tag × cluster alone gives 0.566, as [T-738 reported](https://github.com/lemonleks/whales2human/blob/b9d73c0ab9e337f28db918db73f612f02e9b163f/theories/current/own-cycle-2018.md).
- Adding the previous-gap levels moves the estimate towards 1: 0.566 → 0.591 within clusters, and 0.676 → 0.726 without them. On S19A, T-465's same step went 0.739 → 0.894 ([T-465 at `82356744`](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/theories/current/own-cycle.md)). Same direction, smaller.
- The earlier wording here ("the previous gap sharpens it … the opposite of S19A") was wrong and is withdrawn.
- Arm B rests on fewer comparisons: 81 of 234 starts keep a cue contrast in their stratum. @siriusfreak reports, from his own recount ([review](https://github.com/DenisSergeevitch/whales2human/pull/888#pullrequestreview-6443160580); not recomputed), that on those 81 starts O = 21 against E_own 30.50 in Arm B's strata, but 17.98 in the primary's tag-level risk sets (HR 0.771), and that dropping one stratum at a time gives 0.49–0.68. So the 0.591 depends on the within-cluster comparators. Those numbers are his and are not printed by our scripts.

### Faint-coda screen tolerance (from review, not rerun here)

@siriusfreak swept the repertoire tolerance with the 30 ms floor fixed, with his own code ([review](https://github.com/DenisSergeevitch/whales2human/pull/888#pullrequestreview-6443160580) of 21 December, post hoc). We did not rerun it.

| Tolerance | Faint groups kept | Real codas kept | HR | 23 May held-out gain |
| ---: | ---: | ---: | ---: | ---: |
| 0.25 (frozen) | 8/39 | 215/241 | 0.676 | +.0014 |
| 0.5 | 14/39 | 225/241 | 0.691 | +.0007 |
| 0.6 | 22/39 | 229/241 | 0.716 | −.0059 |
| 1.0 | 31/39 | 236/241 | 0.708 | −.0082 |

Every variant keeps the label "supported" only because one positive date satisfies the gain gate with two dates. He also reports that the worst case combined with Arm B (post hoc, not a plan analysis) gives HR 0.761, p_lower 0.118 and a 23 May gain of 0.0000, which does not pass. So Arm A survives as a label, not as an effect size or a held-out gain.

## Checks

- **Independent recount.** [own_cycle_2018_robust_check.py](../../experiments/own_cycle_2018_robust_check.py) was written from the three plans alone, without the scorers of T-465, T-738 or this test. It was allowed to reuse code from the earlier blind recounts of #404 and #738, which never saw a scorer either. It matches every gate count, threshold and level count. It also matches every O, E_own, E_rot, coefficient, jackknife bound, held-out gain, rotation p, verdict and reading in the frozen Results table to six decimals, and the faint-coda timing count. @siriusfreak's independent recount in review reproduced the same frozen numbers.
- **Before scoring.** GitHub's activity log for the fork records the plan (`99cdaff`) at 14:12:49 UTC on 21 December. The scorer, the recount and the [counts before scoring](../../experiments/own-cycle-2018-robust-checks.md) (`029bcb4`) follow at 14:23:54, before either script fitted a model.
- **Primary reproduced.** Both scripts reproduce T-738's primary exactly (O 31, E_own 39.769790, E_rot 58.635271, HR 0.676369, clip jackknife 0.430143–1.063541).
- **Changes after scoring.** The plan, the recount and the gate are unchanged since `029bcb4`. After review the scorer gained the `--posthoc` mode only; its frozen modes are untouched, and the scored run after that change prints the frozen numbers above (recorded verbatim in the checks file).
- **Code pin.** `82356744` is the T-465 commit the plan names. It is no longer #465's latest revision: the head was `a8a01f5b` at review and `e60ce09d` when this note was written. `experiments/own_cycle.py` is byte-identical at both (`git show e60ce09d:experiments/own_cycle.py | sha256sum` gives `d73c77da…`, as at the pin).

## What this does and does not show

The two explanations named for the 2018 residual do not remove it under rules fixed in advance. The residual stays consistent with a wearer that holds back after another whale's coda, beyond its own rhythm and its own previous gap, but it does not show who adjusts. Other whales could still time their codas to end before the wearer's quiet spells.

Limits:

- **Clip-level uncertainty.** Every clip-jackknife interval of the frozen models includes 1. @siriusfreak reports from his recount ([review](https://github.com/DenisSergeevitch/whales2human/pull/888#pullrequestreview-6443160580); not recomputed) that a clip bootstrap puts β ≥ 0 in about 5–6% of replicates, that a clip sandwich gives 0.44–1.04, and that the rotation null is narrower than the spread between clips (rotated β SD 0.163 against the jackknife SE of 0.231 printed here; recentred at 0, p 0.012). T-465's gates pass, but they do not test clip-level uncertainty. Only the post hoc tag × cluster fit has a clip interval below 1 (0.35–0.90), and it was not a plan analysis.
- **Small sample.** Two dates, three tags, 19 clips and 31–36 cue starts.
- **Faint groups are unverified.** The screens cannot tie a faint group to a whale. The repertoire screen rejects about one real coda in nine, so a few rejected groups may be real. It is also lenient for short groups: @siriusfreak found ([review](https://github.com/DenisSergeevitch/whales2human/pull/888#pullrequestreview-6443160580); not recomputed) that it passes 9–25% of random 3-click rhythms and none of 8 clicks. 4 of the 8 validated groups have 3 clicks, and 3 sit in sw140a_Coda_15 at 1.0–1.5% of T_w, where T_f is 0.0046, far below the other clips. Some validated groups are plausibly noise; with one added cue start, that changes nothing here. A validated group can still be a faint rendering of the wearer's own coda.
- **Previous gap within a clip.** Arm B computes the previous gap within each clip, so the first wearer coda of every clip goes to level 3 (19 intervals). T-465 computed it across the whole deployment, so the comparison with S19A mixes two definitions.
- **Not independent of related results.** T-516, T-738, open PRs #901 and #1059 and this test all score the same 19 clips, 234 starts and 31 cue starts. Each "survives" is conditional on the same events. These are the S04 tags also used by #404; this is a robustness check, not a new encounter.

No discovery and no progress stage changes.

## Next test

Two routes could move this beyond robustness checks on the same 19 clips.

- **Who adjusts.** Open PR [#901](https://github.com/DenisSergeevitch/whales2human/pull/901) compared other-voice codas that began before the wearer's previous coda ended with codas that began after. Its verdict is "not separable": pre-committed ends are too few and sit early in the pause. Its next step is to measure the other whale's own rhythm on paired tags.
- **New encounters.** Freeze the 2018 model, its pulse-interval caller check and these two arms on new paired-tag deployments, and compare the caller check with count-matched random removal (T-465's convention; open [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)).
