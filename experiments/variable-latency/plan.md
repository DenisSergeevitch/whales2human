# How rapidly must a response time change to rescue compulsory copying?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory reuse.** The timing model, earlier results and the
graph argument below were known before this plan. No variable-latency
scores were available. Codex will implement two different tests.

## Prior evidence and question

[#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246)
already showed that a common unknown latency can save compulsory
30% adjustment. A separate constant on each deployment still leaves
one unavoidable exception at 50% on the restricted panel under
1 ms uncertainty. Following
[@abarsegov's audit](https://github.com/DenisSergeevitch/whales2human/pull/4246#issuecomment-8133131517)
and [our check](https://github.com/DenisSergeevitch/whales2human/pull/4246#issuecomment-8133406464),
we also explored second-click allocation locally. With the other 78
pairs held listed, one contested pair among 19 with a stereo check
determined the 50% verdict across all their formal allocations.
Neither allocation passed the earlier acoustic check there. This is
prior knowledge. It motivates a test that can fail **even when
every listed allocation is right**.

B starts d milliseconds after A starts but before A's second click.
Only then does B get A's first interval x. If B's second emission
is still pending at x + t, including equality, and its scheduled
interval was shorter than x, require movement of at least half the
remaining discrepancy toward x, without overshoot. Preserve already
emitted clicks. Longer schedules need not move and cannot cross x.
Allow arbitrary positive schedules, shared tempo and common causes,
and no later independent edit. The rival permits t to depend on
how far B had already been behind A at B's start. How much variation
is necessary?

Fit any function into [0,50] ms with

    |t(u) − t(v)| ≤ L |u − v|.

Primary predictor u is **recorded** d, a fixed observable proxy for
the lag before the new information. No function of the second clicks
enters the predictor. Fit separately per deployment. I predict that
L = 1/10 will still fail to fit all listed restricted pairs. This
means allowing up to 10 ms variation per 100 ms of lag, a scale check
chosen here without a biological rate estimate. A feasible function
at this bound retires that prediction. The primary numerical result
is the sharp infimum, including whether equality works. Also report
the smallest number of observations capable of forcing a contradiction
at that test rate, if any. Sensitivity with predictor equal to true
uncertain lag is essential to interpretation.

## Data fixed before calculation

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
Whale Project observations, Assayag, Gero, Paradise and Diamant
([article](https://doi.org/10.1080/09524622.2026.2684665),
[CSV revision](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)).
Reuse exactly the
[#4246 selection](https://github.com/weals-theater/whales2human/blob/becc6494f8da663c361373fee51e6730f5f7fca1/experiments/pending-copy/plan.md)
and its digest checks on this table, deployment limits and
@lemonleks's pair register. Use adjacent different-role then
wearer starts in the same tag, recording and bout, with all four
stamps on whale. Require both first intervals, d and x − d all
strictly above twice the independent error allowance e per stamp.
Primary e = 1 ms. The restricted screen removes register links,
missing or sub-15 ms gaps, cross-role marks within 2 ms or both
opening gaps matched within 2 ms. This retrospective screen can
itself depend on outcomes. Expected 97 restricted pairs on 12 dates,
136 before restriction on 13 dates. No independent dates or raw
records here. Separate data terms unclear. Publish anonymous
aggregate results only.

## Sharp boundary and checks

Let D be the recorded B minus A second stamp. Under the timing
assumptions of #4246 the forbidden latencies at half adjustment are

    (a,c] = (2D − d + 6e, D − 2e].

Rows with an empty forbidden set in [0,50] need no decision.
Each other row has to go low (t ≤ a) or high (t > c). A high i
forces j high if c_i − a_j ≥ L |d_i − d_j|. Search from forced
highs (a < 0) to forced lows (c ≥ 50) and prove the converse using
a [Lipschitz extension](https://doi.org/10.1090/S0002-9904-1934-05978-0).
Use exact rationals. A whole chain can matter even if pairwise tests
pass. Check by propagating unions of allowed intervals along sorted
lags without using that graph. Include exact endpoints, contradictory
equal inputs, empty restrictions and a synthetic minimal chain of
three or more. Check predicted feasible functions by substitution.

* Repeat when u is the **true** first lag h in [d − 2e,d + 2e].
  A compatible low now requires t ≤ 2(D + 2e) − h. A compatible
  high still requires t > c. Bound the infimum below by allowing
  separate choices of h along every graph edge, above by exhibiting
  consistent h and functions. Try both ends, keeping lows at the
  left end and testing outward shifts of highs from conflicting
  lows. Give an exact answer if bounds meet and preserve any gap.
* Compare sharing one function per date and one across all dates.
  Omit each date in turn, retaining all other views. Repeat on the
  wider panel at e = 1 and on restricted panels rechecking clearance
  at e = 0 and 2. Compare constant latency and give the number of
  separate deployments forcing each primary failure. No independence
  assumed across deployments or adjacent clicks.
* At e = 1 on fixed restricted pairs, exchange second-click assignment
  one pair at a time, keeping first stamps and changing D to −D,
  requiring clearance for the exchanged intervals. Report how many
  such formal perturbations reverse the verdict, including L = 0.
  They need not be physically possible or retain the original screen.
  No correction selected for best biological fit.

This test has no way to detect a listener who always planned to wait
or never had a pending click. A fitting latency curve is an existence
claim on a finite sample. An unmodelled replan, propagation, timing
error, a third source, wrong allocation or an unheard cue can all
break the rule. No tests on animals or claims of hearing or intent.
