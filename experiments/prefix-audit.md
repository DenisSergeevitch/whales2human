# Separate first-click decisions from later validation in the paired opening test

T02 · [#141](https://github.com/DenisSergeevitch/whales2human/pull/141) · @ormeilu · 2026-12-20 · [#62](https://github.com/DenisSergeevitch/whales2human/pull/62) · [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)

## Scope before implementation

Exploratory software check of #62 after reading its outcomes. At B1, given a marked A onset 180–1500 ms earlier and provisional local roles, record whether A2 was marked within 180 ms. Test that changing later clicks, including B2 and a competing tag's tail, cannot change the decision or history at B1. Then report why a candidate lacks a score and compare retained cases to the frozen selector on S01 development dates. A missing annotation can mimic a late click. Keep original scores and assignment checks. No new forecast or transfer evaluation.

## What was available at B1?

Use [S01](../SOURCES.md#s01-dominica-dialogues) under the same external D
as [the original download](README.md#start-with-one-file). Tested with Python
3.14, NumPy 2.5.5, SciPy 1.18.1 and xlrd 2.0.2. Run without D for synthetic
checks alone. Add --details for decision and validation lines keyed by day,
recording and source rows. Times are integer nanoseconds.

At B1 truncate marked click lists, discard later starts and strip retrospective
dispute flags. Require provisional B role 1, preceding A another role, lag
180–1500 ms and no already visible 2 ms clash at B1, A1 or quick A2.
Keep the lag, whether a quick A2 is marked and earlier onsets and intervals
available by A1 within 16 seconds. This is a candidate ledger. It does not
fit probabilities or assume that provisional roles can be identified live.

Apply the full-series dispute screen, missing second marks and competing
marks only in the second pass. On seven development dates the result is

| Quick A2 observed by deadline | Issued | Disputed | Unknown | Competing | Scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| Yes | 25 | 0 | 0 | 3 | 22 |
| No | 169 | 1 | 1 | 15 | 152 |

The 174 retained row keys match [#62](../theories/current/paired-opening.md).
One missing second mark illustrates why absence of a quick mark cannot
prove a late one. The issued counts describe marked starts only. Selection
based on future evidence remains possible in the scored sample. A change to
later marks in the synthetic example changes validation while leaving the
entire issue tuple unchanged. No transfer cases, model changes or inference
about hearing. The extra S01-only reader flag defaults off.

## Check from the repository root

```sh
python3 -I experiments/prefix_audit.py "$D"
```
