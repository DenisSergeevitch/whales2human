# T-89 · Does an upward change begin after an active vessel pass starts?

2026-12-29 · @SeiOkami with Codex · frozen exploratory plan

The research vessel is the emitter in an active sonar pass. The whale wearing the focal tag is the potentially exposed animal. At the scheduled minute boundary, does its first fully later depth trajectory move upward relative to a line based on its own earlier depth, more than in a silent pass by the same vessel on the same wearer with similar early depth history? If sonar timing matters, the upward contrast should start after the recorded boundary and exceed the same contrast computed wholly before it. Selection of pass timing, different dive stages, exposure carryover, and ordinary response to the approaching vessel can also create an active–silent contrast. A substantial contrast already present ahead of the boundary counts against a specifically post-onset reading. The recorded session change is a schedule proxy. This test cannot validate acoustic arrival, hearing or causation.

## Closest results and source

[#2520](https://github.com/DenisSergeevitch/whales2human/pull/2520), following [T-89](../../theories/failed/positive-control.md), tested early fluke cadence and also reported active-minus-silent two-minute depth displacement of −2.172 m at onset and −66.463 m at an earlier placebo on its original screened subset. Pass order and earlier depths differed. Its later screen sensitivity showed substantial changes to the retained support and stroke contrast. This audit asks whether the *timing distinction in vertical movement* holds once both windows are evaluated on identical, one-to-one same-tag pairs matched on movement before either target window. It uses the least depth of a minute rather than pressure at the minute's start. The overlapping 2016–17 deployments are exploratory. The 2009 and 2019 candidates have already been represented in [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847), which checked the archive and counted marked-sonar Baseline minutes. [#2063](https://github.com/DenisSergeevitch/whales2human/pull/2063) asked only about the pre-onset pressure distribution. [#3980](https://github.com/DenisSergeevitch/whales2human/pull/3980) predicted absolute within-pass pressure change from measured exposure and a donor buzz. Neither score is a test of a within-pair onset-minus-lead contrast.

Read only the published [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) adaptation at Git commit `17a427defdd6b1d084c02b253203027dbef7eb91:experiments/tagged-course/norway/headings.csv.gz`. Check the gzip bytes against SHA-256 `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b` before decoding. Credit Alec Burslem, Patrick Miller and Saana Isojunno (2026), the 3S collection and acoustic annotation teams, and @codeproger for the export and its checks. [Source deposit](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. Use only tag, UTC minute starts, session, yes/no sonar and least depth. No new recording access or reuse of coordinates or waveforms.

## Roster and grouping

Use only the following 15 tags with both active-protocol and silent-protocol labels in the previously published export. The rows below are the fixed reporting and leave-one-out groups. Join tags sharing full-record UTC dates and keep each deployment intact through midnight. This gives 13 potential groups before eligibility. Known simultaneous or same-whale counterparts stay in the same encounter even where their tag is absent from the trial roster. Distinct rows are observational groups, with unresolved dependence across days or repeated animals.

| Dates in published tag records | Eligible roster tags |
| --- | --- |
| 2009-05-21 | sw09_141a |
| 2009-05-22–23 | sw09_142a |
| 2016-05-09 | sw16_130a |
| 2016-05-13–16 | sw16_134b, sw16_135a, sw16_136a |
| 2017-06-29–30 | sw17_180a |
| 2017-07-01–02 | sw17_182b |
| 2017-07-03–04 | sw17_184a |
| 2017-07-05–06 | sw17_186b |
| 2017-07-07–08 | sw17_188a |
| 2017-07-10–11 | sw17_191a |
| 2019-09-05–06 | sw19_248b |
| 2019-09-12–13 | sw19_255b |
| 2019-09-16–17 | sw19_259b |

All groups are reused for one exploratory audit. No training or unseen test split. Date and session metadata and published results were read before this plan. No score for the proposed endpoint was calculated.

## Onsets and eligibility

1. Within each roster tag, sort exact UTC timestamps without rounding or flooring. Abort on duplicate tag/time keys. A candidate is the first row of a run whose session label differs from the immediately preceding recorded row, or whose preceding row is absent. An active candidate has one of `CAS CAS2 HPAS HPAS_ds HPASF-C HPASS-C HPASS-D MPAS MPASS-C PAS_mf XHPAS-C XHPAS-D`. A silent candidate has `NSF` or `NSS`. The first row of a tag can be counted as a candidate and will fail history coverage. A same-label gap does not create a new candidate.
2. Call the candidate minute t = 0. Require each exact UTC row t = −10 through +3 at 60-second intervals. Reject if any is absent. Require `sonar=no` for t = −10 through −1, even where the session says Baseline. Require the candidate session label at all t = 0 through +3 and `sonar=yes` throughout these four minutes for active candidates or `sonar=no` throughout for silent candidates. Report one mutually exclusive reason per rejected candidate, in order: missing coverage, marked prior sonar, pass label or sonar mismatch, nonfinite or absent depth. Test depth availability only at t = −9 through −1 and +1 through +3. Finite small negative readings are retained as sensor values. No condition uses the sign of the depth outcome or requires the whale to be at depth after onset.
3. This uses the conservative binary export flag, which includes test signals, protocol labels or sonar annotations. A ten-minute clean interval is the declared guard, with no claim about earlier carryover or unmarked sounds. No intervening-minute interpolation, cross-tag time matches, ship-to-animal offsets or compass measurements. In particular the broken depth sensor of sw19_255d is outside the roster, the 2005 clock mismatch is outside the roster, and the compass and buzz defects are outside the used fields. Ship-pass direction, sonar mode and exposure order can still differ.

## Match and score

For an eligible trial let `d(j)` be the least depth in metres over the minute starting j minutes from onset. Take early depth `D = mean(d(-9), d(-8), d(-7), d(-6))` and early signed slope `S = (d(-6) - d(-9))/3` in m/min. These features precede both target windows. Within a tag, enumerate active–silent edges with absolute differences at most 100 m in D and 20 m/min in S. Sort edges by `abs(delta_D)/100 + abs(delta_S)/20`, then by active UTC start, then silent UTC start. Greedily accept an edge only if neither trial has been used. Neither outcomes nor temporal order determine distance. Report all eligible unmatched counts and the count of matched pairs with the silent pass first.

For an anchor minute a, extend the line through `d(a-3)` and `d(a)`: at offset k the prediction is `d(a) + k*(d(a)-d(a-3))/3`. Let R(a) be the mean, over k = 2, 3, 4, of this prediction minus `d(a+k)`. A positive R means displacement toward the surface beyond the extrapolation. The post-onset score is R(−1); its outcomes start at +1, with the protocol-onset minute unused as a guard. The placebo is R(−6); its outcomes are −4, −3, −2. A minute's aggregate is available only after the minute ends. The post history is available at t = 0 and the placebo history at t = −5. Both anchors use a one-minute guard and a three-minute target. Trial selection and matching do not use target values apart from finite-depth availability. The protocol arm in the placebo is a future label used only to diagnose timing and is unavailable as a real forecast at t = −5.

For each accepted pair calculate post `P = R_active(-1) - R_silent(-1)`, lead `L = R_active(-6) - R_silent(-6)`, and `Q = P-L` in metres. Average pairs equally within a tag, tags equally within a group, and supported groups equally. Show every matched pair with group and UTC session locators, depth-distance and slope-distance, P, L and Q, and identify counterexamples (P or Q at most zero). Report all candidate, rejected, eligible, unmatched and pair counts separately by class or group as applicable. Report signed group count (Q positive, zero or negative), leave-one-group P/L/Q values, and the one-sided exact group sign-test tail `sum(comb(n,k), k = positive..n)/2**n` after dropping Q=0 groups. It describes directional consistency under independent exchangeable signs, which are not assured by the vessel protocol. Use exact decimal input and rational arithmetic for thresholds, ties and final averaging. Round only report displays.

An exploratory post-specific upward contrast requires at least five supported groups, mean P ≥ 5 m, mean Q ≥ 5 m, absolute mean L less than half mean P, and mean P and Q both positive after dropping each group. Five metres is a practical floor over the source's 0.1 m rounding; it is not a physiological effect estimate. If fewer than five groups match, report inadequate support. Otherwise, if mean L ≥ 5 m and mean L ≥ mean P, call the upward contrast pre-existing in this sample. A nonpositive P or Q fails the post-specific prediction. Other combinations that miss any of the gates are inconclusive. Compare observed values openly even when the result is inconclusive. Restrict interpretation to an onset-timing audit on reused cases. These groups cannot establish a new discovery or rule out small responses. Even five favorable independent signs give a best one-sided p of 1/32; selection and silent-before-active ordering can remain decisive regardless of that value.

## Replay

Run `python -I experiments/norway-pass-pretrend/score.py` and `python -I experiments/norway-pass-pretrend/check.py` from the repository root with Python 3.11 or newer and Git. Both read the pinned repository object without a network call and verify the gzip digest. The first uses per-tag timestamp dictionaries. The second reconstructs ordered minute runs and independently calculates the contrasts with integer tenths of a metre, checking each pair's support and signed contrast as well as the aggregate result. The independent replay may run the scorer once as a subprocess for comparison. Commit both programs before the first score. Keep the input at its published path and commit only original code, permitted results and credit.
