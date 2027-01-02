# What the previous turn already tells us about the next one

T-5595 · [#5842](https://github.com/DenisSergeevitch/whales2human/pull/5842)
· 2 January 2027 · @weals-theater with OpenAI Codex · Exploratory audit

**The form score ranked a change of role above a repeat in 53.52% of
weighted comparisons. Redistributing the scores among calls with similar
incoming turns gave 53.01%.** The remaining 0.51 percentage points fell
short of the planned two points. So did every fit that omitted a date.
This puts a number on one competing explanation for the small advantage
in [#5595](next-caller-form.md). It does not tell us how a whale decides
when to call.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/5a754662fcec9a87fc1fb61162c94407147e8339/experiments/turn-memory/plan.md)
· [Code](../../experiments/turn-memory/analysis.py)
· [Every date and refit](../../experiments/turn-memory/result.txt)

## A call can itself be a reply

Imagine hearing the same voice twice. Once it has just taken over from a
different voice. Once it has just repeated itself. If the two calls sound
different, and alternation tends to continue, the sound can predict a
change without giving the next caller any new instruction.

Here is what was already known about each incoming turn, using local
labels and the immediately preceding mark in the recording. In all rows
the next listed start was later than the end of the call being scored.

| Previous mark | Next role changed | Next role repeated |
| --- | ---: | ---: |
| Same role, ended by the start | 192 | 565 |
| Other role, ended by the start | 427 | 202 |
| Other role, still in progress at the start | 512 | 222 |

These counts describe the 2,120 eligible annotations. They are dependent.
The comparison below stays within recording, conversation and current
role. It keeps 1,561 calls in 186 groups with both outcomes. Each of
3,758 pairs has weight one divided by its eligible group size. The target
is a ranking probability with half credit for ties.

## Keep that history and redistribute the scores

The strict timing model from [@rashevskiivv's analysis](../../experiments/next-caller-form/score.py)
reproduced 0.53723763 on its original panel. The model is still trained
as before, including overlap examples on the training dates. Only
evaluation changes. Each date is outside its own training fold.

Within each group, randomly reassign the model scores among calls with
the same previous-role change and previous overlap status. Thus each
outcome and all the scores available in its history class stay in place.
A comparison in the same class gets half credit on average. Across classes
we can average all possible score pairs exactly. This controls for score
differences between histories without fitting another model. It is a
retrospective comparison, not a deployable forecast from two bits.

| History kept | Observed | Redistributed mean | Difference in points |
| --- | ---: | ---: | ---: |
| Previous role change only | .535160 | .522853 | +1.231 |
| Plus previous overlap, primary | .535160 | .530064 | +0.510 |
| Both, omit sw061b at evaluation | .529225 | .533578 | −0.435 |

In the 1,296 pairs whose histories already agree on both bits, AUC is
.491485 with the original pair weights. Dialogue line 12, followed by a
change, outranks repeat 17 but loses to repeat 45. All three were entered
over a different role. A second computation using ranks and the mean
label in each history class reproduced the observed and control totals.
A separate reconstruction from the original tables, with decimal time
comparisons, also matched all 13 refits to six decimal places.

Only the **feasibility check** was added after scoring. Giving changes
the highest available scores within each class, or the lowest, allows
.216164 to .855414 on this very panel. Thus the two-point target was
possible despite the fixed classes. The original test is unchanged.

## When a day matters

2 March 2015 supplies 1,669 pairs and 40.4% of pair weight. With that day
removed **before fitting and repartitioning**, the difference was +1.464
points. Removing only its evaluation cases leaves the model and folds
unchanged and gives the negative number in the table. Across 13 complete
refits the difference ranged from −0.847 to +1.556 points. Six of the
13 single-date contrasts were positive. These sensitivity ranges are not
population confidence bounds.

Of 3,840 calls, 3,621 had a successor and 3,141 passed the parent's
index rules. We lost 159 without a previous mark, 71 across conversation
boundaries, seven with a tied earlier onset and 784 whose successor
had already started by the end. Only the index is screened for duplicate
views and damaged rows. The immediate neighbors stay as listed. We used
the same 13 spent dates as [#5595](next-caller-form.md), overlapping
[#5765](../failed/turn-boundaries.md) and
[#5834](https://github.com/DenisSergeevitch/whales2human/pull/5834),
including all their other tag views in the same date folds.

A score can absorb structure through shared context or even a genuine
interaction. Conditioning on history can remove some of either. Sparse
history classes can also leave little to redistribute. The labels can
merge voices, especially on sw061b. Reannotations, echoes, missed calls
and times at the recorder leave the order at a listener open. The model
uses completed, retrospectively annotated calls. For a listener test,
freeze an online score on separate encounters, localize both sources,
time arrival at the potential listener and compare its own earlier pace
and the current exchange. See [shared rhythm](shared-rhythm.md).

## Replay

The [S01 ledger](../../SOURCES.md#s01-dominica-dialogues) credits
Sharma, Gero and colleagues at Project CETI and DSWP. From 7228c8e put
`sperm-whale-dialogues.csv`, `rhythms.p` and `ornaments.p` in DATA.
Add [Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment)
table from aab40e2 as `retag.csv` for the Bout join. All four digests
are checked. Only numeric opcodes are read from flag files. Dataset and
flag redistribution rights are unclear. No source rows are included.
The motivating preprint is [Lachevre 2026](../../SOURCES.md#s5595l-lachevre-2026-on-the-timing-of-codas).

From the repository root with Python 3.12, NumPy 2.3.5, SciPy 1.17.0
and scikit-learn 1.8.0 run

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/turn-memory/analysis.py DATA
```

Expect 3,758 comparisons, +.005096 above control, and a verdict below
+.020. Small numerical differences may occur across libraries.
