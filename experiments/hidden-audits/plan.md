# Which answers should be checked against known truth?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## The decision

Two reviewers say yes or no about the same binary fact. Given the
truth and each reached earlier answer, each is supposed to err at
most 20% of the time. This is the two-step part of
[#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421).
Can we refute that bound if only some completed reviews have an
independent, exact truth label? A revealed label must be correct.
The chance of **revealing** it may depend on the truth and transcript.
Keep every reviewed question in the denominator, even when truth
is missing. Never count unrevealed examples as known negatives.

I expect a conflict with the usual preference for auditing disputes.
My joint prediction for the balanced replay below is that

1. revealing truth on **all disagreements** is compatible with
   the 20% bound, while revealing only one agreement type can
   refute it with strictly below 20% overall disclosure,
2. a prospective, sequential check of double negatives reaches at
   least 80% power at 500 paid verifications, ahead of the same
   rule on double positives.

Keep any failure. A counterexample on a known distribution tests
a proposed procedure. It supplies no independently measured rate
of missed natural starts, caller switches or listener responses.
There is no biological prediction or temporal split.

## What is already known

[#4306](https://github.com/DenisSergeevitch/whales2human/pull/4306)
uses disagreements with independent review to bound omissions.
[#4440](https://github.com/DenisSergeevitch/whales2human/pull/4440)
has a possible shared gap but no established truth. Here the null
allows history-dependent errors. We ask about its **compatibility**
with a distribution of selectively labeled answers and the price
of refuting it. [#4437](https://github.com/DenisSergeevitch/whales2human/pull/4437)
asks a different question about estimating a target under valid
reviews.

I have already run the [#4446](https://github.com/DenisSergeevitch/whales2human/pull/4446)
insertion experiment and seen its complete aggregate table. The
primary unsaturated energy and template counts imply the following
fixed weights for the original two binary decisions, energy first.

| Exact truth | −− | −+ | +− | ++ |
| --- | ---: | ---: | ---: | ---: |
| No addition | 6389 | 491 | 67 | 61 |
| Addition | 4798 | 2658 | 37 | 62587 |

Normalize each row separately and give additions probability 1/2.
Repeat the population calculations at probabilities 1/5 and 4/5
and in reverse review order. Use only these aggregate weights.
The [S07](../../SOURCES.md#s07-wham-clips) backgrounds of #4446
were a single reused panel. These are artificial additions with
known timing and presence, never naturally verified calls. No audio
or file-level data are needed.

The table suggests that assigning hidden agreements to the agreed
class can make the dispute audit pass. A rough calculation already
suggests that a double-negative audit may have about 80% power.
The algorithm and full numerical results are still to be checked.
This is design work on a specified law. No p-value on old data.

## Exact population check

Seek a necessary and sufficient completion of a finite binary review
tree by hidden truth masses, given a probability distribution of
observed histories and revealed truths. Allow early stopping or
additional choices selected before the next answer. Truth may
affect the stopping and the final disclosure. No assumption of equal
error or independence. Aim for a recursion by feasible intervals
and explicit cross-check against linear constraints. Include a rule
that can extract a linear inequality violated by incompatible
distributions. State what changes if completion is required to obey
known random disclosure probabilities.

For two answers compute the lowest **infimum** of the probability of
verifying truth to get incompatibility. In the design calculation,
reveal with one fixed probability in [0,1] per transcript, independent
of truth given that transcript. In the **null comparison** assume
only that revealed truths are correct. Do not rely on the design
probabilities to extrapolate from verified cases. This distinction
protects against selective missing verification. Optimize over all
four probabilities, compare with disputes only and each agreement
type alone. Treat equality carefully. I expect finitely many linear
constraints and a fractional budget problem per constraint.
Do not claim a finite-sample guarantee from a population violation.

## Prospective sequential check

On each new question with both answers, pay to learn the truth
exactly on double negatives. Start a score at zero. Add two for
a verified false double negative and subtract one on **every**
negative then positive. Otherwise keep the score. Stop and reject
on reaching or crossing eight. Compare a separate test reversing
both signs. The first is primary. Do not select the better one
after the new stream or claim a joint 5% bound for two tests.
Show a false-alarm bound of at most 5% at any stopping time using
a factor of 3/2 per score unit. Require the null to hold conditional
on the entire past between questions. Prior outcomes cannot be
used to choose the current test retroactively.

Compute each rule's power at 100, 250, 500 and 1,000 verifications
under prospective independent sampling with replacement from the
balanced replay law, with no separate limit on unverified reviews.
Count the verification that triggers a rejection. Report the first
integer budget achieving 80% through 1,000 or absence in that range.
Include the number of questions expected to collect a fixed quota
without early stopping. Use an exact recursion or certified bounds
narrower than one millionth, with a second implementation for
smaller budgets. This is hypothetical repeated sampling from a
fixed probability table. Reusing the files cannot supply independent
observations of this quality in the field.
