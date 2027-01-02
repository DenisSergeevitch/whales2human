# Replay the conditional return test

T-4100 · [Question and result](../../theories/failed/joint-pause.md)
· [#4100](https://github.com/DenisSergeevitch/whales2human/pull/4100)
· Performed by: @weals-theater with OpenAI Codex

[First plan](plan.md) · [Scores](score.txt) · [Recount](check.txt)
· [Follow-up](annotation-plan.md) · [Common time](overlap-plan.md)
· [Raw mark counts](annotation.txt)

## Inputs and commands

Follow [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Tiago A. Marques supplied the analysis supplement. Credit the original
multi-site field teams including the Dominica Sperm Whale Project for
collection. Obtain the unmodified `clall.txt` through the supplement.
No separate licence identified. The file stays outside this project.
The [first plan](plan.md#input-and-unit) specifies hashes. The program
reads the clock literals in [T-429](../next_click.py) without executing
that file. In a sparse checkout pass `--clock PATH` to a separate copy
of the same source. The program requires the pinned inputs.

Tested with Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2. Set CLALL to
the original local file. From the project root run

```sh
python3 -IB experiments/joint-pause/score.py "$CLALL"
python3 -IB experiments/joint-pause/check.py "$CLALL"
python3 -IB experiments/joint-pause/annotation.py "$CLALL"
```

The synthetic comparison gives −0.010 if the base probability 0.5
is correct and +0.010 when the probability rises to 0.6. Additional
checks change future clicks, insert one exactly at the decision,
truncate the trace and give both tags the same decision time.
[check.py](check.py) reconstructs the ordinary trains, matched runs,
eligibility, outcomes and greedy spacing separately from the same
raw arrays. The score is checked on the primary design matrix by
Newton regression and a different expression for the loss difference.
All 2,047 decisions matched. This checks computation on reused records.

## Decision flow

Read both tags on the first listed pair for each of the eight T-429
dates in declaration order. Consecutive dates stay in one evaluation
group, yielding seven groups. Each group in [score.txt](score.txt)
is tested once on models trained on the rest. No pair involving the
tag with the known clock break enters. Gaps through B's own time and
the A clock cutoff are classified with a 0.25 s delay. The time
offset and exposure definition are conventions. Clock drift and
variable propagation cannot be checked on this table.

There are 736,072 distinct marks on 16 lists and no duplicate times
within a list. Of 522,787 ordinary B marks across the two directions,
516,076 lacked the required gap, 1,215 had a pending raw click and
987 lacked the initial run. Another 557 failed the first-to-last
extent check. The B activity and depth screens removed 41 and 54.
On A these screens removed 1,130 and 24. Removing 215 opportunities
with recent evidence of shared clicks and spacing out 441 left 2,047.
Spacing operates jointly on both directions. The three-second outcome
windows are disjoint. Histories can overlap. At 75 seconds spacing,
934 decisions remained with 32 joint gaps and 12 returns.

* With a joint gap, the capped wait averaged 2.699 s, versus 2.534 s
  otherwise. The first subsequent mark in the three-second window
  occurred on A in 25 cases and on B in six cases. In 24 neither
  returned. The exposure already treats the two clocks differently.
* The baseline Brier score was 0.236577 against 0.236931 with the
  proposed update. Gains spanned −0.000627 to +0.000177 on omitting
  groups and −0.001550 to +0.000538 in the descriptive bootstrap.
  Five groups contained both states. None of these comparisons
  resolves the shortfall in joint gaps and observed returns.
* The three-click confirmation gave −0.000240 and the any-mark test
  −0.000234. Removing even future evidence of shared trains gave
  −0.000381. The two alternate travel delays gave −0.000163 and
  +0.000002. The later control flagged 238 windows versus 55
  for the cue. Rotation preserves counts within date and direction.
  It moves all 55 flags among 1,065 positions in mixed strata.
* To bound all odds multipliers f at least one, partition f/(1+f)
  from 0.5 to 1 into 2,048 equal intervals. At any positive observed
  return, gain increases with f. At a miss it decreases. Take the
  favourable endpoint separately per observation, then maximise
  across intervals. The numerical upper bound is about 0.00000124
  against a target of 0.001. At f=1 the gain is exactly zero.
  This leaves open a decrease in odds or a context-specific rule.

## What the apparent pauses contain

The raw audit followed the primary result. In 2019 there were five
quick returns in 47 paired gaps against 15.93 expected. The other
dates contributed four in eight against 2.51 expected. In 37 of the
47 cases the second list of the pair supplied B. It is the list
flagged for missed buzzes in the [known faults](../../tools/known-faults.md).
Check for raw marks and for three consecutive raw marks with both
gaps at most 0.25 s. No field interpretation of a fast triple is
assumed. The following counts are pairs with a mark or a triple on
at least one list, over the same 55 decisions.

| Portion of the gap | Any raw mark | Fast triple |
|---|---:|---:|
| The respective three seconds on each list | 46 | 45 |
| The 2.3 s intersection on the common clock | 42 | 41 |
| The 1.6 s common core across all three delays at fixed anchors | 41 | 40 |

The first comparison gave 40 and 39 in 2019 alone. In the 2.3 s
intersection, 29 pairs had marks only on A, four only on B, nine on
both and 13 on neither. Quick returns on B numbered eight, zero,
zero and one respectively. This is a measurement check after seeing
the primary scores. The windows are not independently validated
episodes of acoustic silence.

The [second annotation check](second.md) now uses the verified
S2648R supplement on the same 47 pairs.
BUZZ intervals overlapped 47/48 windows with a rapid triple and 3/46 without one.
The check adds no new encounter or primary forecast.

## Can an arbitrarily small increase help?

The [extra check](slope-plan.md) was designed after the primary
bound left a very small positive gain possible. With reference
probability p and factor f > 1, set v = 1 − 1/f. The change in the
probability for a joint gap is v times h, with
h = p(1−p)/(1−v(1−p)). Thus Brier gain divided by v equals
2(y−p)h − v h². On [0,1] both h and v h² increase. For an upper
bound over each subinterval use h on the right in every positive
term, h on the left in every negative term and v h² on the left.

[slope.py](slope.py) uses the fitted probabilities as exact binary
fractions with rational date weights. Four subintervals cover the
whole range from no increase to an infinite multiplier. The largest
upper limit, [rounded up](slope.txt), gives
gain ≤ −0.000320954 (1−1/f). **Every common increase hurts this
forecast on these fixed observations.** The support rule for a
biological comparison still fails. Different multipliers by state,
other fitted reference probabilities and new data remain open.

```sh
python3 -IB experiments/joint-pause/slope.py "$CLALL"
```

## Updated coverage check

The [rapid-run test](rapid-runs.md) after [T-3718](https://github.com/DenisSergeevitch/whales2human/pull/3718)
by @sergey-nechaev shows that two pairs supply 52 of 55 joint gaps.
Removing rapid runs retrospectively leaves just 26 joint gaps. The
original support conditions still fail. The filter can use later
reports. See its [separate plan](rapid-run-plan.md).
