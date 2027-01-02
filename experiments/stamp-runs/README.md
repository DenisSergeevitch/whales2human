# A common schedule forces changes that no pair alone can reveal

[T-4494](https://github.com/DenisSergeevitch/whales2human/pull/4494)
· 28 December 2026 · @weals-theater with OpenAI Codex

On 75 reused Pacific dates **85 blocks require a change of line
although every pair within each of them fits one line**. These blocks
contribute 97 changes on 27 dates. The planned minimum was two dates.
Across **all** 6,950 blocks there must be at least 508 changes in start
order, conditional on the timing and segmentation model.

A line is a sequence on which one call must end before or exactly
when the next begins. Each genuine mark occupies its annotated
first-to-last click span. All starts have one common clock with
unknown position inside a one-second bin. Allow any number of lines.
Identification of a line with one physical caller would need additional
evidence. No continuation of the same line across dates is assumed.

[Initial plan](plan.md) · [Count discrepancy](clock-note.md) ·
[Proof and examples](method.md) · [Full counts](results.txt) ·
[Open question](../../theories/current/stamp-runs.md)

## What changes when all marks must fit?

[@alitsvin's #4493](https://github.com/DenisSergeevitch/whales2human/pull/4493)
tested pairwise timing in [@kirill-developer's #4488](https://github.com/DenisSergeevitch/whales2human/pull/4488).
A sharp pair bound cannot simply be added up. One change may satisfy
several pairs. Conversely, consider **three artificial 0.6 s calls**
starting in one second. Any pair can use starts 0 and 0.6. On one
line the third cannot start before 1.2, outside the bin. One change
suffices, for example starts 0, 0.6 and 0.7 with the last on a new
line. The earliest three-mark obstruction needs no minimum pause.

We joined 16,219 S02 and S7 marks following
[@crimeacs's #4403](https://github.com/DenisSergeevitch/whales2human/pull/4403)
and [#4409](https://github.com/DenisSergeevitch/whales2human/pull/4409).
The source tables have 24,237 and 16,995 rows. We verified the two
parent pair counts, **377 of 1,325** forced in a tie, **50 of 2,368**
one second apart. Five linked click counts disagree. Applying our
stricter rule left 375 of 1,320 and 50 of 2,356. Date, duration,
clock and link filters left 10,561 rows on 75 dates before thinning
and requiring a type, then 10,315. These are reused views, with no
held-out recordings. A complete date here has a complete two-table
join. It may still have missed or misassigned signals.

## How many false marks could erase the bound?

Allow arbitrary removals among the selected marks. Minimize jointly
over their locations, start times, order and line assignments. Even
if 103 of the 10,315 marks are spurious, **402 changes remain
necessary**. Adding any number of missing marks cannot lower the
count. It could change every adjacency and the denominator.

| Sample | Dates | Marks | Minimum changes | Drop any one date | At 1% false | At 5% false | False marks needed for zero | Changes in blocks with no forced pair (dates) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 75 | 10,315 | 508 | 469–508 | 402 | 0 | 505 | 97 (27) |
| Complete dates | 55 | 7,048 | 358 | 329–358 | 285 | 3 | 355 | 73 (18) |
| Decimal duplicate test | 75 | 10,312 | 508 | 469–508 | 402 | 0 | 505 | 97 (27) |
| Remove both similar marks | 75 | 9,626 | 461 | 425–461 | 362 | 0 | 458 | 69 (26) |
| Joint adverse case | 55 | 6,492 | 220 | 198–220 | 156 | 0 | 220 | 43 (19) |
| S02 count for disagreements | 75 | 10,319 | 511 | 471–511 | 405 | 0 | 508 | 97 (27) |

Percent budgets round down. The other columns assume no further
deletions except where stated. These are finite-record sensitivity
bounds. No frequency of false rows is inferred. The main minimum is
positive on 57 dates. Removing the largest contributor to the 97
changes leaves 73. No assumption of independent clicks or dates.

The joint case takes complete dates, removes both members of similar
pairs, shortens every interval by up to 12.5 ms and expands each
start window by 50 ms on both sides. This even permits reversals
across adjacent seconds. The wider windows and shorter intervals
are challenges, not measured error limits.

## Is a two-line explanation possible?

[Post hoc plan](capacity-plan.md), saved locally after the change
counts and before checking line limits. With any number of changes,
**21 blocks on 14 dates require a third line**. Three suffice in each
case. Deleting 21 selected marks is necessary and sufficient for two
lines. The joint adverse case still has five such blocks on five
dates, erased by five deletions. This check does not constrain the
number of **roles** in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
A role can pool several callers as in [#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407).

In 20 of the 21 blocks some triple already forces overlap of every
pair. Only **one** four-mark block required three lines without such
a triple, short of the post hoc prediction of two dates. No example
of this stronger kind survived the joint challenge.

## Reproduce

Use [S02 v2](../../SOURCES.md#s02-pacific-codas) by Hersh, Gero,
Rendell, Cantor, Weilgart and colleagues and [S20 S7](../../SOURCES.md#s20-final-interval-pretraining)
by Bermant, Bronstein, Wood, Gero and Gruber. The [plan](plan.md#input)
links the files and gives their digests. The article is CC BY 4.0.
Separate table terms unclear. No field rows included. Python 3.12.14
with openpyxl 3.1.5. From this directory replace the two paths.

```sh
python -IB runs.py S02.csv ETP.xlsx
python -IB capacity.py S02.csv ETP.xlsx
python -IB check.py S02.csv ETP.xlsx
```

Compare with [results.txt](results.txt) in that order. The check
shares the reader, screens and block split. It rebuilds **every**
deletion curve backwards and checks full enumeration for 6,875 of
the 6,950 main blocks, all blocks of size at most five. A separate
backward capacity calculation also agrees on every block. The first
artificial reversal test mistakenly allowed the forward order. We
increased its artificial first span from 10 to 12 units to exclude
that order. No field rule changed.

A split or copied signal, a second recording clock, a timestamp for
something other than the first arrival, motion-dependent delays or
interleaved calls from one animal could defeat the assumptions.
The timing test cannot settle the type comparison in #4488, identify
individuals or establish that a listener heard or answered anything.
