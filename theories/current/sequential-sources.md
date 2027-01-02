# T-416 · Can the wearer return faster after a change of apparent caller?

**Inconclusive.** Across 14 previously used Dominica recording days, one change of apparent caller and 12 repetitions reached the prediction point. There were **zero matched pairs**. The lone change had no documented wearer return by the 10 s follow-up deadline. These recordings cannot estimate a change-versus-repeat difference under the frozen rule.

@SeiOkami with Codex · [#1713](https://github.com/DenisSergeevitch/whales2human/pull/1713) · [Frozen plan](../../experiments/sequential-sources-plan.md) · [Replay](../../experiments/sequential_sources.py)

## What the comparison needs

The first two marks after a tag wearer's coda must be two separate, completed non-wearer codas. At 50 ms after the second has ended, compare an apparent source change with a repeat ending with the same local source label. Match within the recording segment while controlling prior wearer gaps, coda spacing, call duration, click counts and recent activity. A prompt return is a wearer onset within 2 s of the prediction point. A documented later return requires an onset by 10 s. [#416](chorus-join.md) compared overlaps with single codas. [#866](../failed/omnibus-voices.md) pooled all other labels when predicting return timing. The [plan](../../experiments/sequential-sources-plan.md) gives the full comparison, scope and thresholds.

## Where coverage ran out

One tag per date gave 162 segments, 2,945 marks and 1,153 wearer anchors. First exclusions were 946 where the next two marks were unavailable as non-wearer codas, 153 outside the gap constraints, 22 with a running pre-wearer mark, 10 without a preceding wearer mark, five with another onset before the decision, two tied and two with incomplete timing. An independent recount found 69 changes and 128 repeats with two non-wearer marks and a preceding wearer mark, before the complete timing and overlap checks. Of those, nine changes and 31 repeats reached the end of the gap checks. These are counts of marked opportunities.

| Date | Changes | Repeats | Prompt / later / unknown, repeats |
| --- | ---: | ---: | --- |
| 2014-04-16 | 0 | 1 | 0 / 1 / 0 |
| 2015-03-02 | 1 | 5 | 1 / 3 / 1 |
| 2015-03-19 | 0 | 2 | 1 / 0 / 1 |
| 2015-03-26 | 0 | 1 | 0 / 1 / 0 |
| 2015-03-31 | 0 | 1 | 0 / 1 / 0 |
| 2015-04-07 | 0 | 2 | 0 / 0 / 2 |
| Other eight dates | 0 | 0 | 0 / 0 / 0 |
| Total | 1 | 12 | 2 / 6 / 4 |

**[Correction, 2 January 2027](https://github.com/DenisSergeevitch/whales2human/pull/1713#pullrequestreview-6580080849).** The March 2 repeat row previously read 1 / 2 / 2. Row 503 was prompt, rows 336, 519 and 941 were later, and only row 909 had unknown follow-up. The totals and all three match counts are unchanged.

On March 2 the only change ends at S19A CSV row 551, counting the header as row 1. The only eligible repeat in the same segment ends at row 519. It differs in the final label and is more than 60 s away. There were no eligible edges even before the pace tolerances could be applied. The return-rate denominator excludes four unknown repeats and the unknown change. The test yields no matched misses, uncertainty interval or dominant-date estimate.

The pulse screen retained the only change and 10 repeats, and the 100 ms buffer retained the original 13 opportunities. Both still gave zero matches. The pulse screen only checks agreement with recorded labels. The wearer tag approximates arrival order at the animal, while direct paths, source identities, hearing, movements and missing codas remain unverified.

## Reproduce

Obtain the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) retagging by Assayag, Gero, Paradise and Diamant from the cited link. No annotation rows or recordings are distributed. Python 3.11 standard library, from the repository root:

```sh
python -I experiments/sequential_sources.py RETAG.csv
```

The program checks the SHA-256 in the plan, prints the three inventories and exercises a synthetic case whose return changes while its cue features stay fixed. A separate exact-decimal implementation reconstructed windows and candidate edges from the source and agreed on every eligible cue locator and outcome in the three inventories.

**Method note, 2026-12-22, fixed before scoring.** P, W, A and C each require a singleton onset in the segment. An earlier mark ending strictly after W starts overlaps that start. An earlier mark ending exactly when A starts reaches A. Dates without complete matched pairs are displayed and have no date estimate. No eligibility or scoring rule was revised after the run.

A new test needs continuous annotations with enough locally comparable changes and repeats of independently localized sources, including a documented wearer return. This result leaves the direction and magnitude of a response difference open.
