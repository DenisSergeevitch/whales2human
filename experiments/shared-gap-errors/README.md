# T-4281 · When the same gaps fool several reviewers

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Two reviewers may miss the same intervening call because the gap
is hard. What review design can still distinguish a population
with both excess alternation and persistence from one with only
one sign? In the model below it matters **how often we revisit a
gap, how many gaps we visit together and how long the window is**.

For two visible switching levels and three possible reviewer
response rates, six answers in a window of 14 retained marks are
enough in exact probabilities. Some calibration windows need five
answers on just one gap. Other windows can use two answers on each
of three specified gaps. Five answers in total can fail at any
window length. Allowing at most four answers on any one gap can
fail even if every gap is reviewed.

[Short account](../../theories/current/shared-gap-errors.md) ·
[Plan](plan.md) · [Proof](proof.md) · [Checks and power](checks.md)

## What is being recovered?

For a true block of m binary roles with counts a and b let S be
the number of changes. [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
compares S with 2ab/m, the mean under a uniform permutation.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
examines switching when registration is incomplete. In a stationary
two-state Markov regime with transition matrix P and second
eigenvalue λ = 1−P₀₁−P₁₀, for **fixed unselected true blocks**
of m ≥ 3 the sign of E[S−2ab/m] is opposite to the sign of λ.
Indeed the lag-j probability of a change is 2π₀π₁(1−λ^j) for
stationary probabilities π. Subtracting the permutation mean
in expectation gives

    (4π₀π₁/m) Σ_{j=1}^{m−1} (m−j)(λ^j−λ).

Every term has the required weak sign, strictly at j = 2 if
λ ≠ 0. [Earlier derivation](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/proof.md).
This interpretation changes if one selects blocks by their
observed counts, retained length or times. The inference here
concerns which true λ values occur in visible regimes. It does
not reconstruct a specific missing call or identify an animal.

## Assumptions behind the joint result

* Each sampled window has N consecutive **retained** binary marks
  in their stationary law. One two-state Markov regime governs the
  window. A true transition can be missed or recorded with either
  label. Recording and labeling probabilities may depend on both
  states. There are no false starts. Keep the irreducibility,
  stationarity and registration assumptions in the [proof](proof.md).
* Within a visible regime, consecutive retained marks have nonzero
  covariance. At most r ≥ 2 distinct true λ values occur across
  such regimes. The number of regimes per value is unrestricted.
  This includes zero if present. No recovery of invisible regimes.
* A question asks if two **successive retained** marks really were
  consecutive. We can inspect only internal gaps of the chosen
  window. A reviewer answers yes with gap-specific probability U.
  For every gap, U ≤ e if at least one event is missing and
  U ≥ 1−e otherwise, for 0 < e < 1/2. Across all positions,
  windows and regimes together there are at most K ≥ 2 such
  probabilities. Their values and frequencies are unknown.
* The rates can depend on all states and marks and on each
  other. Conditional on the full history and the vector of rates,
  every response is an independent draw. This allows reviewers
  to err together because of common difficulty. It excludes shared
  guessing or copying after conditioning. The [counterexample](votes-check.md)
  shows why that distinction matters.
* The investigator knows the probability law of each assigned
  experiment, without sampling error. Assignment can be randomized
  over independent windows. The answer limits are maxima per
  window, including calibration windows.

## Sharp requirements

Set n = 2r−1. The three limits below work **together**. The first
two are necessary in the worst case even with arbitrary length
and no other answer restriction. The length is necessary at the
minimum total answer budget. Even deciding whether both strict
signs occur can require these resources.

| Levels r | Rates K | Answers per window B | Allowed on one gap L | Marks N at B |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 2 | 3 | 3 | 14 |
| 2 | 3 | 6 | 5 | 14 |
| 2 | 4 | 9 | 7 | 14 |
| 3 | 3 | 10 | 5 | 20 |
| r | K | (K−1)(2r−1) | 2K−1 | 6r+2 |

The [constant-channel case](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/noise.md)
of #4245 had one rate for each answer truth. At K = 2 we recover
those budgets here under the stated separation. With no finite
support bound there is no universal finite review budget, even
with a very small positive error ceiling. Independent reviewers
alone provide no such support bound.

## How to use the result

1. Decide whether it is defensible to impose a small list of
   possible error probabilities **before** interpreting a rank.
   Reserve random windows for a calibration arm. Draw a random
   gap per window and request 2K−1 separate answers. The frequencies
   of runs of initial yes answers give moments of the response rate.
   Recover its support and split at 1/2. This calibration step is
   classical [grouped-sample identification](https://arxiv.org/abs/1502.06644).
2. On the recovered support interpolate the binary adjacency
   indicator by a polynomial of degree ≤ K−1. Replace each power
   by the product of that many answers on one gap. Products of
   the resulting scores on **different gaps of one window** now
   give the exact joint flag probabilities in expectation. See
   [an explicit three-rate score](checks.md). Retain the joint
   word and scores. Pooling gaps separately loses this information.
3. Use these probabilities with the gap sets and signed scores
   of [the exact construction](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md).
   It uses at most n distinct gaps. The score for moment j uses
   j of them. Its positive moment measure identifies the visible
   levels. Different assignments use different windows. Inspecting
   the first n gaps on every window is not this design.
4. Before a field use, try to falsify the response model against
   known missing events and independently recorded adjacencies.
   Partition by recording, equipment and source uncertainty. Check
   dependence **across** gaps as well as within a gap. Reviewers
   who all miss one echo or who all share a clock correction can
   violate the assumptions. Even the true side of the threshold
   can be wrong. No such validation is asserted here.

## The practical obstacle

With three rates one can vary retention while keeping the chance
of a single yes unchanged. Two answers can then carry one degree
of information about retention. The [lower bounds](proof.md) use
two populations matching all lower degrees, and a different pair
matching repeated answers at every gap. The shortest-window proof
transfers the earlier obstruction by conditioning on hidden endpoints.

In one synthetic pair **at least 1,387,232,547 independent windows**
are required to keep both testing errors ≤5% at six answers. With
the switching levels twice as close to neutrality the necessary
count exceeds 81 billion. These are conservative lower bounds for
the constructed alternatives. They do not predict the number of
recordings needed for particular animals. [Risk calculation](checks.md).

## Replay

No animal data, identifiers or external packages. Run from here with
Python 3.11 or later and assertions enabled. Tested on Python 3.12.14.
The programs check the constructions. They do not estimate switching
levels from field samples.

```sh
python -BI recover.py
python -BI risk.py
python -BI votes_audit.py
```

Compare [calibration](recover.txt), [risk](risk.txt) and
[second implementation](votes_audit.txt). All decisions use
rational arithmetic. Minor decimal display differences are
irrelevant. [Follow-up design](risk-plan.md). The additional
argument for optimal allocation in this particular pair was
developed after examining the finite search.
