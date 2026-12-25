# T02 · Does a split opening predict who starts next?

**Owner @ilyavyukhin with Codex · exploratory plan · frozen 2026-12-20 before scoring.**
[W03](../discoveries/paired-starts.md) found close joint changes retrospectively, while
[F01](../theories/failed/rapid-invitation.md) found no consistent invitation after rapid
clicks. This plan tests one narrower piece of [T02](../theories/current/shared-rhythm.md):
after a nonwearer's split-five opening, is the next **annotated** start more likely to come
from the tag wearer than from any nonwearer? The strongest rival is that the wearer was
already due to start during a shared local bout, making the split opening a correlate of
activity rather than added information about who enters.

Prior exposure includes the launch reports, the methods in pull requests #3, #5, #6 and
#8, their reported outcomes where present, and the overlapping tempo analysis #9. No rows have
been paired and no outcome for this exact next-role test has been inspected or scored.
Because the same recordings and neighboring results are already known, this is
exploratory even though the rule below is frozen before its first run.

## Why this is not the same question

Pull requests #3, #5, #6, #8 and #9 ask how the wearer's next opening **gap or pace** changes,
conditional on a wearer return. They use click two or click five, continuous or binary
opening measurements, and overlapping development dates. Those negative or pending results
do not answer the present question: whether the next marked participant is the wearer at
all. W03 compared already observed pairs and cannot forecast entry. F01 used ordinary click
trains, not split-five social openings. The five pull-request samples and part of W03
overlap this one, so they cannot count as independent biological replication. F01 is a
warning against overreading timing coincidences, not evidence for or against this exact
test.

## Data, unit and prediction time

