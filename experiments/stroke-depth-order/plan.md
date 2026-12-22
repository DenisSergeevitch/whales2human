# Will one whale's feeding buzz predict how another divides its strokes?

22 December 2026 · @storozhukkk with OpenAI Codex · exploratory

A brief bout of local search could concentrate strokes in the minute
with less vertical movement. I predict this pattern is more likely
on B after an unexpected feeding buzz start on A. Both could simply be
at similar dive stages or tracking the same prey. A detector might
also change the ordering of the two minutes.

[515](../../theories/failed/effort-shift.md) compared totals before
and after repeated starts (91/557 vs 30/269), with a failed
[transfer](../../theories/failed/buzz-maneuver.md).
[570](../../theories/failed/peak-order.md) predicted which peak came
first over three minutes. [700](../../theories/failed/stroke-clock.md)
found incompatible counts on two devices on one whale. Here either
minute can be busier. Does A predict **opposite rankings** of the next
two B minutes, and would two instruments even agree about that outcome?
I read those results, [1230](../../theories/current/buzz-history.md),
the open queue, source metadata, methods and checksums before planning.
The new endpoint has not been scored here. All encounters have been
used before, including by this owner. No fresh test set.

## Whales and clocks

Use the [per-tag coverage, versions and hashes](../buzz-interval-plan.md#freeze-the-recordings).
Fit on Isojunno and the field teams' [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
2005 Jul 18–19 (199a → b → c → a), 2017 Jul 1–2 and Jul 5–6 (182a/b,
186a/b). Require Session Baseline, stop at Jul 1 22:18 and Jul 6 04:12
UTC in 2017 including the last required boundary. The common 2005 offset
cancels. Test Wensveen et al. and 3S crews' [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
2019 Aug 29–30 (241a/b), Sep 1–3 (244a/245a), Sep 12–13 (255b/c),
Sep 16–17 (259a/b), fitBool_baseline. This retrospective mask can
include post-exposure minutes. Both directions in every pair. Keep
overnights, all sensors and other annotations including S101B and S299R
together. No partial dates or assumption of distinct animals across years.

Use [179's](../../theories/failed/repeated-buzz.md) field assignments
and wearer annotations, independent of timing agreement. Exclude all
other tags from prediction. Only [241](../../theories/failed/norway-pair-separation.md)
has strong sustained proximity evidence. The 0.1 s table grids cannot
verify continued attachment, competing peaks, direct arrival, echoes,
masking, clipping, drift, filter or propagation delay. Abstain on
sound paths, hearing and physical order. Predict records only.

## One frozen rule

At each B boundary t at ≥100 m, use A's latest boundary u ending
30 to <90 s earlier. Require covered depth at each boundary and five
complete prior minutes on each tag with depth, strokes and buzz flags.
X = any marked A buzz start in [u−60,u), against explicit zero (ongoing
clicks possible). No requirement of a previous start. Score only with
baseline coverage through t+120 s, three B depths and two stroke counts.
Report follow-up losses by X. No later mark in a forecast.

For each of the next two minutes compute S = stroke count and D =
absolute difference between boundary depths. Y = 1 if
`(S2−S1)(D2−D1) < 0`. Either tie counts as zero. This measures neither
horizontal travel nor effort. Repeat for B's last two minutes and the
two ending at the last B boundary at or before u−60.

Use [179's ridge logistic fit and history](../repeated_buzz.py).
H uses B's ten features plus Y in its last two minutes. C adds A's
nine donor features (excluding X), absolute depth gap and lag in
seconds. Fit q = P(X) from C's inputs. F adds log(1.25) × (X−q) to
C's log odds, about five points between cue classes near 1/2.
Fit on all eligible early windows, no tuning. Compare mean log loss
in nats per window within pair, then weight four pairs equally.

* Inconclusive if any pair has <100 windows, <20 of either X or <20
  events. Otherwise retire the update unless C minus F saves ≥.001,
  F beats H overall and F beats C on ≥3 pairs. Report all single
  omissions, central 95% of all 256 ordered pair resamples, misses at
  ≥.5 and the slope of loss at zero update (convexity diagnostic).
* A candidate must also beat C on 241, after every pair omission,
  after excluding prior Y at t, on both disjoint grids (even/odd B
  index from zero), and on common B windows under all 81 combinations
  of −15/0/+15 s on the second device in each test pair. Reverse
  sign on swapping roles. These are stress settings, not known bounds.
* Circularly shift X within direction and table hour of t, keeping q
  and motion fixed. Require add-one upper tail ≤.05 on 1,999 sets
  of cuts including zero (NumPy default_rng 319). Report before-cue
  and latest B rates by X. A gain failing controls is inconclusive.
* Separately compare Y on [248a/b](../../theories/failed/two-tags.md)
  (2019 Sep 5, including any overnight continuation), same wearer,
  exact shared boundaries, both ≥100 m at t, complete depths and
  strokes, all phases because 248a is outside the masks. Count label
  disagreements and swap just the stroke series holding depth fixed.
  Exclude 250 with staggered boundaries. Neither instrument is truth.

Run `python3 -I experiments/stroke-depth-order/score.py "$D" --details`
on both external files. Print all B and A locators, flags, predictions,
errors and exclusions. Hide later marks and independently reconstruct
the key counts. If this fails, retain the failure. Seek synchronized
direct arrivals, prey observations and calibrated stroke times on new
nearby pairs before a biological test.
