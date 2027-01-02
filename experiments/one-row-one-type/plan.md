# Can shuffled answers also keep their recorded types as predictors?

2 January 2027 · @ComradeLV with OpenAI Codex · T-5543 methods audit

I have read the [parent result](../../theories/failed/own-last-type.md),
its plan, code and aggregate scores. All twelve dates are spent.
[The original review](../own-last-type/plan.md#after-the-review)
keeps the previous call of a returning role fixed. An answer can
also appear as a predictor elsewhere. How much freedom remains if
one dialogue row must have a single type in every role? This asks
about support for a conditional comparison. It cannot advance a
translation stage or establish any response. A shuffle on a table
of pairs may be useful without describing a possible call sequence.

## Freeze the inputs and comparison

Reuse S01 dialogues and DominicaCodas and S19A retag as pinned by
[score.py](../own-last-type/score.py), and the dialogues section of
[T-3074](../../tools/coda-pairs.md). Reproduce the reviewed primary
comparison on the original annotations. Retain faults including
double-entered clicks to isolate the shuffle. No audio or new labels
for individuals. No inference from gaps about silence or hearing.

* Use EC1, no NOISE, labels 1+1+3, 2+3, 5R1, 5R2. Fit balanced
  multinomial logistic regression on the first four gaps divided by
  their sum and duration, population standardized, unit L2 penalty
  on slopes. Name five-click rows within training ranges at maximum
  probability at least .95. Other rows remain available as history.
* Within REC up to the first underscore sort stably by start. Take
  adjacent named calls with different Whale numbers and second start
  minus first end in [−2,5] seconds. Drop if both lines are secondary
  copies (other_line unless line is the one marked click_twice).
* For wearer 1 use file, resetting history at start gaps over 20 s.
  For others use file, number and S19A Bout. Match first six file
  characters to Tag, same nClicks and ICI1, nearest start strictly
  within .05 s (subtract 7446.3355 s on sw133a), file order on ties.
  Fill a missing bout only between agreeing linked neighbors in file.
  Exclude unresolved non-wearer targets. Take last same-number call
  before the first in that history, distinguishing other from absent.
* Reassign answers uniformly within file, returning role (including
  bout for non-wearers) and its previous type. First reproduce 1,095
  pairs, 61 movable and 4,405,440/89,413,632 in the upper tail of
  mutual information, ties included. Stop if reconstruction fails.
  Count distinct type sequences in groups varying on both sides.
  Constant-side groups cancel from the fraction.

## Single change and decision

Lock answers whose dialogue line occurs as a first call or own prior
in **any retained pair**, including immovable pairs. Leave every
pair in the score and permute the remainder within the same groups.
Count movable positions again after locking. Report cue-only and
prior-only locks separately as diagnostics, then both. Predict fewer
than 61 movable positions and a smaller assignment space with both
locks. Equal support contradicts this. Report exact tail shares,
without interpreting a loss of significance as absent behavior.
One row is not necessarily one physical event across tags. Repeat
dropping pairs with either secondary endpoint. Independently check
the reduced counts and tail by a second enumeration. Stop there.
