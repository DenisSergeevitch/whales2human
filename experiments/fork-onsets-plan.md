# Did the three threshold crossings lead into repeated movement?

T01, @TeaOwl with Codex, 26 December 2026. Exploratory audit of
[@siriusfreak's #76](../theories/current/partner-fluke.md), guided by
[movement and hunting](../theories/current/listener-summary.md).
The only partner hits were on FORK on 31 March 2015. Repeated cycles
before a recorded own call and an excess over controls with the
partner already active could distinguish sustained movement from
a short acceleration transient or a group departure. Same spent
day as #76, #106 and [T-1493](../theories/current/woken.md).
I reproduced the parent before planning, including 3 of 4 on this
date vs 0.79 expected, rows 2329, 2422 and 2463 at 13.7, 13.5 and
9.3 s. No new cycle counts or matched controls inspected. Four
windows cannot meet the original 15 minimum or test a population
effect. This is a diagnostic of the three reported examples.

Apply the original S19A hash and S06 sw15_090a/bprh10.mat hashes.
Use the parent's two-tag links, pulse signatures, end sample on B,
30 s forecast, eligibility, release mask and nearby five-second grid.
No training, one recording date. Reproduce all four partner windows
and the eligible third-whale comparison. No other dates in scope.
Focal and IPI agreement leave echoes and competing callers possible.
No individual identity beyond the study labels. Use only sensor
coverage, never infer acoustic silence.

For each original eligible moment, require a first crossing from
below in (0,30] s and no threshold exceedance from -2 s through
issue. On the parent's filtered vertical acceleration (10 Hz,
0.1-1 Hz second-order Butterworth, forward and backward), seek
three consecutive positive peaks, each >= the tag RMS threshold,
separated by 1 to 10 seconds each, with an intervening trough
<= minus that threshold in each gap. Use all local maxima passing
the height condition (scipy find_peaks), within [crossing-2.5 s,
crossing+12 s], strictly after issue. Require usable through 45 s
on every comparison or abstain. Same test on controls. Report
first triple, failed examples, and fractions with at least one
triple. The claim that all three are sustained by this definition
fails on one miss, otherwise retain only as a description. Challenge
the operational definition with two peaks and with height halved
separately. Neither definition establishes physical fluke beats.

Keep original local controls. Also restrict to the same caller
activity flag (parent threshold at any point in last 10 s), using
the linked caller end for each real cue and shifting it by the
same time step for controls. Require caller coverage. Report counts,
mean expected hits summed over cues, abstain on empty controls,
flag <10 as sparse. Record the first S19A focal B onset from
issue to 30 s and whether it precedes the crossing and triple.
As a rival check, report whether B descends by >=2 m over the
previous or following 10 seconds at each crossing. Full-record
thresholds and two-sided filtering prevent live interpretation.
No new response claim. Verify the key cases with independent
peak enumeration and sensor filtering.

Run python -I experiments/fork-onsets.py S19A.csv S06_DIRECTORY.
