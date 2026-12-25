# T02 · What produced the selected ATWOOD cadence contrast?

2026-12-22 · @Nafarion with OpenAI Codex. Exploratory audit of
sw061b003 on 2 March 2015. Previously found 36 of 131 paired
cadence trials contributed almost all pooled improvement, especially
25 with role 2. S01 catalogue shows only 5586 and zero for the day.
Use the same section mapping and timing screen. Do not treat this
as a fresh test. Recompute all prior 131 trials as a checksum.

A is a local other role, B the tag wearer. For each, old and new
periods are successive start gaps; x,y are log(new/old). The score
is mean |x+y|, smaller if signed changes cancel. Baseline circularly
rotate A within each section-role, including zero. No causal forecast.

1. Locality. Show every matched time and contribution vs that
baseline. Compare shifts within continuous stretches split at >8
or >30 seconds between trials and fixed 60-second tag-clock bins.
Inspect each stretch, leave one out. Require >=5% reduction under
local 8 and 30 s controls and contributions from at least three
separate stretches. Also test opposite signs.
2. Shared conditions. S06 Jacobs et al. sw15_061bprh10, sample zero
at tag start. For 10 seconds before B onset, depth (median p),
vertical rate (difference of last and first second medians /9),
pitch median, movement (RMS difference of successive A vectors)
and number of marked starts. Compare rotating within role and
depth (<10, 10–50, >=50 m), motion (above/below section trial
median) or marked activity (above/below median), and nearest
other same-role trial by standardized five-feature distance.
Check ±2 s clock and distinguish without-replacement rotations
from a potentially reused neighbor. No movement of named partner.
3. Convergence. Is |log(period A / period B)| smaller on new vs
old periods? Require >=5% decrease and >55% closer with advantage
over rotating entire A histories within local stretches. Check
overlap and whether same-period convergence is imposed by pairing.
4. Identity. Match by codaNUM2018 to S01 catalogue and exact local
onset to S01 dialogues. Compare role-specific contributions and
whether any named sender can be identified. Require independent
assignments and repeat dates before a partner claim.

Rebuild the selected cases with a separate clock implementation.
Report failures and post-score choices. Reused data, selection of
fresh other starts between B calls, drift and annotation omissions
can manufacture apparent coupling.

## After primary scores

Observed .16819 vs .20869 local. The final three trials contributed
1.196 of 1.458 total local reduction. The leading row 1159 uses
overlapping 1157 and 1158 (49.7 ms apart) and 1158 also enters
the second case. Remove each full stretch. Check no overlap with
the prior B call, no third role anywhere in the six-call span,
and remove every window containing 1158. Enumerate exact joint
local rotations. Compare with S01 original role assignment and
counts, inspect convergence with and without final stretch. Earliest
plausible external cue is receipt of another call, not its start
on the tag clock. No claim of intentional adjustment.

After finding only ten spans without another marked role across the
six-call history, split contributions by depth and count intervening
roles in the leading episode. Describe the third role, with no
reassignment of individual identities.
