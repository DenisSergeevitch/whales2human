# Can rare long reviews undo a hard limit on recognizing missed starts?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory mathematical plan. The hard-budget obstruction, a candidate
gate and a possible proof strategy were known when writing this.
The proof, numerical checks and comparisons are to be completed after
recording this plan. No field data.

## Question

Ask repeatedly whether a pair of successive recorded starts was truly
adjacent. A wrong answer may be much more likely on some gaps than
others. [T-4281](https://github.com/DenisSergeevitch/whales2human/pull/4281)
showed how to use repeated reviews under a finite list of response
rates and why a universal finite cap can fail with no such list.
[T-4306](https://github.com/DenisSergeevitch/whales2human/pull/4306)
bounds the ambiguity of an affected fraction at a fixed depth.
[T-4420](https://github.com/DenisSergeevitch/whales2human/pull/4420)
asks when an audit of **different** roster entries can stop.

Here one difficult gap can use arbitrarily many answers with very
small probability. Can we recover the same joint tables as with
perfect gap checks, with finite average work and finite second
moment even when reviewer errors depend on earlier answers?
How fast may the tail of the work decay? This would let us apply
the adjacency construction behind
[T-4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
to the switching contrast in
[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Keep the true two-state, recording and visibility assumptions
explicit when applying it. No attempt to label an individual gap
with certainty.

## Hypothesis and alternatives

For each gap the correct answer is fixed given the underlying
history. Conditional on it and each answer history, the next
answer is wrong with probability at most $e$, $0<e<1/2$.
The answer mechanism cannot see private sampling coins. It may
vary with the entire recording, gap, regime and previous reviews.
No finite list of probabilities. We predict a signed score with
conditional mean equal to the true bit and a uniform second moment.
Test a candidate critical exponent

$$
 \gamma_*=-\log(4e(1-e)).
$$

Specifically try to obtain finite expected $\exp(\gamma T)$ for
every positive $\gamma$ strictly below this threshold, where T
counts answers to one gap. Seek a converse including equality
even for independent votes with one unknown fixed rate per gap.
Rival possibilities include a smaller attainable exponent, a
counterexample to the proposed converse, or dependence defeating
the moment bound. Compare to a fixed cap, to a stopping rule
randomized independently of answers, and to a shared-error model
with only marginal accuracy. Distinguish signed scores from actual
truth bits.

## Candidate and tests

After t answers write S for the running difference between yes and
no. Start at probability one half. Telescope successive changes of
the majority indicator with ties counted as half. Make later
increments rare and weight them by inverse survival probability.
The candidate survival envelope uses the running minimum of
$\exp(-b t-a|S|)$, where $a=\log((1-e)/e)/2$. Try
$0<b<-\log(2\sqrt{e(1-e)})$. Bound the chance of returning to a tie
from both sides using exponential moments of responses. To seek a
lower limit, transport the absolute output on stopped prefixes from
the two nearest permitted rates to a fair coin. Check the boundary
case separately. Compare the argument with random truncation and
analyticity results for coin simulation.

* Use exact rational examples starting at e=1/5. Compare path
  enumeration with a state recursion for small depths. Keep
  unweighted truncation bias, remaining probability of another
  question and second moments separate. Include one adaptive
  response mechanism and an explicit violation of a key assumption.
* Give a finite-sample implication or honest power obstacle for
  one joint switching calculation. Check signs by an independent
  direct multiplication. Compare at least two gate choices, including
  an answer-independent one, by cost, second moment and tail.
  Do not call an unbiased estimate a noiseless observation.
* A positive conclusion requires proof for every allowed history
  and a matching converse for any claimed sharp exponent. If only
  a sufficient range can be verified, report that gap. A mismatch
  of exact replays or a failed assumption blocks use until explained.

Synthetic laws only. No independence of adjacent gaps in the same
recording will be used to count independent windows. The recording
model, external calibration of the error ceiling and the cost of
obtaining fresh answers are separate limitations.
