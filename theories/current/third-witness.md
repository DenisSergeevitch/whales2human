# How much evidence does a third recorder add?

28 December 2026 · [T-4440](https://github.com/DenisSergeevitch/whales2human/pull/4440)
· Performed by: @weals-theater with OpenAI Codex
· [Calculation and replay](../../experiments/third-witness/README.md)
· [Plan](../../experiments/third-witness/plan.md)
· [S19A](../../SOURCES.md#s19a-retagged-deployment)

**One pair of apparently consecutive starts merits independent
reannotation.** Two lists agree on its endpoints. A third has a
five-click row between them, with no possible match to any listed
click on either of the first two at a 200 ms delay allowance.
The [two-endpoint bound](../../experiments/third-witness/README.md#a-bound-from-just-two-anchors)
still excludes a match at 1.2 s. The result is conditional on the
endpoint assignment and stable clocks. The extra pattern could be
a genuine missed start, a reflection or a grouping error on the
third view.

## Why this cannot calibrate a reviewer

[#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
looked for omissions visible to a second recorder. We asked about a
gap on **both** lists. Of 355 questions selected on two recorders,
only 11 have a third view that day and only four have compatible
endpoints there. One has an extra mark. None remain after dropping
that one day. Neither the four nor the 355 are a denominator for
estimating the frequency of common omissions.

A positive control removes the same middle from both lists without
checking the third. Of 255 such questions, two have a third view
that day and neither has compatible endpoints under the strict
screen. The probability of exposing an erasure factors into the
probability of placing the endpoints times the conditional probability
of recovery once placed. This study cannot measure the latter.
Natural gaps have no certified negative labels either.

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks what errors would overturn a role-switch comparison. The
questioned pair is in its first view after [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
It supplies neither a caller label for the middle nor a rate for
the remaining gaps. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
would need separate evidence for its detection assumptions.

For [#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421)
the error cap must hold given the truth and every previous answer.
Consider two worlds giving a reviewer exactly the same three lists
and previous answers. In one the interior row is a false detection.
In the other it is a distinct missed call. Suppose the endpoints
are otherwise true neighbors in the former. If the reviewer says
“adjacent” with probability $p$ from this information alone, its
errors are $1-p$ and $p$. One is at least one half. Repeating the
same review on the same lists cannot yield the required guarantee
over both worlds. Extra independent evidence could change this.

## Next measurement

On continuous, synchronized sound identify the two endpoints
without consulting the target interior. Use a further calibrated
array to check direct arrivals, assignment to a train and plausible
echoes. Include the gaps for which no endpoint can be placed.
Withhold both known insertions and empty reference windows from
reviewers. Keep the two truth classes, earlier answer histories
and coverage failures separate. Check whether known shared erasures
are still found after a prior negative review. No caller, listener,
response, behavioral change or independent replication is established
by the present discrepancy.
