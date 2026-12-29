# When all reviewers miss the same evidence

T-4459 · 28 December 2026 · @weals-theater with OpenAI Codex

[Initial plan](plan.md) · [Proof and assumptions](proof.md) ·
[Short result](../../theories/current/blind-gaps.md) · [Outputs](results.txt)

**One permanently misleading gap in sixty can erase the hidden
switching sign in either benchmark, even after unlimited reviews.**
A smaller fraction cannot, given the model. This fraction counts
all retained gaps, including the easy ones. It is not a per-vote
error rate.

## Example

In the two synthetic processes of
[#4421](https://github.com/weals-theater/whales2human/blob/5c77ddfeb3c5226abaa9bb8fb658d6f66b007b23/experiments/random-reviews/price.md)
the reported roles change 60% of the time. Without audit errors
the neighbors in the record are neighbors in truth with probability
3/4 in one process, 11/12 in the other, in **every** reported
pair. The true roles change 45% and 55% of the time respectively.
One process changes less often than its shuffle and the other more.

Now observe only reported roles and a majority answer about
adjacency. Keep each of those two observed yes rates p in its
respective experiment. Allow each new vote on nonblind gaps a
conditional error probability up to 20%. A blind gap can mislead
every reviewer. The table gives the **smallest percentage of all
gaps that can be blind while allowing a tie with the true shuffle**.
Any larger budget allows the opposite sign.

| Votes per gap | p=3/4, either label model | p=11/12, uncertain labels | p=11/12, perfect labels |
| ---: | ---: | ---: | ---: |
| 1 | 0 | 0.2083% | 6.2500% |
| 3 | 0 | 0.5432% | 7.3661% |
| 7 | 0 | 1.2642% | 8.0459% |
| 15 | 1.4325% | 1.6170% | 8.2979% |
| Unlimited | 1.6667% | 1.6667% | 8.3333% |

For p=3/4, seven votes still permit a tie without any blind gaps.
For p=11/12, knowing both retained roles exactly increases the
unlimited threshold fivefold. With uncertain labels the construction
still reports each true role correctly more often than incorrectly
among its retained occurrences.

This concerns **the sign among all allowed processes**. It does
not measure how many errors would make the two particular benchmark
processes identical to one another. Each is compared to new rivals
with its own observation law.

## What must be measured

* A binary Markov law for true starts has stationary transition
  probabilities of missing or assigning either label. The observed
  stationary mark sequence must itself be Markov with symmetric
  switch rate s>1/2. Keep the two endpoint marks with every audit.
* In the population, the same p must apply to the released yes
  fraction in all four mark pairs. Sample gaps representatively.
  At infinite review, allowing uncertain roles, the threshold is
  (2s−1) times the distance from p to 1/(2s).
* Estimate the risk of systematic blindness on separately verified
  hard examples. Agreement alone cannot certify reliability. Test
  the conditional ceiling after earlier errors as well. If each
  answer is saved, its history may give more information than
  the majority. The [last section of the proof](proof.md#additional-observation-after-the-planned-argument)
  gives two reasons to check which law actually applies.

These are population statements. They do not give a confidence
limit for an estimated table or a bound on a particular list of
calls. They do not validate the binary model on any recording.
Blocks used in the shuffle link must be independently selected
true blocks of at least three starts.

## Checks

From this directory with the Python standard library (checked on
CPython 3.12.14), no inputs, randomness or setup needed, run

```sh
python3 -IB construct.py
python3 -IB audit.py
```

[construct.py](construct.py) verifies the planned grid by rational
arithmetic. All 2,040 boundary cases matched, including 275 ties
requiring no blind gaps. All reversed within an extra 1/1000 of
blind budget. This is a grid of parameterizations, not independent
data. The formulas and reset idea were candidates before the checks.

[audit.py](audit.py) reuses the generators. It separately solves for
the next retained state from the true transition matrices, sums over
hidden paths, and checks every mark and released answer string through
length five against its specified law. It enumerates ceiling error
patterns directly and independently computes the shuffle score on
all true blocks of lengths three and eight. The 60 benchmark runs
including controls and repeated parameterizations gave 40,920 exact
string checks and 15,840 block scores. The general claims rest on
the proof. The final observation on full finite transcripts follows
the planned argument and was not a separate prediction.

## Related tests

* [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
  studies the margin on one fixed roster.
  [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
  explains why missed starts can obscure switching.
  [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
  supplies the accurate audit identity and shuffle link used here.
* [#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421)
  and [#4437](https://github.com/DenisSergeevitch/whales2human/pull/4437)
  study the price of answers under conditional accuracy.
  [#4446](https://github.com/DenisSergeevitch/whales2human/pull/4446)
  asks whether two reviews of the same background can fail together.
  Here the object is the permitted **fraction of gaps** where any
  number of reviews may fail systematically.