Use only [S01](../SOURCES.md#s01-dominica-dialogues) at revision `7228c8e`, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, kept outside the
public tree. Use the seven development dates and the lexicographically first deployment for
each day: **sw106a** (2014-04-16), **sw114a** (2014-04-24), **sw119a** (2014-04-29),
**sw061b** (2015-03-02), **sw078a** (2015-03-19), **sw085a** (2015-03-26) and
**sw090a** (2015-03-31). Here deployment means the first six characters of `REC`, not one
recording segment. The six later dialogue dates are spent and excluded. The other
deployments on these dates are read only for the cross-tag assignment audit below, never
as additional opportunities or independent encounters.

The unit is one issued cue opportunity in one exact `REC`. Do not carry time, activity or
outcomes across a `REC` boundary. Local label `Whale = 1` is the wearer **B**; any other
positive local role is a nonwearer and may pool several animals. Labels are retrospective,
a recorder hearing a sound does not prove hearing, and a deployment date is not an
independent encounter. The cross-tag duplicate audit is also a fixed retrospective quality
screen. Apart from that audit and outcome measurement, no click or start after A5 may
decide whether a cue is issued or supply a predictor.

Parse times with decimal arithmetic as integer nanoseconds and reject precision finer than
1 ns. In a selected row, `Whale` and `nClicks` must be positive integers, `TsTo` must be
finite, and every interval from `ICI1` through `ICI(nClicks−1)` must be finite and positive;
extra columns are ignored. A row failing these checks makes its entire exact `REC`
malformed. Report and exclude that recording rather than imputing it. A command or parsing
failure is an error to fix, not evidence.

## Frozen definitions

For cue row **A**, write its first five click arrivals as A1 through A5 and its first four
gaps as g1 through g4. The prediction time is **A5**. Extra clicks are allowed and are not
used to classify the opening.

The **split flag** is one when all of the following hold, using inclusive boundaries:

- each of g1 and g2 is 200–320 ms;
- each of g3 and g4 is 100–200 ms;
- `10 × (g1 + g2) ≥ 14 × (g3 + g4)`, the exact integer form of the W03 ratio at least 1.4.

Otherwise it is zero. This is the W03 split-five **prefix**; unlike W03, the call need not
end at click five.

The outcome is conditional on annotation. Let T be the first row in the same `REC` whose
start is strictly after A5 and at or before **A5 + 4 s**. If T exists, `y = 1` when T is
role 1 and `y = 0` when T is any nonwearer. The estimand is therefore conditional:
the probability that T is the wearer given that some start is annotated in the horizon
and the history above. It is not the probability that any start occurs. If no row is
marked in that window, the opportunity is **censored**. It is not silence, not a
nonwearer outcome and not evidence that B failed to answer.

## Eligibility and accounting

Scan candidate nonwearer rows in order of `(A5, source row)`. Apply the gates in this
order and report the first failure as the primary exclusion reason, alongside the count of
every gate failed:

1. **Five-click prefix.** A has at least five clicks and four positive initial gaps.
2. **Recent wearer.** The unique two most recent wearer starts before A1 are B1 and then
   B0. Require `0 < A1 − B0.start ≤ 30 s`; B1 may be older. If another row shares either
   exact start, exclude for tied history.
3. **Disputed wearer history.** Exclude if B0, B1 or any role-1 row starting in
   `[A1 − 30 s, A1)`, is part of a conflicting cross-tag wearer assignment. Following the
   project duplicate rule, a conflict is two role-1 rows on different deployments on the same
   date with the same click count, at least five clicks, and all `nClicks − 1` corresponding
   gaps differing by less than 2 ms. The comparison audits credit only; the second view never
   enters the sample.
4. **Overlap through the fifth click.** Exclude if any click from a different row in the
   same `REC` arrives in the closed interval `[A1, A5]`.
5. **Ambiguous cue mark.** Exclude if a click from a different row, arrived by A5, lies
   at most 2 ms from any of A1 through A5. Clicks after A5 are never used to issue or veto
   a cue.
6. **Possible echo or copy of the cue.** Exclude if an earlier row E in the same `REC`
   satisfies `0 < A1 − E1 ≤ 1,000 ms`, reaches its own fifth click before A1, has at least
   five clicks, and each of its first four gaps agrees with A's by at most 2 ms. This screen
   can neither prove echo nor catch every echo, and it may remove real imitation.
7. **Non-overlapping forecast windows.** After issuing one forecast, suppress further
   otherwise eligible cues in the same `REC` whose A5 is at or before the previous issued
   A5 plus 4 s. This fixed rule does not inspect whether either opportunity later has an
   outcome.

Exact tied starts are never ordered by convenience. Source-row order is only a deterministic
scan order after the biological ordering rules above. Every exclusion, issued opportunity,
censored opportunity and scored outcome is counted by date and exact `REC`, with source-row
locators.

## Outcome quality and censoring

Only the first marked start in the horizon can be scored; never skip it to find a later or
more convenient target. Censor an issued opportunity when:

- no marked start occurs in `(A5, A5 + 4 s]`;
- two or more rows share the earliest start, even if their roles agree;
- another row has a click at most 2 ms from the target start, making the mark ambiguous;
- the target is role 1 and has a conflicting cross-tag wearer assignment as defined above;
- the target and an earlier row satisfy the same possible echo or copy rule used for cues.

Outcome-quality checks may inspect the scoring horizon because they define whether the
outcome is measurable. They never change the issued cue, the prediction time or the
features. If the first marked start is valid, `y` is its local wearer indicator regardless
of its length. Later starts, extra clicks in A and starts outside the horizon are ignored.
Missing annotation remains unknown rather than silence.

## Features and models

At A5 the history-only feature vector is fixed in this order:

1. wearer recency: seconds from B0.start to A5;
2. wearer prior gap: seconds from B1.start to B0.start;
3. wearer activity: number of role-1 starts in `[A1 − 30 s, A1)`;
4. nonwearer activity: number of other-role starts in `[A1 − 30 s, A1)`;
5. cue total duration: `A5 − A1` in milliseconds;
6. cue first gap: g1 in milliseconds.

Here **prior gap** means the annotated onset-to-onset interval, not an inter-click gap.
It directly controls whether the wearer is due to start again, which is the strongest
prior-behavior rival; requiring two prior wearer starts is the price of avoiding an imputed
value. The augmented model adds only the split flag as feature seven. The continuous cue
duration and first gap stay in both models because shared tempo is the strongest ordinary
acoustic explanation available in these labels.

Fit ridge logistic regression separately in each training fold. Standardize each column
with the training mean and population standard deviation; use scale one for a constant
column. Training rows are unweighted; equal date weighting applies to evaluation, not to
the fit. Minimize the summed negative Bernoulli log-likelihood plus **10 times the sum of
squared slopes**, with an unpenalized intercept. Use Newton optimization, at most 100
iterations and a maximum absolute step below `1e-10` for convergence. Nonconvergence is an
error to fix, not evidence. There is no tuning. With only one training class use its constant probability
(the limiting intercept) for both models and report the slope as unavailable. With
no training rows report the comparison as unavailable. Number data rows from one,
excluding the header. For target ambiguity check clicks from any other row within
2 ms of T, including A and other starts. For the echo check use T's first five
clicks if present. These quality screens take precedence over ignoring later marks.

Hold out one whole date at a time and train only on scored opportunities from the other
dates. Compute Brier score within each evaluable date, then average dates equally. The
primary effect is **history Brier minus augmented Brier**; a positive number means the
split flag improved the probability forecast. Report pooled values only as secondary
information.

## Challenges, uncertainty and misses

Report the per-date Brier pair, outcome counts by split flag, augmented coefficient signs,
every scored source-row tuple, both predicted probabilities and classification errors at
0.5. A miss is an outcome on the wrong side of 0.5; also list the largest increases in
squared error after adding the split flag.

For sensitivity, delete each of the seven development dates entirely in turn and rerun the
complete leave-one-date-out procedure on the remaining scored opportunities. Report every
deletion gain; deleting an empty date should leave the result unchanged.

For the cyclic control, group scored opportunities by exact `REC` in time order. Define
each cue vector as its total duration, first gap and split flag. Use
`rng = random.Random(20261220)`. In each of 999 draws, visit groups in lexicographic `REC`
order, draw one shift with `rng.randrange(len(group))` and cyclically rotate the whole cue
vectors: position `i` receives the vector from position `(i − shift) modulo group size`.
This breaks the temporal pairing while preserving the joint structure of the cue
measurements. Outcomes and all non-cue history features stay fixed. Refit both models with
the same leave-one-date procedure and recompute the equal-date gain. Identity shifts are
possible. A rotation block is movable when it contains at least two distinct cue vectors
and mixed when it also contains both split values. Report movable opportunities, mean null
gain and the add-one upper tail
`(1 + number of null gains greater than or equal to the observed gain − 1e-12) / 1000`.

Before interpreting the run, independently reselect the opportunities with a separate
implementation that scans backward from potential next starts. Compare every scored and
censored row tuple, outcome label, split flag and feature value, and require probabilities
to agree within `1e-9`. Resolve disagreements by applying this frozen rule, not by editing
the rule to fit the outcomes. This is a reproducibility check on the same recordings, not
biological replication.

## Support and decision

Minimum support requires all of the following:

- at least 50 scored opportunities on at least four dates;
- at least ten scored outcomes of each role class and ten scored opportunities in each
  split class;
- at least two dates containing both outcome classes;
- at least 20 movable opportunities in at least two mixed `REC` rotation blocks.

If minimum support is absent, the result is **inconclusive** and the precise coverage gap
is the result, even if the arithmetic gain is large. With support present:

- an equal-date gain at or below zero **fails and retires this exact operational forecast**
  on this sample;
- a candidate requires gain at least **0.010**, a positive split coefficient in every
  evaluable leave-one-date fit, positive gain after every single-date deletion and rotation
  upper tail at most **0.05**;
- any smaller positive gain, failed robustness condition or unavailable rotation control is
  inconclusive or fragile, not support for the claim.

Even a candidate would remain an exploratory association in reused development recordings.
It would require independently assigned encounters, documented coverage and a fresh frozen
test before becoming evidence that one whale's rhythm changes what another does next.
Because scoring is conditional on a marked start, even a successful result would not show
that the cue makes anyone start; it would concern who is annotated first when a start is
marked.

## Reproduce the first run

From the repository root, with the original CSV stored under external directory `D`, use
Python 3.11 or newer and the standard library only. The planned command is exactly:

```sh
python3 -I experiments/next_role.py "$D/S01/sperm-whale-dialogues.csv"
```

The script must verify the input hash, apply no hidden options, print the complete selection
funnel, censoring counts, date and `REC` support, source-row locators, predictions, misses,
date deletions, rotation result and verdict. Raw source data stay outside the repository.
