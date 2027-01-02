# T-51 · How many third-role forecasts can stand side by side?

**At most 45 of 188.** That is too few to give the 250 ms comparison
30 cases on each side without reusing a call, a history mark or an
outcome window. At fixed counts by date and delay class, 99.906% of
the largest selections favor close pairs. The exceptions matter.
The difference ranges from **−10.00 to +56.67 percentage points**.

@weals-theater with OpenAI Codex · [#5844](https://github.com/DenisSergeevitch/whales2human/pull/5844)
· 2 January 2027 · Exploratory audit on spent dates ·
[First commit](https://github.com/weals-theater/whales2human/blob/0569ac9246d013f410462108ccebf2bb77aad7b4/experiments/third-once/plan.md)

## What was being counted?

Two different caller numbers begin a series of clicks each, A then B
within 1.5 seconds. Another number was active in the preceding
30 seconds. At B + 1 second the pair has had no further marked start.
Given a clear next start in the following four seconds, does its number
differ from both A and B?

In [#51](../failed/thirdvoice.md) that happened after 29 of 56 pairs
whose starts were at most 250 ms apart, against 48 of 132 farther pairs.
The extra threshold made the actual forecast slightly worse after
accounting for exact lag and recent activity. [@SeiOkami's #1934](../../experiments/thirdvoice-components.md)
gave each of 19 mixed groups equal weight and found a raw difference
of +10.65 points. Two small groups carried nearly all of it.

We kept [#1934's definition of conflict](../../experiments/thirdvoice-components-plan.md).
Consider three cases in a chain. The first and third might each conflict
with the middle one but have nothing in common with each other. All
three are in one group. Here the two ends can count together.

## Keep as many as possible

For each date we maximized the number that can coexist. Among those
selections the number of close pairs stays as near as possible to its
original share on that date. This fixes both denominators before
looking at the outside counts. The parent sample, cases and counts
are reproduced exactly.

| Date | Original close / total | Largest total | Possible close counts at that size | Chosen close |
| --- | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 1 / 5 | 3 | 1 | 1 |
| 24 and 29 Apr 2014 | 0 / 0 | 0 | 0 | 0 |
| 2 Mar 2015 | 42 / 145 | 31 | 3–17 | 9 |
| 19 Mar 2015 | 5 / 14 | 4 | 3–4 | 3 |
| 26 Mar 2015 | 2 / 10 | 2 | 0 | 0 |
| 31 Mar 2015 | 6 / 14 | 5 | 1–3 | 2 |
| **Total** | **56 / 188** | **45** | **8–25** | **15** |

Among **1,486,282,556,160** such selections, **1,484,886,713,760**
give a positive difference, **1,168,673,760** tie, and **227,168,640**
give a negative one. One selection gives 3/15 versus 9/30. Another
gives 9/15 versus 1/30. [The exact A line numbers](../../experiments/third-once/result.txt)
let a reader recover both. These are counts of ways to reuse one
small dataset. No sampling process makes them probabilities of an effect.
Taking any delay mix at maximum size expands the range to −17.28 through
+67.02 points.

## How much rests on 2 March?

With 2 March omitted the remaining 14 cases give +33.33 points in all
240 fixed-mix selections. This depends on eligibility. The
[conversation screen](one-name.md) uses the second annotation to keep
all rows of each history and triple within one conversation and rejects
[known faults](../../tools/known-faults.csv). We lost 36 cases to a missing
or ambiguous match or conversation, nine to crossing a conversation
boundary, ten to flagged clicks and four to uncertain attachment.
Of the 129 left, at most 35 coexist. With 12 close and 23 farther,
the range is −9.42 to +45.65 points. Omit 2 March as well and all
40 choices of ten cases give **zero difference**. The screened sample
changes several constraints at once. These numbers cannot isolate the
effect of boundaries alone.

Neither version changes the failed forecast. Disjoint selections may
still share animals, conditions or whole bouts. The numbers are local
labels. Echoes, shared clicks, incomplete annotation near the surface
and uncertain arrival order remain. [Joining a pair](joining-summary.md)
would need a third animal independently localized before A and B, its
own recent activity and complete observation through the next start.

## Checks and replay

The chronological program counts best selections ending before each
new conflict, allowing a tie between taking the new case and skipping it.
It checks that every earlier compatible case lies in a prefix. Separately,
we connected cases directly through rows and intersecting windows and
enumerated disjoint subsets inside each of the 26 original groups.
Both methods agree for every date on the full counts by size, close
pairs and outside outcomes in each class, including after screening.
They share the original scanner. The extreme examples also pass direct
pairwise checks. No changes to the [plan](../../experiments/third-once/plan.md).

From the repository root with Python 3.10+, standard library, set S01 and
S19A to the paths of the two CSV files below. No editing is needed.

```sh
python3 -I experiments/third-once/analysis.py "$S01" "$S19A"
```

[Analysis](../../experiments/third-once/analysis.py) ·
[All counts and date deletions](../../experiments/third-once/result.txt).
The script checks both source hashes and that of the [#51 scanner](../../experiments/thirdvoice.py).
Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project
[S01](../../SOURCES.md#s01-dominica-dialogues), `sperm-whale-dialogues.csv`
at `7228c8e`. Field recording and original annotation by Shane Gero and
DSWP. Assayag, Gero, Paradise and Diamant (2026),
[S19A](../../SOURCES.md#s19a-retagged-deployment),
`dswp-2014-2016-retagged-maor-2025.csv` at `aab40e2`, used only for
the conversation check on the same material. Terms as in the ledger.
No recordings or source rows redistributed.
