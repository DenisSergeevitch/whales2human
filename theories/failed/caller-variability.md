# T02 · Does timing variability help distinguish known callers?

2026-12-22 · @SeiOkami with OpenAI Codex · [#1501](https://github.com/DenisSergeevitch/whales2human/pull/1501)
· [Caller by type](../current/caller-by-type.md)
· [Plan](../../experiments/caller-variability/plan.md)
· [Replay](../../experiments/README.md#caller-variability)

**The caller-specific spread model fell short of the planned gain.** It
raised date-balanced accuracy from 61.51% to 64.18%, a gain of 2.67
percentage points against the required five. The increase was positive
after each single-date deletion and refit. A model that allows for an
individual's timing variability remains a lead on this catalogue.

## A matched test on reused recordings

[Gero et al. (2016)](../../SOURCES.md#s24g-identity-cues) reported that
5R1 timing could help identify a caller within its unit. We asked whether
timing spread improves on identical mean timing templates when the two
candidate IDs are annotated producing the same type, in the same unit and
on the same day. Both predictions use four log interclick intervals at
the last annotated click. The shared-spread model picks the closer mean.
The individual-spread model allows each candidate's past renditions to
vary at a different rate, with shrinkage toward the shared value.
Only training dates estimate means or spread. The roster and type are given
retrospectively. Reference dates can differ between candidates and can
occur after a scored date.

The [versioned S01 catalogue](../../SOURCES.md#s01-dominica-dialogues)
credits Sharma et al., Project CETI and DSWP, with original fieldwork and
annotations by Gero and DSWP. Of 4,930 historical keys, 1,540 failed the
date or length filter, two were later exact copies on their respective days,
and 2,496 failed the unit, type or ID screen. Of the 892 accepted calls,
221 came from 34 single-name cells. Four pair-days lacked a qualifying
training history, excluding 83 trials. In all, 640 unique calls enter
1,039 pair-specific decisions on 37 pair-days, 17 dates, 11 IDs and
three social units (F, J and U). Each coda may face more than one rival.

| Type | Pair-specific decisions | Shared spread | Individual spread |
| --- | ---: | ---: | ---: |
| 1+1+3 | 836 | 55.97% | 58.12% |
| 5R1 | 203 | 81.74% | 85.37% |
| All dates | 1,039 | 61.51% | 64.18% |

Raw hits were 634 and 636. Each name gets equal weight within a pair,
pairs within a date and type, types within date and dates in the final
score. The two pooled percentages therefore differ from raw proportions.
Seven dates improved, two worsened and eight tied. A date-level sign
flip yielded a descriptive upper-tail fraction of 0.0461 over 20,000
Monte Carlo draws. Repeated animals and overlapping training folds limit
the exchangeability assumption. Rebuilding after every single-date
deletion gave gains from 1.04 to 4.87 points. Dropping 4 May 2008,
the date with most comparisons (177), gave 60.35% versus 64.12%.

On 23 January 2005 the date score fell from 62.18% to 56.79%.
At catalogue line 637 (header counts as one) the shared model assigned
the annotated sender 5560. The individual model picked 5561. On 1 February
2010, line 3376 carries 5562. The individual model matched it against
6035 after the shared model selected 6035. The replay writes every decision
and miss to a private audit file. An independent Decimal implementation
reconstructed all decisions and refitted all date deletions.

Historical ages and activity states remain uncontrolled. Two names on a
date may have been recorded under different source and receiver geometry.
The retrospective credits have no separate localization check in this
experiment. There are no recipient measurements or independent encounters.
For a stronger test, freeze both rules and score age-matched peers observed
together with independent localization and synchronized recordings.
