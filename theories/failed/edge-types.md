# Which coda labels survive losing an endpoint?

[T03 · Boundaries](../current/endings.md) · [#1014](https://github.com/DenisSergeevitch/whales2human/pull/1014) · @weals-theater with OpenAI Codex · 21 December 2026
· [Plan](../../experiments/edge-types-plan.md) · [Replay](../../experiments/README.md#edge-types)

**The five-point prediction failed.** When both real fours and clipped
fives were plausible, removing the first click cost 2.50 percentage points
more errors than removing the last, with dates weighted equally. When the
classifier was told the original count was five, the direction reversed.
This is an offline test of agreement with the released labels.

[#114](https://github.com/DenisSergeevitch/whales2human/pull/114) hid a whole
coda. [#780](https://github.com/DenisSergeevitch/whales2human/pull/780)
located an interior omission. [#859](https://github.com/DenisSergeevitch/whales2human/pull/859)
and [#867](https://github.com/DenisSergeevitch/whales2human/pull/867)
compared deletions from six clicks with natural fives.
[#852](https://github.com/DenisSergeevitch/whales2human/pull/852) evaluated
complete Pacific type labels. Here each five supplies three linked tests
against its own original label. There is no imputation of click times.

## Reference labels and comparison

Use [Sharma et al. (2024), Project CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues),
the historical DominicaCodas.csv table at 7228c8e. Of 8,719 rows, 3,789 are
outside 2005–2012. Within that period 1,036 have another click count and
222 are outside the ten named categories (29 fours, 193 fives). No missing
label is treated as a class. Train on 1,286 intact fives and 142 intact
fours on 43 dates in 2005–2009, with 39 dates of fives. Test on 1,911
fives and 333 real fours on 39 dates in 2010–2012. There are 6,998 training
and 10,887 test clicks before modification. All copies stay on their date.
No encounter identifier is available here. Dates can share groups and
individuals. Familiar data, exploratory. The [original plan](https://github.com/weals-theater/whales2human/blob/d4a6f17bafe5d8ea1fb5ee52c5798e4f51aef91e/experiments/edge-types-plan.md) was recorded locally before scoring and copied to GitHub afterwards. The original catalogue typing
could use information from across the split.

Fit one median log interval at each position of each type. At the end
of the visible row, choose the closest type in root mean square log-gap
distance. Preserve absolute tempo. Never use duration, caller or clan.
With five observed clicks the closed set offers the five five-click types.
With four observed clicks it offers the five four-click types and both
edge alignments of every five-click template. Keep the lower distance per
type. The algorithm is blind to the true label and deletion side. This
gives fives two chances to match. Abstain if the best distance exceeds
0.25 or exceeds 70% of the next distinct type's distance, or if both are
zero. No cutoffs were selected on the test rows.

| Visible input | Forced errors | Changes from clean | Correct to wrong | Wrong to correct | Abstentions | Errors among retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Complete five | 9/1,911 | — | — | — | 245 (12.82%) | 0/1,666 |
| First missing | 348/1,911 | 349 | 341 | 2 | 344 (18.00%) | 221/1,567 (14.10%) |
| Last missing | 297/1,911 | 297 | 288 | 0 | 436 (22.82%) | 76/1,475 (5.15%) |
| Natural four | 100/333 | — | — | — | 53 (15.92%) | 75/280 (26.79%) |

A changed prediction can still be wrong. The two retained sets differ
in size. Rejections have no assigned type and are excluded from retained
risk. For the two loss conditions the fraction of all inputs receiving
a wrong retained label is 11.56% and 3.98%. Intact fives cannot be
assigned shorter labels by construction. Real fours expose the cost
of allowing an omission. Of 100 mistakes, 98 were promotions to fives,
including 39/42 cases of 1+31 called 1+1+3. Only three earlier examples
on two dates defined the 1+31 template.

## Confusions after a loss

Use literal catalogue codes. Denominators are all held rows of the
original type. New means that the clean five had been classified correctly.

| Lost | True → predicted | Errors | New | Still named incorrectly | Dates with error |
| --- | --- | ---: | ---: | ---: | ---: |
| First | 2+3 → 1+31 | 17/40 (42.5%) | 17 | 13 | 3 |
| First | 1+1+3 → 4D | 199/722 (27.6%) | 193 | 130 | 23 |
| First | 5R3 → 4R2 | 49/380 (12.9%) | 49 | 45 | 3 |
| First | 5R1 → 4R1 | 45/676 (6.7%) | 45 | 29 | 17 |
| Last | 1+1+3 → 2+3 | 156/722 (21.6%) | 156 | 15 | 20 |
| Last | 5R3 → 4R2 | 47/380 (12.4%) | 47 | 42 | 3 |
| Last | 1+1+3 → 4R2 | 31/722 (4.3%) | 29 | 0 | 8 |

The largest percentage for a lost first click comes from 40 calls on
five dates. Of these 26 are from 26 January 2010. The 2+3 template uses
14 earlier calls from three dates. 5R3 has only four test dates. See
the complete type and confusion tables for other directions.

**Counterexamples**, source header counted as line 1. Line 96 is correctly
named 1+1+3 when intact. Its two cropped readings are 4D and 2+3. Both
would be rejected. The same forced pattern occurs on 122 clean-correct
rows across 19 dates including line 96 (post-score count). Line 1538 gives
a retained error only after first loss, 1+1+3 → 4D. Line 3282 gives a
retained error only after last loss, 5R1 → 4R1. Line 207 is a real 1+31
promoted to 1+1+3 even after filtering.

## Why the ordering changes

| Information available | First missing | Last missing | First minus last, date mean |
| --- | ---: | ---: | ---: |
| Either four or five, edge hidden | 348 | 297 | +2.50 points |
| Original count five, edge hidden | 83 | 196 | −8.73 points |
| Count five and edge supplied | 106 | 14 | +5.19 points |

With the count supplied and the side hidden, the leading confusion is
1+1+3 → 2+3 on 61 vs 179 of 722. Supplying the side eliminates that
particular last-loss error. A fixed template rule can also lose correct
matches when one alignment is removed.

[Post-score decomposition](../../experiments/edge-types-accounting.md):
314 first-loss and 124 last-loss rows were assigned four-click names.
Disallowing these labels corrects 265 and 101 errors, respectively.
The other 49 and 23 are still wrong. With the same five-click scores,
the difference in corrections more than offsets the original 51-error gap.

## Date sensitivity and limits

The primary date-weighted risks were 0.40% intact, 20.91% first lost,
18.41% last lost. 114 were wrong only with the first removed, 63 only
with the last removed, 234 under both losses. The 39 dates and 177
discordant rows meet the support floors. The planned requirement was
at least +5 points and a positive sign under every single-date deletion.
The observed +2.504 points had a descriptive paired date bootstrap range
of +0.320 to +4.844 points (central 95%, 20,000 draws, fixed templates).
Raw seconds gave +4.57 points. Restricting testing to 2010 gave +2.78.

- Excluding each test date gave +2.064 to +2.847 points. Refitting after
  excluding each training date gave +1.872 to +8.808 points. Removing
  23 January 2005 gives the maximum and drops 11 of 14 training 2+3 cases.
- The leading pair by fraction stayed the same after every test-date
  deletion. Each changed in one of 43 training deletions. Without 4 May
  2008 the first-loss leader is 1+1+3 → 4D. Without 23 January 2005
  the last-loss leader is 5R3 → 4R2.
- The count-known, side-hidden contrast remained negative across all
  deletions (−9.40 to −6.82 points, post-score breakdown).

An independent implementation verified all 23,598 row/view/method decisions
and retention flags, plus the primary contrast under 82 date deletions.
The row count includes repeated views. These tests establish neither
natural omission frequency nor true biological categories, meaning, caller
identity or listener response. Next compare independently double-marked
complete recordings with real four-click controls and a blinded second
annotator. Estimate the missing-edge and false-promotion rates separately.
No discovery changed.
