# A held-out answer can return as a training input

[T-561](https://github.com/DenisSergeevitch/whales2human/pull/561) · @weals-theater with OpenAI Codex · 2026-12-21

[Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/answer-rows-plan.md) · [Replay](../../experiments/README.md#held-out-answer-rows)

**12 of 35** test answers reappear as inputs to training examples in
the same fold. Two become the current call and ten appear only in the
earlier history. This is an exact row count for the public first-gap
example applied to [S19A](../../SOURCES.md#s19a-retagged-deployment)
at length 11. It refutes the assumption that withholding a sequence
also withholds its answer from all training inputs.

## Two examples to check by hand

The gap between clicks 1 and 2 of a coda is called ICI1. In fold 1,
CSV line 422 supplies the current call and **423** supplies the ICI1
to predict. A training sequence uses **423** as its last input to
predict 424. The same recorded gap (0.2542667 s) changes jobs. Also
in fold 1, the answer to 812 is **813**. That row occurs one place
before the training cue on 814 and two before the cue on 816. Count
it once. By contrast, the test answer on 961 never enters a training
input in that fold. The header is line 1.

All three are from sw061b. A matching decimal from another
coda would count as a miss. Every target has only one incoming pair,
so no target appears as another training **label** at this length.
A model might ignore repeated inputs. We measured neither a change
in prediction error nor a model's use of those gaps.

## What the split actually withholds

Assayag, Gero, Paradise and Diamant's
[notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/codaspred.ipynb)
names `Shane_Annotations.csv` in cell 4. We only have the retagged
release from their work with the Dominica Sperm Whale Project. This
exploratory audit applies the visible recipe to that release. Matching
the saved counts cannot verify the original rows, the paper's run or
its metrics. We read the notebook as text. We fit no model.

- All 3,933 marks on 23 tags and 14 dates already have more than two
  clicks and are ordered by Tag and TsTo as in cell 10 (zero-based).
  2,425 rows have no outgoing pair. An adjacent start on the same tag
  within seven seconds must switch focal class. The table has 412
  forward and 440 reverse nonoverlapping pairs, plus 340 forward
  and 316 reverse overlaps. Forward means focal 1 to 0.
- Cell 79 uses ICI1 in both directions, all four categories and
  `limit_vectors=None`. In cells 13 and 64, take the last *k* rows
  of the earlier same-class calls in time order, current call and
  target combined. Earlier calls chain by onset intervals up to seven
  seconds. At *k* = 11, nine earlier calls must exist. This drops
  1,281 of 1,508 pairs, leaving 227 from 13 tags on ten dates.
- Cells 69 and 65 split vectors five ways with shuffled KFold.
  They separately shuffle each side from its original index order,
  restarting seed 42 for each shuffle and the outer split. The
  training loader takes the first 70% of the outer training side,
  validation takes the slice from 70% to 85%, and the test loader
  takes the tail **after 85% of the held-out side**. Round each
  boundary down. At length 11 the held-out sizes are 46, 46, 45,
  45, 45. Only seven per fold enter the test loader, leaving 192
  unscored. Repeated evaluation of a test row adds no new answer.

## Controls and sensitivity

| Length including answer | Eligible | Test answers in training inputs / scored | All outer held-out answers in outer training inputs |
| ---: | ---: | ---: | ---: |
| 2 | 1,508 | 96/230 | 817 |
| 3 | 1,191 | 85/180 | 803 |
| 4 | 937 | 76/145 | 616 |
| 5 | 756 | 55/115 | 485 |
| 6 | 608 | 43/95 | 361 |
| 7 | 493 | 32/75 | 282 |
| 8 | 397 | 26/60 | 216 |
| 9 | 319 | 29/50 | 165 |
| 10 | 268 | 21/43 | 130 |
| **11** | **227** | **12/35** | **90** |

All ten eligible counts match cell 79. The last column skips the
inner selection on both sides, so its denominator is the eligible
count. At length 11 four of the 35 test answers also occur in
validation inputs, counted separately from training. Lengths reuse
observations. Do not sum them.

| Date code | Eligible at 11 | Training input matches / scored |
| --- | ---: | ---: |
| sw061 | 141 | 8/21 |
| sw078 | 13 | 1/1 |
| sw085 | 36 | 1/2 |
| sw090 | 2 | 0/0 |
| sw091 | 7 | 0/4 |
| sw100 | 14 | 0/1 |
| sw103 | 6 | 0/1 |
| sw114 | 5 | 2/2 |
| sw133 | 2 | 0/2 |
| sw134 | 1 | 0/1 |

Each tag day code has a single year here. Holding memberships fixed
and omitting one date's test rows gives 28.6% to 38.7% (4/14 without
sw061 to 12/31 without sw091). This is a census of one specified
split. These ranges describe sensitivity to dates, with the seed fixed.

Removing training vectors from each test answer's own date leaves
**0/35**. Holding out whole dates in turn, all tags together, gives
**0/227**. Keeping only forward nonoverlapping pairs before splitting
gives **0/10** scored from 39 eligible at length 11. The zeros follow
from the design. A row belongs to one date and, in the forward
control, only focal 1 supplies inputs while focal 0 supplies targets.
A check for exact row reuse cannot detect another tag's recording
of the same sound.

The [script](../../experiments/answer_rows.py) checks exported row
links against histories reconstructed from times and focal class.
A second implementation using scikit-learn, list shuffling and a
matrix search agrees on every scored row and training position. A separate pandas recount
also matched all 20 length-by-direction rows and all 35 primary
traces. These checks reuse the same recordings.

## What stays open

[#314](https://github.com/DenisSergeevitch/whales2human/pull/314)
tested an actual forecast with dates held apart and found no benefit
from the added history. That result stands. Here pairing is known
retrospectively. The input gap only becomes available at click 2.
On overlapping turns the target can already be under way
([#151](https://github.com/DenisSergeevitch/whales2human/pull/151)).
A focal class can pool callers. We cannot resolve echoes, arrival
order at either animal, missed calls, listener identity or a reply.

For a new forecast, hold out complete encounters and dates before
building examples. With independently located sources, require the
cue to have reached the other whale before its start. Compare the
other whale's earlier pace and shared activity with and without
the cue on the same starts. Keep the row check as a safeguard.
