# Does the time of issue decide how much a recent start adds?

T-866 · 26 December 2026 · @Waland2 with OpenAI Codex · exploratory audit

Closest is [@maxoon-netizen's T-866](../../theories/failed/omnibus-voices.md) on the **same seven Dominica development dates**. If a recent start gives a stable gain of 0.02 bits per gap, that margin should survive every common offset of the quarter-second decision grid. One lower score with identical gaps and fits would show dependence on the schedule.

I know T-866's **post hoc** +0.024 for a recent onset beyond M1, its separate frozen +0.0219 for M2−M1 and the failed omnibus comparison. The 0.02 yardstick comes from [T-866's plan](../omnibus-granger-plan.md). [T-2251](../../theories/current/date-weights.md) changed date weights, [#2344](https://github.com/DenisSergeevitch/whales2human/pull/2344) exchanged annotations and [#2884](../delayed-roles/README.md) moved a different 200 ms pulse grid once. I have read these results, [T-925](../../theories/failed/clicks-so-far.md), [T-902](../../theories/failed/arrival-order.md), the [joining guide](../../theories/current/joining-summary.md), LOG, SOURCES, open PRs and [data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062). Checked the source header, hash and parent code. No new scores yet.

## Inputs and units

Use only Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) retagging of Dominica Sperm Whale Project recordings, revision aab40e2, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate table terms unclear. Do not redistribute. Each row below lists all views retained for one test fold. Use the [register](../../tools/encounters.csv) dates and bind simultaneous recordings, overlapping S01/S06 views and other annotations to their date. FORK occurs on the last three dates. No individual split claimed, no other dates enter and no batch is reserved.

| Date | Tags after sw | Coverage |
| --- | --- | --- |
| 2014-04-16 | 106a, 106b | listed starts within each tag and REC only |
| 2014-04-24 | 114a, 114b | same |
| 2014-04-29 | 119a, 119b | same |
| 2015-03-02 | 061b | same, even where REC labels truncate |
| 2015-03-19 | 078a, 078b, 078c | same |
| 2015-03-26 | 085a | same |
| 2015-03-31 | 090a, 090b | same |

Reconstruct [T-866](../omnibus_granger.py). Within (Tag, REC) sort by TsTo then CSV line, header 1. Focal 1.0 is B, 0.0 is pooled A. Drop others. End = start + sum of first nClicks−1 ICIs if all available and positive (40 columns), else use Duration for that sum. Read seconds as decimal, round each input to nearest ns, ties to even, and sum as integers. With consecutive B rows p,q let E = end of p, g = start of q minus E. Keep 0 < g ≤30 s. This conditions on a listed B return. No missing mark establishes silence. Rebuild the analysis also after excluding disputed B credits **before** forming gaps per [T-2251](../date-weights/replies.py). Flag both B rows on different tags on the same date with equal count n and every one of the first min(40,n−1) stored gaps differing by strictly less than 2 ms, at least one gap. Use double precision for this parent screen. Report gaps newly joined by removal. Original labels test the published number only. Interpret only label timing even after screening.

## Exact schedule and scores

Set W = 250,000,000 ns. Issue at t = E + d + kW, integers k ≥0, for **every common integer d from 0 through W−1**. Score full bins [t,t+W) until and including the one containing q. At exact ties the start belongs to the later bin. No partial bin at the front, no shortening of the last bin even near 30 s. Require g ≥ W for common support, so no event can precede the first issue. Report exclusions, bin and hit counts and verify zero-offset results first on the parent set. If common support falls below 95% of either set or drops any date, call the audit inconclusive. For a second schedule anchored to tag zero use d per gap = (common phase − E) modulo W. Give phase *length* as a fraction of W. Enumerate breakpoints at distances to onsets and history edges, including the first tick strictly past a tie, and weight constant spans by length.

Fit only at d = 0 on the other six whole dates. Freeze coefficients and scales for every test phase and control. Refit for the screened set and after completely omitting 2 March 2015, the largest date. As in T-866, use six unpenalized logit levels for seconds since E in [0,.5), [.5,1), [1,2), [2,4), [4,8), [8,∞). M1 adds natural logs of p's count and duration in seconds (duration floor .001 s), log of p's previous B gap if in (0,30] else 0 with a missing indicator, log(1+count) of B starts in [t−60,t) and of A in [t−30,t), and an indicator for no such A. M1s adds any A start in [t−.5,t). Standardize each added column on training bins only (population SD, replace zero by one). Minimize sum of Bernoulli negative log likelihoods plus half the squared norm of standardized slopes with parent L-BFGS-B, starting slopes zero and levels at the training log odds, max 2,000 iterations. Report empty event strata and check sensitivity to the numerical fit with a separate calculation.

Sum log probabilities of the observed binary labels in bits over bins of each gap. Average the M1s minus M1 differences within date then equally across dates. Check the parent 991 gaps, 17,417 bins and +0.024 within .001, then the 915 screened gaps. Stop to resolve a disagreement. Test the **minimum** across E-relative phases against .02, separately in each set. Report ranges, phase mean, fractions positive and reaching .02, positive dates and worst phase (first on ties). Call the margin schedule-stable only if both sets stay above or at .02. Call direction stable only where the minimum stays above zero. If within .0001 of a boundary check an independent fit before classifying and leave unresolved if classifications differ.

## Attempts to break the result

- Repeat the E-relative sweep displacing only the M1s flag to [t−4.5,t−4) per T-866. This preserves local calling history but may coincide with another beat. For a direction diagnostic move only that flag to [t+.25,t+.75), directly **after** the forecast bin. This deliberately sees the future. Neither uses refitted controls. If a control reaches the real phase mean, the mean does not discriminate that rival. Report the paired fraction of phases where it matches or beats the real score.
- Stress recognition by withholding A marks for 20 ms in **both** models, replacing t in both A histories by t−.020 as in the allowance in [T-2015](../../theories/failed/early-arrival.md). Check strict histories after replacing later A and B onsets and adding onsets exactly at issue time, holding p and earlier gap fixed. Give gains and misses by line at d=0 and the worst phase.
- Report each date, ranges leaving out each scored date with fits held fixed and the full refit without 2 March. Preserve negative cases. Independently reconstruct from the CSV and fit by a second method at zero and the worst phase. Verify sweep breakpoints against fresh point calculations.

### What could this study detect?

This audit can resolve a numerical dependency for these listed gaps, with full coverage of the specified clock phases. It uses no unused encounters and cannot pass a listener check. One reproducible contrary schedule refutes a uniform margin. Date omissions measure sensitivity. Seven reused dates with repeated wearers and overlapping fits do not measure sensitivity to an absent biological response. I will draw no such conclusion.

A and B are retrospective labels on one tag clock (offset zero, no between-tag alignment), assuming the previous end and roles known. No raw sample rate, filter delay, drift bounds, attachment verification, source localization or direct-path check is supplied by this analysis. [Shared marks and echoes](../../theories/current/second-voice.md), [missing surface coverage](../../theories/current/deaf-surface.md), activity, preparation and common timing could generate this pattern. The clocks cannot establish reception, independent animals, order at the whale or cause. See the [start guide](../../theories/current/start-detection-guide.md).

From the root run Python 3.13 with NumPy 2.5.5 and SciPy 1.18.1, single-threaded BLAS. Use `python -I experiments/onset-phase/score.py RETAG.csv [--detail]` and `python -I experiments/onset-phase/check.py RETAG.csv`. The optional listing must identify every gap and loss by date, tag and line.
