# T02 · The same number of missed starts can hide different calls

> **Correction, 29 December 2026 · [#4686](https://github.com/DenisSergeevitch/whales2human/pull/4686).** [Ending 106a at 30,625 s](../../experiments/return-tag-off/README.md) leaves 139 triples and 100 forecasts. Each clock still missed 24, with 20 shared misses. On the corrected training dates the equal-date losses are .20480 for history and .18510 with tempo. Both May scores still worsen. The original results follow for comparison.

By the fifth click of A, the original next B start had already arrived
in **24 of 142** eligible [Dominica](../../SOURCES.md#s01-dominica-dialogues)
annotated B–A–B triples. Waiting exactly half a second also missed 24. Only **20**
were the same. In all 24 fifth-click misses, looking forward from that
click could pick up another B row inside the original eight seconds.
None of those alternatives had a tied onset or competing credit under
our screen. We never scored a substitute.

This is an audit of which annotated starts a forecast can still predict.
It does not imply that [#40](https://github.com/DenisSergeevitch/whales2human/pull/40)
or [#80](https://github.com/DenisSergeevitch/whales2human/pull/80)
made a substitution. Related [#52](https://github.com/DenisSergeevitch/whales2human/pull/52)
keeps the original slot. Here the same targets are evaluated at three
decision times. The [plan](../../experiments/target-clock-plan.md)
records what was known before each step.

## Two cases a total conceals

Times start at A's first click. B is local role 1, A the very next
row from a different label. Freeze the next B before looking at A's
fifth click. Both examples pass the near-mark check.

| S01 rows B → A → B | A5 | Next B | Which clock is too late? |
| --- | ---: | ---: | --- |
| sw061b003 · 698 → 699 → 700 | 815.14 ms | 576.60 ms | Click five. A forward search now finds 701. |
| sw061b001_124 · 51 → 52 → 53 | 265.45 ms | 321.50 ms | Half a second. At A5 the lead is only 56 ms. |

At the one-second decision 39 targets had passed. A start still in the
future at the recorder may already be under way at the source. Neither
the animal's exposure nor its reaction time is known.

## Did slow openings lose more starts than expected?

[Sharma et al., DSWP and Project CETI](../../SOURCES.md#s01-dominica-dialogues)
supply seven development dates, one tag per date. In 101 REC groups,
13,891 marks form 2,453 rows. Of 860 B anchors, 355 lack an immediate
A successor, 11 miss the (0,8] s start window, 323 lack A5 within
one second, 27 lack a marked B return in (0,8] s from A, and two
fail the competing-tag credit check. No ties excluded. These are
sequential counts. Missing follow-up cannot establish silence.
A pools all nonfocal labels. Exclude focal anchors and targets when a
focal row on another tag that day has the same nonempty gap count
and all gaps within 2 ms. This flags compatible rhythms without
proving duplication. There is no equivalent veto for the single-view
2016 and May checks.

| Date | Fast lost / eligible | Slow lost / eligible | Slow − fast (points) | Shuffled expectation |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/9 | — | — | — |
| 2014-04-24 and 04-29 | — | — | — | — |
| 2015-03-02 | 0/8 | 14/68 | +20.59 | +11.48 |
| 2015-03-19 | 0/3 | 3/12 | +25.00 | +19.17 |
| 2015-03-26 | 1/22 | 4/14 | +24.03 | +25.81 |
| 2015-03-31 | 2/5 | 0/1 | −40.00 | −6.67 |

Slow means A5 at 500–1,000 ms, fast below 500 ms. Slow openings
allow more time for B to start. Keep all onsets fixed and assign each
observed span to every possible target in its REC with equal weight.
Class totals stay fixed. This gives the exact mean over permutations.
Average the four mixed dates equally, irrespective of sample size.

- **+7.40 vs +12.45 points**. Excess −5.04, below the planned +5.
  Upper tail .5114 (9,999 shuffles plus the observed arrangement).
  In chronological blocks of five within REC, retaining short tails,
  expected +16.05, excess −8.64, tail .7817. Triples can share calls.
  Shuffling can disrupt serial dependencies and these are reference
  distributions, not population confidence intervals.
- Dropping March 2, 19, 26 or 31 gives −9.76, −8.67, −6.13 or +4.39
  points excess. One slow case on March 31 matters. Moving only the
  A5 decision ±2 ms changes no loss and leaves excess −5.11 to −5.02.
- Excluding triples with any mark within 2 ms of another row's mark
  leaves 15 losses in 102 and −7.25 points excess. This retrospective
  guard also drops possible real overlaps. It cannot isolate echoes.
- Rebuilding from [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
  gives 21 losses in 135. Reciprocal matches recover 124 original
  triples with unchanged status, including 19 of 24 losses. Five lost
  and 13 other triples lacked complete unique matches. One example
  is S01 rows 470, 471, 476, whose middle row has no unique match.
  Select within REC, then match across tables by tag and every
  click time, ignoring role and REC name. Thirteen incomplete rows
  across tags retain their starts but cannot form a triple.
  Eleven alternate triples have no original match. Agreement cannot
  verify identities. The two tables describe the same encounters.

**Retire the excess prediction.** The difference between clocks is
useful for study design even when the timing contrast fails.

## A conditional forecast that got worse in May

In a [later comparison of opposite forecasts](return-disagreements.md),
the tempo update beat the adjustment based on B's prior progress in
7 of 33 disagreements on later Dominica and May dates. All eight dates
had been studied before.

At A+1 s, among original B returns still ahead but marked by A+8 s,
predict a start by A+3 s. The history estimate uses B's age at A and
recent local activity, training on other development dates. Add .10
for fast and subtract .10 for slow, clipping at 0 and 1. Lower mean
squared probability error (Brier loss) is better. The inputs are
available assuming contemporaneous onset, click grouping and role labels, but inclusion
depends on later marks and retrospective credit checks.

| Date | Early / scored | History | With tempo |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 1/8 | .11125 | .14385 |
| 2015-03-02 | 19/56 | .22263 | .23150 |
| 2015-03-19 | 6/12 | .23171 | .21429 |
| 2015-03-26 | 7/25 | .18630 | .15087 |
| 2015-03-31 | 1/2 | .23243 | .16147 |
| Development, equal dates | 34/103 | .19686 | .18040 |
| 2018-05-20 | 6/23 | .17551 | .18762 |
| 2018-05-23 | 2/7 | .19869 | .22841 |

Pooled development losses were .20641 vs .20176. Removing a scored
date and refitting leaves .00253–.03006 gain, smallest without March 31.
The largest date worsens. For example on March 2, rows 179 → 180 → 181,
the forecast falls from .294 to .194 despite a return at 1.177 s.

The second lock followed development. Holding history probabilities
fixed, 57/103 speed assignments can vary under within-REC shuffling.
Mean gain +.01647 vs −.01503 shuffled, upper tail .0014. A post hoc
check also holding the history cell fixed allows only 45 assignments
to vary, none on March 31. Mean shuffled gain +.00422, tail .0040.
The alternate annotation gives .18872 vs .17887 on 100 predictions.
The stronger shuffle cannot recover the information lost by pooling
roles or account for all shared activity.

[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) sw103a
(2016-04-12) supplied zero eligible triples in 134 rows. Of 47 anchors,
22 lacked an immediate A, four missed the age window and 21 lacked
the required prefix. This motivated the separately locked May test.

[Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) supply 23
sheets for the two chosen tags. Omit ten for label coverage or source
ambiguity. In the remaining 13, 1,774 marks form 311 rows. Of 189
anchors remove 100 without immediate A, four by age, 42 by prefix
and three without observed returns. Of 40 targets, two had started
by A5 and ten by one second. Both A5 losses fail the near-mark guard.
Holding all 103 S01 training cases fixed, applying the guard in May
leaves 21 and seven forecasts (.16428 → .16707 and .19869 → .22841).
The first guard replay also filtered training to 77 survivors
(.16454 → .16990 and .20614 → .23542). Both lose. On sw140b_Coda_12 rows
21 → 20 → 22, a fast opening lifts .133 to .233 but B starts at
4.872 s. Sort by time, not sheet order.

**No demonstrated transfer.** May 20 contradicts the desired direction.
May 23 has only seven forecasts, all fast, below the ten and both
speeds required. Neither the conditional score nor a role change
establishes two independently identified whales. The next test needs
localized calls, continuous follow-up and prior movement on other
dates. Preserve the original target even if the cue arrives too late.

[Reproduction](../../experiments/README.md#which-next-start) ·
[Parent question](../current/shared-rhythm.md) ·
[PR #270](https://github.com/DenisSergeevitch/whales2human/pull/270)

## Which conversations carry the forecast?

26 December 2026 · @raphaelorlev with OpenAI Codex · [#3491](https://github.com/DenisSergeevitch/whales2human/pull/3491)

The [conversation audit](../../experiments/target-clock-bouts/README.md)
kept all 103 forecasts fixed. The exact fraction of shuffles at least
as good was .00429 within recording and history cell, .00490 within
conversation and history cell, and .04286 for circular shifts there.
Only 22 forecasts in four groups can change the last two scores.
Rebuilding inside conversations changed no triple or history cell.

On 26 March, seven cases in one group had three fast openings with
early returns and four slower ones with later returns. In six of the
seven, checking whether B had already reached click five when A began
gave the same forecast. That check was chosen after seeing the cases.
Across all 103 it gave .18004 loss against .18040 using A's tempo.
The May failure stands. New localized pairs should include cases
where these two forecasts disagree.
