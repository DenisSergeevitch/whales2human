# Does one whale's marked pursuit episode end before another's?

22 December 2026 · [T01](../../theories/current/dive-intention.md) · @SeiOkami with OpenAI Codex · exploratory plan before scoring

A newly confirmed end of a run of marked buzz-start minutes on tag A
might raise the chance of the same transition on tag B. The rival is
that episode age, prior effort and shared dive phase explain both ends.
[T-571](../../theories/failed/final-buzz.md) used these four pairs to
predict B's last marked minute before resurfacing. Here the episode may
renew in the same dive, the outcome has a fixed horizon and both episode
ages are in the baseline. [#402](https://github.com/DenisSergeevitch/whales2human/pull/402)
examined an individual partner buzz ending and arrival assumptions.
Here the cue requires multiple marked minutes and a completed two-bin
gap. B's target is the same episode transition. Earlier reports and input
metadata were read. No targets counted and no new dates reserved.

## Input, clock and marked state

Use [Wensveen et al. and the 3S field teams, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
revision 0a36e4c7, Supplementary_data.Rdata SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Read `mtab` columns `ind,datetime,depth_first,BUZZ_pres,fluken` and
aligned `fitBool_baseline`. Adopt [T-571's](../../experiments/final-buzz-plan.md)
four pairs, both directions, whole deployments: 241a/b Aug 29–30,
244a/245a Sep 1–3, 255b/c Sep 12–13, 259a/b Sep 16–17, Norway 2019.
Use no other views, including 248/250 or the extra 255 view. All
groups are spent. Require exactly 60 s between successive UTC
boundaries within each tag in input order, without rounding. A bin
includes its left bound and excludes its right. Its buzz flag and
stroke count are available at its right boundary.

A bin is usable if present with both boundaries, the baseline mask is
true and first depth is finite at both bounds, and the bin's buzz flag
is explicitly 0 or 1. A deep bin requires both depths ≥100 m as well.
An episode begins with a deep marked bin preceded by two consecutive
deep zeros. Its age at a boundary is the number of completed bins
since and including that first marked bin. A single deep zero leaves
the episode active. A subsequent deep mark increments its marked
count and continues it. The second consecutive deep zero confirms its
end at the right boundary. Reset after any unusable or nondeep bin,
or at file start. A run without the two preceding deep zeros has
unknown onset. A new episode can begin on the first deep mark after
two deep zeros, including the two that ended the preceding episode.
Flag 0 is the absence of a listed start in the bin.

## Forecast and comparisons

At every B boundary i after a deep marked bin, require B in a known
episode with ≥2 marks through bin i−1. A boundary j is the latest
one at least 60 s before B boundary i. Require lag <120 s. At j−2
require A in a known episode with ≥2 marks, having just completed a
marked bin. Require both following A bins deep and usable. Cue is
one if both bins are zero, otherwise zero. Stale cue is one if a known
A episode with ≥2 marks ended exactly at j−5, otherwise zero. Require
all five bins up to i and up to j−2 usable with finite strokes, and
the two bins up to j−5 usable. No required stale cue frequency.

B's target is its current episode ending in the next three bins.
Inspect them in order and censor at the first unusable bin before
resolution. A usable nondeep bin before confirmation is a competing
exit and scores zero. Two consecutive deep zeros confirm an end and
score one immediately. If three deep usable bins pass without
confirmation, score zero. Later renewal cannot revise a resolved
target. Forecasts are fixed before these future bins. Report competing
exits and censoring by cue status.

Covariates for each tag at its anchor (B i, A j−2): log(1 + episode age),
log(1 + episode mark count), depth, signed depth change over one and
five bins, last completed strokes, mean previous five strokes, last
five buzz flags summed. Add absolute depth difference at these anchors.
Fit ridge logistic regression, summed negative log likelihood plus
half sum of squared standardized slopes, unrestricted intercept,
training mean and population SD, scale one for a constant. Fit
training rows equally. Leave one whole pair out per fold. Fit this
baseline, baseline plus only the cue, and baseline plus only the
stale cue independently. Positive cue slopes mean elevated risk.
No eventual episode duration or B outcome enters the predictors.

## Score and stopping rule

Compare mean Brier loss within held pair, with four equal pair
weights. Require each pair to have ≥30 scored rows and ≥5 distinct
B episodes ending on scored rows. Overall require ≥20 scored cue
rows from ≥10 distinct B episodes and ≥3 distinct cue-positive
B episodes ending. Episode key is (B tag, first bin). Require both
classes in each training fold. Otherwise inconclusive. With adequate
support retire if baseline minus cue loss is <.001, fewer than three
pairs improve, or fewer than three fitted cue slopes are positive. A
descriptive candidate also needs lower error than stale cue, positive
gain omitting any one held pair from the mean, and positive gain on
the earliest issued row per B episode. For the latter, select before
dropping censored rows, use the all-row fits and average only pairs
with both outcomes, requiring ≥3 such pairs. Otherwise inconclusive.
Repeat at 120≤lag<180 s as a timing sensitivity. Four reused pairs
and dependent folds give no population uncertainty estimate.

Replay with one thread using `python -I experiments/episode-cessation/score.py DIR`.
Print exclusions, cue counts, clock ranges, pair losses and deletion
checks. Optional `--details` prints decisions, scores and errors
(probability ≥.5 predicts an end) to private output. Independently
reconstruct risk and targets from source bins and recount scores.
Verify issuance and features on prefixes with future rows withheld.
Distinct deployed tags and team labels support conditional assignment.
Clock error, drift, direct paths, echoes, masking and receipt are
unverified. The buffer allows propagation time without bounding it.
Report aggregates only, without inferring a received cue or causation.

## Implementation note before scoring

22 December 2026. Solve the stated ridge objective with Newton steps
from zero, stopping at gradient max norm <1e-8 (100-step cap). A fit
that does not converge is a computational failure. Source locators in
private detail output use one-based row labels inherited from Rdata.
Check all two-bin and five-bin histories on the tag's elapsed minute
index. Use the same rules in the older timing replay.
