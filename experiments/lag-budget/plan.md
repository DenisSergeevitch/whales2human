# How many same-source lags settle excess switching?

28 December 2026 · @weals-theater with OpenAI Codex

The closest results are [#4497](https://github.com/DenisSergeevitch/whales2human/pull/4497),
which can audit a named off-diagonal classification probability for
three roles with exact shares, and [#4508](https://github.com/DenisSergeevitch/whales2human/pull/4508),
which checks a specially selected pair in a pooled binary record.
Here every role has a label, errors are possible, and the additional
observation is only **whether two starts j true transitions apart
came from the same source**, averaged over stationary pairs.
No source names, conditioning on reported labels, comparisons
linked to each other or shared encounters. Can an audit of the
adjacent switching rate in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
settle the [shuffle contrast](https://github.com/DenisSergeevitch/whales2human/pull/3974)?
See the [chance guide](../../theories/current/chance-summary.md).

## Setting and target

Fix k≥3 underlying roles and k recorded labels. The hidden path is
a stationary positive first-order Markov chain with transition P.
A transition gives a missed event or a recorded label with fixed
probabilities depending on the transition, independently given the
path. Include positive probability of all labels and allow a strictly
positive miss rate. No spurious or reordered events. Assume the
reported pair kernel Q is invertible. Know its stationary frequencies,
the reported lag-two kernel and the probability of true adjacency in
each reported pair as in #4497. Equivalently for the upper bound one
may supply a matrix W similar to P from that reconstruction.
Use the true shares in one design and withhold them in the other.
Even allow exact class accuracies conditional on true retained class.

For fixed n≥3 true events let H be the expected number of adjacent
changes minus the expected count after uniformly permuting the same
true roles within the block. Distinguish its sign, including zero.
Also consider recovery of the full curve for all n and the true
adjacent change rate. A query returns the exact population probability
of equal true roles at a chosen positive integer lag. This is one
scalar, not the entire joint table or a sample size. A lag counts
actual events, including misses, requiring an independent means to
count them. Seek worst-case counts for deterministic procedures, even
if they can choose later lags using earlier answers.

## Predictions and previously known leads

Predict that min(n−1,k−2) distinct lags suffice and may be needed
for a fixed sign with known shares. Without shares predict
min(n−1,k−1). For the whole curve try k−2 and k−1, respectively.
Check the equal-share exception, singular spectra and repeated roots.
Do not infer a need for these counts at every parameter setting.

These conjectures follow preliminary algebra, before any numerical
tests. Powers of P obey a linear recurrence. To seek lower bounds
fix the complete marked law including miss positions. Change the
hidden basis near an accurate posterior as in #4497. Try one large
stationary share and k−1 smaller equal ones. Skew perturbations on
the centered subspace may vary the weights on distinct modes while
preserving all diagonal accuracies. A different perturbation may
move the shares under that same accuracy constraint. Test whether
the image contains a relatively open set. To reverse signs even for
adaptively chosen lags, try generic spectra avoiding the countably
many accidental coincidences of integer powers. Parameter counting
alone is insufficient. If only a lower bound for a preselected set
is established, label the limitation.

## Checks and failure conditions

* Prove sufficiency from the supplied quantities, with no need to
  identify named sources. Independently compute expected changes
  by summing all true paths of lengths 3 to 7 for k=3,4. Check the
  recurrence through n=30 against direct matrix powers with rational
  entries. Include a nonsymmetric transition and a repeated eigenvalue.
* Check the lower-bound rank by rational arithmetic for k from 3 to 8.
  Seek a four-role positive rational pair with the same true shares,
  full marked law, exact class accuracies and adjacent change rate,
  but opposite signs at n=3. Seek the corresponding three-role pair
  without known shares if feasible. Use rational row and column
  perturbations around an accurate posterior, trying at least 99%
  accuracy and a common 1/4 miss rate. Report any relaxation.
  Require full word equality by operator identities and check all
  short words through length four separately, including misses.
* A wrong recovered sign or two admissible mechanisms with identical
  proposed sufficient inputs and different H defeat the upper claim.
  A rank failure in an example is inconclusive. An adaptive design
  using fewer single-lag probabilities uniformly defeats a necessity
  claim. Report any restrictions and unresolved parts. Do not treat
  independent event pairs as independent encounters. No recordings,
  predictions of behavior, identified callers or progress update.
