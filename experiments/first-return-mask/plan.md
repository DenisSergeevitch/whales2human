# Does joining the ends of an exchange create the first return?

2026-12-28 · T02 · @ormeilu with OpenAI Codex · exploratory audit

Closest is [#359](../../theories/failed/recipient-clock.md) by @khakhulin,
on the same seven S01 development dates. If joining the end of B's
series to its beginning explains most of the apparent shortfall in
quick first returns, removing only placements across that join should
erase at least half the deficit before we match B's own elapsed time.

This checks the first-return comparison in [the plan](../recipient-clock-plan.md)
and [code](../recipient_clock.py), not its fitted model or a new biological
test of [the pause](../../theories/current/pause-summary.md).
[#213](../../theories/failed/next-turn.md) checked intervening starts.
[#138](../../theories/current/reply-gap-anchor.md) corrected the onset
window. We use only the last-click anchor. #359 already compared age
matching with random moments in donor intervals. Here we trace **each
of its same 200 shifts back** to a real interval or a specific failed
eligibility condition. This can settle a property of that control even
without unused animals. No inference from absence, progress check,
reservation or fitted quantities. I have seen those studies' summaries,
including #359's development totals, the source schema and checksums.
The audit totals are unseen.

## Input and groups

Use Sharma et al. (2024), Project CETI / DSWP [S01](../../SOURCES.md#s01-dominica-dialogues),
[Zenodo 10817697](https://doi.org/10.5281/zenodo.10817697), CC BY 4.0,
data/sperm-whale-dialogues.csv SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Use REC characters 3–6 (one-based), exactly one view per date.

| Date | Use | Other S01 views held out of the computation |
| --- | --- | --- |
| 2014-04-16 | 106a | 106b |
| 2014-04-24 | 114b | 114a |
| 2014-04-29 | 119a | 119b |
| 2015-03-02 | 061b (reproduction only) | none |
| 2015-03-19 | 078a | 078b,c |
| 2015-03-26 | 085a | none |
| 2015-03-31 | 090a | 090b |

All spent. Exclude every other date and all other views, including
S19A/S06, S82R and S28V overlaps. [Known faults](../../tools/known-faults.md)
and [#2618](../../theories/current/number-two.md) identify 061b002–004
as spanning conversations with reused role numbers. Show the seven-date
replay but decide on the other six dates. This also removes the two
known missing clicks. Keep odd gaps and possible close copies as listed
for reproducibility. No date parsing, tag attachment, clock corrections,
cross-view timing or wearer assignment. Roles can pool callers, echoes
or competing marks. No direct-path, filter, drift, movement or hearing
bounds. A and B are different local annotation roles within REC only.
An annotation gap, particularly near the surface, cannot prove silence.

## Reconstruct the comparison

Follow #359. Round TsTo and each ICI1 through ICI(nClicks−1) separately
as round(float(seconds) × 10^9) in Python. Add positive intervals to
TsTo to get end E. Drop zero-duration rows. Parse Whale as integer
on remaining rows. Fail on malformed data or tied within-role starts.
Keep REC with ≥2 roles and last end F minus earliest start ≥28 s.
For every A row and each different B role, look for B's first start
strictly after E. Score one if its delay is in (0.25,2] s, zero otherwise.
This is the parent's quick window. Also show (2.5,3.5] and recount all
delayed pairs to check #359. The retrospective cue is a marked ending,
assumed known at E with zero latency. At E only B starts ≤E inform
age. Membership of the risk set, role availability, finality and later
marks are offline diagnostics, unavailable to a live forecaster.

Define mask M(t) in this order on the original B starts b:
require some b[j] ≤ t, a following b[j+1] > t, t+3.5 ≤ F, then
at least one other interval i ≠ j with b[i]+u < b[i+1] and
b[i]+u+3.5 ≤ F, where u=t−b[j]. As in #359 use only M(E).
Average first-hit indicators at those b[i]+u for the same-age
comparison, holding REC, role and age fixed. This uses later marks
and cannot control every change in local activity. Also show the
nearest such point to E (tie earlier) for local conditions.

For each eligible E set L=earliest start−1 s, T=F+1 s−L.
For k=0..199 shift every B start by d=5 s+k(T−10 s)/200 modulo
T from L, keeping E fixed. Use integer arithmetic in 1/200 ns.
Call the mean hit over 200 placements R. At each placement query
the *unshifted* B sequence at t=L+((E−L−d) mod T).

1. If t ≥ last B, the next circular start is the first B after
   wrapping. This is the strict join. If t < first B, it too has
   no observed bracketing interval, but the next start needs no wrap.
   Report draws and hits separately. Removing just strict joins and
   averaging the remaining hits per anchor gives J. A wrap is impossible
   **as a recorded successor**. Its duration need not be biologically
   impossible. Count strict-join hits whose implied full gap
   T−last B+first B is shorter than every real B interval as a diagnostic.
2. Remove both tails, then insufficient follow-up, then missing
   alternative interval as in M. Average hits only at M(t) for C.
   Keep the original B series and its availability mask fixed. Never
   concatenate intervals or count rejection as zero. For every retained
   placement, direct linear first returns must agree with shifted hits
   in both windows (negative control for arithmetic). As a second check,
   adding starts strictly after E must not change the observed age.
3. Abstain on an anchor for **all** comparisons if no M(t) survives.
   Report exclusions and raw replay separately. Sum observed O and
   per-anchor means R, J, C, same-age and nearest over common anchors.
   With R>O the claim requires (R−J)/(R−O) ≥ 1/2 pooled and after
   each single date deletion. Fail below half pooled or if no pooled
   deficit, otherwise a deletion failure or nonpositive denominator is
   inconclusive. Report date counts, deletion range, unsupported draws,
   individual examples and the delayed window descriptively.
   Contrasts are sensitivities, not calibrated tests of independence.
   The 200 draws are deterministic comparisons, never extra encounters.

Run `python3 -I experiments/first-return-mask/score.py FILE` with
the verified CSV, adding `--details` for every anchor and miss.
Independently recount the main totals from the CSV using forward
rotations and different mask logic. Check boundaries on synthetic
sequences. Stop on disagreement. No tuning on the other dates.
