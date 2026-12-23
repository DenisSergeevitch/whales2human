# T-21 · Could moving one click explain the differences between tags?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[@nickspopov's audit](../theories/failed/role-one.md) explicitly left
this open. A common shift plus moving one mark can change *two*
adjacent gaps. A large gap difference alone cannot exclude this.
Different picks throughout a train could arise from noise, echoes,
changing paths or more editing. Agreement could also be natural.

## One prediction

Rebuild the 225 strict [S01](../SOURCES.md#s01-dominica-dialogues)
links with [the original program](role_audit.py) at 9fd51e0 and the
pinned 7228c8e dialogue table. Preserve all count, clock, competition
and role screens. Of 42 links credited to role 1 on both tags, #21
found 22 overlapping triples on 29 April 2014 with a gap disagreement
of at least 0.1 ms on every link. I expect **at least one triple in
which each of its three links requires more than one moved click**,
even granting generous sample rounding. Count such triples among the
22. Zero fails, an unreconciled panel or failed synthetic check leaves
the test unresolved. Give the strongest triple, maximizing the minimum
required slack among its three members, and use lexical row order for
ties. Report distinct links, each date and what remains without April
29. This is an existence test on a fixed table. No population inference.

Known before scoring are #21's counts, three named pairs and maximum
gap errors, #139's source replay, #395's offset test and #513's fifth
click agreement. No edit bounds seen. All dates previously examined.
No training. Use complete trains retrospectively. Both local credits
are under audit. No assumed caller, recipient, prediction time,
behavioral target or horizon in this measurement test.

## Test each link

Keep the order and count of clicks. Subtract A's cumulative gaps from
B's, starting both at zero. Allow one arbitrary translation per train.
Drop at most one corresponding position, including either endpoint.
For remaining positions i < j require

    abs(d[j] - d[i]) <= (j-i) q + w

where q is the maximum combined error per reported gap and w the
allowed total spread of the remaining click offsets. Use exact
arithmetic with equality allowed. Minimize the required nonnegative w
over deletions. Also report no-deletion bounds. No start-time precision
assumption enters these within-call differences.

- Main q = 0.1 microseconds, allowing half this much on each printed
  gap. S01 intervals have up to seven decimal places in seconds.
  Allow w = 2 / 120000 seconds. Two independently rounded timestamps
  could each be half a sample off per device at the [reported tag rate](https://doi.org/10.1038/s41467-024-47221-8).
  This is a tolerance model, not an estimate of annotation error.
- Also count compatibility without any slack, with q alone, and with
  q plus w = 100 microseconds (the scale of #21's difference screen).
  Repeat on all strict links and both-credit links. Report exact
  breakpoints. A failed bound excludes that limited model only.
- Test planted 5-click copies, one changed click at every position,
  and two separated changes of 0.4 ms in opposite directions. As a
  descriptive control rotate the signed gap differences within each
  link by every nonzero shift, keeping count, net duration difference,
  worst gap error and the multiset of discrepancies fixed. Compare
  compatibility fractions giving one vote per link. These rotations
  do not simulate independent annotations or preserve the original
  waveforms. They cannot support a significance claim.

## Consequence for the clock check

On the [published #616 panel](https://github.com/weals-theater/whales2human/commit/4c290627477d9453de906ab42bd36b3ed47d6dd1)
use all 104 three-second-guard rows. Known scores are 103 hits for
latest lag and 101 for latest same direction. Lock the six S19A row
numbers per case (target and two prior pairs, canonical single spaces
and LF, SHA-256 eda4968bac2a3ffd6ce0c72a577d86ed6ac20a361df7ce198523ae7074abe61e).
Use [S19A](../SOURCES.md#s19a-retagged-deployment) aab40e2 decimals.
Recompute local B floor and both predicted 10 Hz indices from the
marked ends. At each slack setting keep only rows where the target and
**both** prior links each rule out a single edit. No replacement donors.
Give hits, prediction disagreements, dropped rows, distinct links and
dates. Count any floor changes on using the penultimate instead of final
click in both prior lag measurements, holding B's target fixed. This
checks sensitivity to the ending, without changing the ten-second
movement forecast or inferring reception. Selection still uses full
calls and recording clocks. The releases overlap S01.

Run `python3 -I experiments/one_click_edit.py DIALOGUE --details --timing LOG --table RETAG`.
Independently reconstruct the decisive bounds and retained indices
before review. Keep all outcomes and attribute the shared observations.

## After scoring · allow the clocks to run at different rates

[Main calculation](https://github.com/weals-theater/whales2human/commit/4760f4490bbcf1b898fed05a3201f5cc0a711d12).
All 22 triples (13 links, one date) survived the one-mark challenge,
nine at 100 microseconds. On #616, 72 cases survived and the recent
lag hit 71 vs 70. Freeze those results. This post hoc stress test asks
whether even one triple remains under a separate, arbitrary positive
time scale for each link. No common physical rate is assumed.

Keep positions paired by ordinal, allow any shift and one free mark.
For each retained span of k gaps write a and b for its durations in ns,
e = 10^9 / 120000 + 50k ns per device. Require a single positive rate s
such that abs(b − s a) ≤ (1 + s) e on every retained span. This enlarges
the main envelope to allow a time stretch, including scaling the error
budget on A. Intersect the exact rate intervals. Reject this model for
a link only if every deletion fails. Report compatible links among 225,
42 and 13, surviving triples out of 22, and #616 retained rows and hits
with the same exclusion as before. Also let two positions be free on
the 13 links only, comparing fixed and free rate. Report all results
even if no triple remains. This stresses a restricted editing model,
without estimating instrument drift or establishing independent picks.

Check on a planted affine copy with one displaced mark. Compare rate
results with a separate implementation before publication. Run with
`--stretch` in addition to the original options.

## A common rate for all three calls · post hoc

[The rate check](https://github.com/weals-theater/whales2human/commit/da2416b6ee4ac76db56c85a89017f09078de798a)
left ten triples with all three members outside the free-rate envelope
after one edit, zero after two. Zero does **not** mean all three fit.
How many triples can fit in full, particularly #21's first example?
The same pair of clocks might run at a common relative rate over a
triple. Intersect the unions of feasible rates for the three members.
Allow a different translation and choice of free positions per call.
Report counts with zero, one, two and three compatible members when
each can pick its own rate, and the count with all three compatible at
one positive rate, including the fixed-rate comparison. Use the same
22 triples and both edit budgets under `--stretch`. Expect fewer full
fits with a shared rate than with separate rates for two edits. Give
an example if possible. No constraint on the absolute start offset
and no claim about actual clock behavior. Check the intersections
independently. No change to any earlier gate.
