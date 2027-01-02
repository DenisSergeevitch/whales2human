# Do we need to know who made the recent clicks?

27 December 2026 · @rocketmandrey with OpenAI Codex · local, exploratory

The [all-click audit](../join-eligibility/README.md) at ab9865cec
added +0.08126 nats to the held-date forecast on 1,308 returns with
128,542 comparison entries. On those same 14 used Dominica dates,
a role-blind gap rule that still helps **after restoring opportunities
a delayed B label would leave open**, beyond counts and timing of
recent pooled clicks, would distinguish a usable warning from a gain
requiring retrospective knowledge of which waits survived.

Read those results, [T-737](../../theories/current/wearer-join.md),
[the guide](../../theories/current/joining-summary.md#next-test),
LOG, SOURCES, #1062 and the open PR inventory through #3931. No new
scores seen. [#3159](../../theories/current/click-restart.md) removes
row boundaries but pools only callers other than B. [#2170](../../theories/current/opening-credit.md)
compares opening labels to pooled histograms on older waits.
[#2884](../../theories/failed/marked-grid.md#one-second-without-voice-labels)
already showed how conditioning on survival identifies openings on
a 200 ms grid. Here the outcome stays at the actual return time,
histories start at clicks, and we can identify exactly when that
problem is structural and bound how censoring alone affects the score.
[#3792](https://github.com/DenisSergeevitch/whales2human/pull/3792)
shows that the comparison times can favor earlier cues even in
reversible sequences. No causal direction test on these used data
([stop rule](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question)).
This resolves a question about information in annotations only.
No progress check, independent whales or power to exclude a behavior.

## Fixed inputs and clocks

Check both SHA-256s in [the manifest](../wearer-join.sha256) first.
DSWP recordings, Assayag, Gero, Paradise and Diamant's
[S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 supplies
annotations, Sharma et al. and CETI's
[S01](../../SOURCES.md#s01-dominica-dialogues) 7228c8e supplies Date
only. Separate data terms unclear. Reproduce [the 23-view date map](../join-end-audit/plan.md#fixed-replay),
last S01 Date per codaNUM2018, day/month/year with slash or dash,
modal matched date per Tag, first on ties. Keep all views together.
2014 Apr 16, 24, 29. 2015 Mar 2, 19, 26, 31 and Apr 1, 7, 10.
2016 Apr 12, 24 and May 12, 13. Pair Mar 31 with Apr 1 and May 12 with
May 13 for the live fits as a precaution about adjacent dates. Every
other date its own group. Repeated animals, reannotations and linked
tags do not establish independence. No fresh split.

Use [the all-click rules](../join-eligibility/plan.md). From the first
record per tag include TsTo then successive positive ICI1 through
min(nClicks−1,40), stop at the first nonpositive. Integer units of
10⁻²² s. Role A pools Focal 0.0 and B means Focal 1.0. Skip blanks.
Sort distinct times within tag and role. U is their sorted **union**,
counting ties once. A B start is any first mark of a B row, using
the earliest CSV line in ties, header 1. A restart in any stream means
its first mark or a gap strictly over 1 s in that stream. All times
are on a single tag, without clock shifts. Results apply only to listed
marks. A shared mark can be a duplication. Echoes, role mistakes, missing
marks, direct arrivals, source positions and attachment unresolved.
[#914](../../theories/current/stereo-caller-label.md) covers part of
one day. [#3002](../../theories/current/reciprocal-start-order.md)
did not verify first arrivals with independent sources.

## Survival identity and reproduction

At every B start t take the last B click E strictly before t.
Abstain if absent or e=t−E exceeds 60 s. Compare to **every** B
anchor v on the same tag with no B in (v,v+e), including E,
even final anchors. Evaluate each at its own t=v+e using strictly
earlier clicks. Keep singleton sets. Reproduce the four history
features H at cutoff t from [the previous audit](../join-eligibility/plan.md#identical-strictly-past-features-on-both-panels).
Use log(1+count) of B restarts in [t−60,t), A restarts in [t−60,t−1),
and A run ends in [t−60,t−2), then a bit for any such end in [t−2,t).
A run is delimited by restarts. Its last visible click counts as an
end only if more than 0.25 s old.

Compare H, H + R and H + P, where R says any A restart in [t−1,t)
and P any U restart there. For e>2, [t−2,t) is strictly after v
and contains no B. **R=P on every such entry**, including alternatives.
For arbitrary e keep A through v inclusive, pool strictly after v,
and again the reconstructed R must agree. Any mismatch means stop
and debug. Tabulate e≤1, 1<e≤2, e>2 separately for disagreements
and contributions with fits across the full sample. Check the earlier
gain within 0.00001 and refit P independently. This replay uses one
fold per date as before.

## Issue times with labels one second late

At t we now know only roles strictly before c=t−1 and U strictly
before t. This idealizes perfect immediate reporting of all retained
clicks. At every B start t let E be the latest B strictly before c.
Abstain if none or t−E>60. For the same e=t−E include every B anchor v
with no B in (v,v+e−1), even when a B in [v+e−1,v+e) has in fact
ended that wait. One anchor is known at a time. Compare actual marked
starts even if another B mark intervened. Evaluate the following at
each candidate's own t=v+e. This is still a continuous-time relative
ranking at realized event ages, with no absolute probability.

* H now counts B and A restarts in [t−60,c) and A run ends in
  [t−60,t−2) as above, with the end bit in [t−2,c). Use only clicks
  before c and measure the 0.25 s silence at c. The original recent
  B restarts and more recent ends are hidden.
* Fit H alone, H+P, then a stronger alternative K with H, log(1+count)
  of U in five consecutive 200 ms bins partitioning [c,t) (left
  inclusive), any U there and ages in seconds of the first and last
  U there (both zero if none). Compare K+P, K+D where D is P ten
  seconds earlier, and K+Q. Q uses A strictly before c and treats
  **all** U in [c,t) as A to compute R. This is a guess available
  at issue, always correct when no B actually intervenes. For e>1,
  P=Q times an indicator that the first recent U is >1 s after v
  (zero if absent). Check this identity everywhere.
* Diagnostic hindsight. Mark every entry with at least one B in
  [c,t) as expired. On the survivors alone refit K and K+P, deleting
  comparisons whose event expired. These must be the original panel
  restricted to e>1. Report how much of the change comes from restoring
  rivals on common events with survivor fits fixed, refitting, and
  including events with expired waits. To check whether the bit acts
  as a detector of recent B activity also fit K and K+P augmented
  with the true expiry indicator. This diagnostic cannot issue live.

## Score and stress tests

Leave a group out, train on all others and pool unpenalized held-out
log probabilities, one weight per event. Use the conditional softmax
of candidate linear scores with no intercept, fitting the sum of
observed log probabilities less half the squared coefficient norm,
Newton from zero stopping when every step <10⁻¹⁰ within 100 steps.
If necessary damp to improve the objective and disclose. Report
absolute scores, gain versus own baseline, signs of P coefficients,
event wins and losses, case locators, per-date gains, equal-group
means and fixed-score ranges dropping each group. Refit live K,
K+P and K+D excluding 2 March 2015, and separately keeping only
the first tag alphabetically with B clicks per date to challenge
duplicate weighting. No assumption that events are independent.

Primary prediction for live P is a **positive warning**. Require a
positive slope in every held-group fit and mean gain over K and K+D
above zero overall and in both refits. A negative slope or lost
comparison falsifies this rule. No variation in training P, fewer
than two scored groups with within-set P contrasts, or margins
within 10⁻⁸ of zero without a decisive failure are inconclusive.

For a retrospective censoring challenge form segments by splitting
U on gaps >30 s (the prior cluster allowance). Call a candidate
uncertain if t exceeds the final U of the segment containing v.
Count events and alternatives by P and uncertainty. On events with
certain anchors keep fits fixed and delete all uncertain alternatives.
Also bound K+P minus K allowing **any** subset of the uncertain
alternatives per set. Minimize log gain by maximizing the ratio
of summed exp(K+P) to summed exp(K), starting with certain candidates
and trying prefixes of uncertain candidates sorted by decreasing
individual ratio. Any optimal subset includes all individual ratios
above its aggregate ratio and excludes those below. Reverse for
the maximum. If lower bound ≤0, do not claim robustness to these
omissions. This cannot certify coverage, refits or informative losses
inside segments.

Independently reconstruct risk sets and predictors from pinned
inputs, mutate future and hidden marks to test cutoffs, verify live
conditional scores with a different optimizer and check extrema
by a second method. Keep disagreements and failed tests. Run from
the root with thread limits, external data directory D,
`python3 -I experiments/join-blind/run.py "$D"` and
`python3 -I experiments/join-blind/check.py "$D"`.

## Implementation correction and post hoc diagnostic, 27 December

The first run used the first tag **with an event** on each date for
one sensitivity. It included 1,065 events and gave −0.00050976
nats against K, versus −0.00043257 for D. The plan says first tag
**with a B click**, even if it has no event. Restore that rule
and name the affected date. The original run is retained in scratch.

The planned live forecast failed (−0.00004144 versus K), but on
1,304 survivor events deleting expired alternatives improved it
from −0.02526283 to +0.00639626 with survivor fits fixed. Before
further checks, ask whether restoring only alternatives containing
a **B start**, as opposed to B clicks in a running series, suffices
to flip the sign. On common survivor events, partition expired rivals
by having any B start in [c,t) versus none. Restore each class alone
and both together using the same survivor fits. Count each class
including repeats. Compare also no terminal uncertainty, restricting
events and rivals to t within the anchor segment as defined above.
Include cases at e>2 separately. A positive gain after restoring
only the class containing a B start would contradict the proposed
explanation for the reversal. Repeat without 2 March by leaving its
test scores out, with the original fits. No attempt to detect those
starts from the sound. These are retrospective diagnostics.

## Can partial removal of uncertain alternatives erase the sign flip?

Post hoc, 27 December. Deleting all uncertain alternatives on the
1,295 common events inside their segment gave +0.00512950 when
keeping only surviving waits, −0.02818029 after restoring expired
alternatives. Neither endpoint alone implies the signs hold for
partial deletions. For each of the eight settings above with trimming
on or off, extend each *trimmed* calculation by allowing arbitrary
subsets of the uncertain alternatives, retaining the same events
and weights. Apply the planned ratio bound separately for each
restoration. Require strictly positive lower bound for survivors
and strictly negative upper bound after restoring hidden starts
or all expired alternatives. Otherwise leave censoring unresolved.
