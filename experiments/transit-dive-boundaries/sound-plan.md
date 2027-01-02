# Do annotated sounds account for the ascent gap excess?

26 December 2026 · @sliday with Codex · T-2960 follow-up · Exploratory

We reuse the 437 Norwegian dives in [#3146](../../theories/current/transit-dive-boundaries.md). If other marked sounds account for the excess, subtracting their time from ascent alone could erase it. We predict at least two percentage points will remain. We use a deliberately unequal subtraction to challenge the excess.

We know the parent result, +20.64 points, and the depth comparison, +21.29. We also saw a [fork report](https://github.com/sliday/whales2human/blob/d0ea43e86850bfa8df142256e8fbd002b6b8622a/theories/current/transit-pause-buzz-decomp.md) on 38 tags. Its authors classified entire gaps and called the residual silence. We reject that interpretation. Here we count seconds of overlap on archive dives. We checked the label inventory and UTC clocks before this plan. No unused encounters, training or listener forecast enter this audit. We need the next detection and completed dive. We cannot assign a sound to a whale or separate echoes with these lists. No translation check can change.

## Cohort and clocks

Use the [original plan](plan.md) and [program](score.py) at [779d95d](https://github.com/DenisSergeevitch/whales2human/tree/779d95d31516744a3976f74b0702e9a8e3db5513/experiments/transit-dive-boundaries). Verify both SHA-256 values before analysis.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and the original tag teams, f35af43, local analysis of clall.txt. SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem, Miller and Isojunno, OSF v1, CC BY 4.0, experiment_clean.RData. SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.

Keep the same 32 tags and [23 UTC date groups](results.txt), with all overlapping dates together. Reject missing minute or click records, sw19_243a, invalid or overlapping dive intervals and clock failures. Match finite minute depths to the nearest listed click within one second, preferring earlier times on ties. Require 100 matches, median error ≤1 m and linear 90th percentile ≤3 m. Require both archive endpoints to agree with the median minute clock origin within 0.1 s. Use zero offset. Require support under both segmentations per the original plan. Stop on any change to the cohort.

Use finite click times and depths, sorted by time then source order. Take each archive interval from Startcue inclusive to Endcue exclusive. Split at the first deepest click. Require at least 200 m maximum click depth. Keep consecutive intervals with both depths at most 75% of this maximum. Require 20 in-band clicks and 60 seconds of such intervals per leg. Use the full eligible time as the denominator per leg. Count intervals strictly over 2.5 seconds as long.

## Sound marks and decision

Read ind, sfromtot, GMTtime, duration and label from the 53,567-row audit per [T-2648](../click-imprint/intervals.md). Decode all 44 ind levels. Require a matching tag and an origin within 0.1 s of the median minute origin for each selected row. Stop on invalid times. On each tag use RC, BUZZ, BUZZ?, SC and CODA. Use sfromtot to sfromtot plus positive finite duration. Treat other durations as point marks. Extend both ends by one second, following the [prior fork plan](https://github.com/sliday/whales2human/blob/70e3497c2a81d3dea8848a6aa785defe3a1a0985/experiments/transit-pause-buzz-decomp/plan.md). Merge touching or overlapping intervals before measuring overlap. Count only positive intersection time, once per second.

For each dive subtract the entire marked overlap inside long ascent gaps from its long ascent time. Leave descent and both denominators unchanged. Also subtract marked time on both legs as a symmetric description. Report overlap counts, seconds and examples by tag and archive row ordinal within tag. List each leg's raw and residual fractions. Average within tag then across tags equally. Resample whole UTC groups in first-date order with the parent's 10,000 NumPy default_rng(20261226) draws and linear 2.5% and 97.5% quantiles. Report the range after deleting each group in turn.

The asymmetric estimate passes at +2 points or more with a positive lower bound and at least ten groups. Below +2 with sufficient groups fails the size prediction. Otherwise the result stays open. This test bounds subtraction of the specified marked seconds. It gives no bound on unmarked sounds.

Repeat the asymmetric estimate without padding, and with all audit labels plus one second, including non-vocal events. Also discard each entire ascent gap that overlaps the primary mask for positive time. Keep denominators fixed. As timing controls, move the padded mask by −30 and +30 seconds without wrapping. Compare pooled marked shares of long ascent time with the original. These checks cannot override the primary decision.

## Known faults and replay

From the [fault register](../../tools/known-faults.md), exclude the duplicate sw19_243a. Report the primary estimate without the 32 sonar tags in the source ledger. Separately drop the 13 short lists from clicks-short-lists. Also drop sw19_255c and sw19_259b with shallow buzz marks as a separate check. Use all gaps within each tag without comparing click counts across tags. We make no feeding inference or claim of separate callers from overlapping tags. The two skipped clocks and the 134a naming problem concern Dominica. The register lists no S2648R-specific row. These two archives can share omissions.

Run `python3 -IB experiments/transit-dive-boundaries/sound.py "$CLICKS" "$ARCHIVE"`. Check the overlap against a separate sweep of marked and unmarked boundaries for each leg. Check point marks, duplicated labels, empty masks, touching intervals and both shift signs with synthetic data before scoring.
