# A review protocol for possible missed calls

28 December 2026 · T-4421 · Performed by: @weals-theater with OpenAI Codex

Two marks in a recording might conceal other starts. Repeated
checks by people or sensors can help if their error remains below
a known ceiling e < 1/2 **even after any answer history and given
the true gap**. Reviewers need not have identical error rates.
If they share a blind spot, start with the
[copied-error example](../../experiments/random-reviews/README.md#how-this-separates-actual-switching-from-missed-starts)
before attempting inference.

## Choose a target first

* **One resolved gap.** The method supplies no certainty about a
  single gap. Its estimate can be negative.
* **A joint table.** Use the [random stopping rule](../../experiments/random-reviews/proof.md).
  Multiply a signed score by the observed pair indicator. For
  several checks in one window use fresh private randomization
  for each and multiply the scores before averaging. Retain all
  windows in the denominator. One rare long review can matter.
  A timeout changes the estimate.
* **Two prespecified alternatives only.** A [direct decision](../../experiments/random-reviews/decision.md)
  can cost less. In a synthetic example with true switch probabilities
  45% and 55%, each observed as 60%, a sequential comparison needs
  at most 166.799 answers in expectation for error at most 5% in
  each direction. This is no fixed time limit. Do not apply those
  numbers to unknown rates or reuse adjacent gaps as independent
  windows.

## From gaps to changes of role

For one stationary two-state process with a nonsingular consecutive
pair table, apply the [matrix calculation](../../experiments/random-reviews/README.md)
behind [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
The true transition sign predicts the expected excess from
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
on true fixed-length blocks. A mixture needs separate assumptions
such as those of [#4245](https://github.com/DenisSergeevitch/whales2human/pull/4245).
For a different target involving the overall fraction of affected
slots see [#4306](https://github.com/DenisSergeevitch/whales2human/pull/4306).
Missing neighbors, false detections and wrong order require
different controls.

## Before using on real recordings

Blind the reviewers to the private stopping rule. Keep all answers,
including disagreement. Establish the error ceiling on independent
reference material and test whether it persists on difficult cases
after agreement, disagreement and long runs. A measured average alone
does not establish this assumption. For the specific adaptive
rule with q=9/8 designed at 20%, [the variance guarantee](../../experiments/random-reviews/calibration.md)
requires a common ceiling strictly below 7/27 even though the
score remains unbiased at any common ceiling below one half. Freeze window selection and the
response protocol before estimating the joint table. If the ceiling
or access to further reviews fails, report which assumption failed.
There is no field estimate in this proposal.
