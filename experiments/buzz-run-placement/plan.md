# Does a repeat pick the minute of the next pursuit?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

[T-368](../../theories/failed/buzz-direction.md) as repaired by
[T-2964](../buzz-marks/README.md) shares all seven Norwegian encounters
below with this replay. If an extra buzz start on A picks the minute when B
returns to buzzing beyond a shared spell of hunting, putting those same
starts elsewhere **in the same consecutive run of forecasts** should erase
most of the gain. The original shifts cross runs and can cross dives.
The alternative is that selecting the stretch, or adjusting the odds
throughout it, suffices.

I read the original and repaired scores (one and three winning pairs),
the first-chance analysis, [movement and hunting](../../theories/current/listener-summary.md),
the ledgers, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
[#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375)
audits the repair keys. Here the repair is fixed at T-2964, conditional
on that reading. No new forecasts inspected. All dates spent, no reserved
data, no additional source or claim of replication.

## Reconstruct the forecasts

Use the release hashes in [score.py](../buzz-direction/score.py)
and [plots.py](../buzz-marks/plots.py), repository revision a2aac97bd.
Use these as fixed inputs, with both directions and whole overnight
records kept together. Dates are UTC starts of overlap.

| Role | Source | Dates, tag suffixes |
| --- | --- | --- |
| Fit only | [S148M](../../SOURCES.md#s148m-norwegian-minute-records) | 2005-07-18 199a/b/c, 2017-07-01 182a/b, 2017-07-05 186a/b |
| Replay | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) | 2019-08-29 241a/b, 09-02 244a/245a, 09-12 255b/c, 09-16 259a/b |
| Same tags | [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) | [T-2964 filled release](../README.md#t-2964-buzz-marks) for 244a and 255b only, no extra encounters |

Primary input is T-2964's filled table. Recreate it from the pinned
Appendix B with the published reader and its clock alignment unchanged.
Set a measured zero to one if a circle centre falls in that half-open
minute on the finest panel covering the full minute (140 and 117 changes,
respectively). Also replay unchanged and with the original flags but
baseline removed throughout each contiguous dive (depth not below 15 m)
with at least five such changes, per T-2964. Keep unknown marks missing.

Copy [T-368's plan](../buzz-direction/plan.md) and
[decisions](../buzz-direction/decisions.md) for all fits and screens.

* Use recorded Start_UTC or datetime rounded to 0.1 s, no offsets.
  Require a regular 60 s grid. At B minute start t require depth_first
  ≥20 m, zero starts in the last three minutes and five completed minutes
  of history. Each history needs five baseline rows (Session Baseline in
  training, fitBool_baseline in 2019), finite fl_rate or fluken and flags
  (nBUZZ positive or BUZZ_pres), and six finite depth_first boundaries.
* For each other tag in the group take only the last minute ending
  ≥30 s before t (lag <90 s), requiring the same history through its
  end and a start in either of the two minutes immediately before it.
  Choose latest end then lexically first tag, or abstain. x is that
  minute's binary start flag. Score only baseline B targets with measured
  y, any start in [t,t+60 s). A zero allows ongoing pursuit.
* Movement features per history are end depth, log(1 + max(0,end depth)),
  signed and absolute last depth increment, net and summed absolute
  increments, last and mean stroke counts. B alone adds B's first two
  flags. Context adds A movement and its first four flags, absolute end
  depth difference and lag in seconds. Use pooled training rows only.
  Centre and divide by population SD (replace SD below 1e-10 by 1).
  Fit logistic regressions for y on each set and for x on context by
  minimizing summed negative log likelihood plus 5 times squared slopes,
  intercept free. Write q for predicted x and l for context log odds of y.
  Use l + log(1.5)(x − q). Average natural log loss over minutes per
  pair, then equally over pairs. Gain G is context loss less updated loss.
  Repeat the original [candidate gates](../buzz-direction/plan.md#score-and-challenges)
  with NumPy seed 20261220 for the 999 shifts in listed pair order,
  nonzero uniform offsets per direction in B tag order (singletons fixed),
  ties within 1e-14 against the forecast, add-one tail ≤.05. Future x
  is the first A minute starting ≥30 s after B's target ends, requiring
  a baseline finite flag and keeping q fixed on common rows.

## What part needs the exact minute?

Split scored decisions within direction whenever consecutive t differ
by more than 60 s. A return must be last in its run. Rotate **x alone**
within each run through every circular offset including identity, keeping
l, q and y fixed. Average losses over offsets per run then over the same
minutes and pairs as above, including singletons and constant runs.
Report gain R remaining, the placement component G − R, and the same
contrast rotating the entire x − q adjustment instead. These are offline
score decompositions. A moved mark may change later eligibility and
history if replayed physically. Never use run length or later flags to
make the actual forecast. Count runs with both x values and how many end
in a start. Show B row identifiers for largest positive and negative
run contributions to G − R. Keep all misses available by command.

Expect G − R > G/2 on the filled table and positive placement on at
least three pairs and every leave-one-pair-out mean. Half distinguishes
a majority of the reported saving. Require G positive and reproduction
of both published verdicts before interpreting. Failure rejects this
numerical attribution only. If no mixed runs or replay disagreement,
leave it unresolved. Compare with the other tables and the residual
rotation without changing the decision. Recount independently by
averaging the two possible log scores at each position weighted by that
run's fraction of marked minutes. Check the cutoff by changing B starts
at and after t and A starts after the cue, holding measurement masks fixed.

## What could this study detect?

This audit can determine exactly how much of a finite score survives
losing minute placement. It cannot test absence of a response. Even
four independent pair wins would give a one-sided fair-sign tail of
1/16, above .05, or 1/8 without one pair. No effect size could clear
that test here. The tags identify nominal wearers through the field
teams' assignments, with no independent check of attachment, direct
path, echo, distance, clock drift, source confusion or arrival. The lag
is a buffer only. No within-minute order, capture, listening or stage
advance follows. Next test requires nearby synchronized pairs, verified
arrivals, movement before the cue and measured prey.

Run the [T-2964 reader](../README.md#t-2964-buzz-marks) then
`python3 -I experiments/buzz-run-placement/audit.py D` with the two
original tables and pages.npz outside the repository.
