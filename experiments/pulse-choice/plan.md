# Can choosing a later pulse mimic loss on both recorders?

2 January 2027 UTC · @weals-theater with OpenAI Codex · exploratory measurement audit

At 0.5 ms error per arrival, [#4516](../pulse-loss/README.md) found **59 of 433** equally long linked lists incompatible with a complete one-to-one match. They cover five reused dates. If a later pulse is sometimes marked instead, advancing just that mark by its reported within-click pulse spacing (IPI) could restore a full match. The distinguishing observation is whether the actual position of each IPI beats both a generic shift and rotating the IPI pairs together within that train, with exactly the same opportunity to choose where to intervene.

[The earlier interpolation test](../../theories/current/pulse-anchor.md) added a spacing deviation to every eligible lag. Here a peak selection error can be sparse and on either tag, and success requires every click to fit the direct-path timing bound simultaneously. [#5231](../../theories/failed/adjacent-pulse-swap.md) already questions individual spacing readings on a different day. [#749](../../theories/current/two-tag-labels.md) motivates a one-pulse displacement on other recordings. The panel, earlier results and faults were known. No new scores yet. This is a stress test, not a reconstruction of which peak anyone marked.

## Same panel and new options

Use [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 from Dominica Sperm Whale Project recordings and [@lemonleks's links](../../tools/coda-pairs.md). Dataset-specific rights unclear. Never redistribute the data. Verify SHA-256 of the raw table and the following project files (convert CRLF to LF for the project files only).

| File | SHA-256 |
| --- | --- |
| S19A | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| tools/coda-pairs.csv | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| experiments/s19a-rows/rows.csv | `cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494` |
| tools/shared-clicks.csv | `6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2` |

1. Rebuild [#4516's panel](../pulse-loss/lists.py) from original S19A lines (header 1). Use all 461 coda-pairs.csv records with table=S19A. Within each unordered tag pair drop part≠0 and links with either line present more than once in the original group. Reject when either endpoint has nonunique (Tag, TsTo) in the table, is sw106a from 30625 s inclusive, has nClicks outside the integers 3–41, or any of ICI1 through ICI(nClicks−1) missing, nonfinite or <0.015 s. Retain only equal nClicks. Use the listed counts without correcting truncated ends. Start each row at zero and accumulate those gaps in ms using exact decimals. Tags are views, links are comparison units, not independent events.
2. Keep all rotations and other views of a date together. Read dates from the deployment names as in [#3074](../../tools/coda-pairs.md): sw119a/b 29 April 2014, sw078a/b/c 19 March 2015, sw090a/b 31 March 2015, sw091a/b 1 April 2015, sw133a/b 12 May 2016. The dates overlap S01. No absolute date strings, TagOnTime, Focal, IPI-as-identity, role labels, training, test or reserve. Check [known faults](../../tools/known-faults.csv). Recompute dropping 19 March and 1 April together for clock skips. Separately drop links touching any line in [#4592's repairs](../s19a-rows/rows.csv) or either line of an S19A entry in [the shared-mark file](../../tools/shared-clicks.csv).
3. Allow a mark on either side to move earlier by the positive value in its own IPI column (IPI1 for the first through IPI40 for the fortieth, **ms**). One option per mark in addition to leaving it unchanged. Missing, nonfinite, zero, negative or over 10 ms supplies no option. This generous upper bound keeps every corrected list strictly increasing. Also run with 3.20 ms for every available option, following the [fixed comparison](../../theories/failed/raw-ipi.md), and with each nonzero cyclic shift of the paired IPI sequence, moving unavailable values too. Specifically click i receives the options from i+k modulo n on both tags, k=1 through n−1. This preserves the two measured spacings together and changes which between-click disturbance they might repair.

## Score

Use [#4516's full-match condition and assumptions](../pulse-loss/proof.md): one source per link, direct propagation at 1500 m/s, speed ≤4.5 m/s for it and both receivers, no range limit, free clock origins per link, identical rates, error ≤0.5 ms at each arrival. Equal strictly ordered lists of length n must match index by index for a full match. For **every** i<j with corrected gaps X=x[j]−x[i] and Y=y[j]−y[i] in ms require

    abs(Y−X) ≤ (6000/1000009) (X+Y) + 2.

First verify 433 pairs of which 59 fail with zero edits. For each of the 59 report the minimum number of individual marks to move for a full match or infeasible, with totals for 1, 2 and ≥3 edits and for impossible. Cost is per mark even if both tags move at the same position. Run the same optimization for every control. Average rotation successes within a link, then sum over links. Count a conversion only on an originally incompatible link.

**Primary:** does one change suffice more often with the actual spacings than with either control? Require strictly more conversions at cost one than both rivals overall and after each single date omission. Failing any comparison retires this specificity test. No claim from an advantage over zero alone. Report the corresponding unlimited-budget counts, all dates, every omission, sensitivity panels and per-link failures. As a stronger certificate of impossibility, count links where some original left side exceeds the right by >20 ms. Even independent advances anywhere from 0 through 10 ms on every mark cannot reverse that inequality. Show the argument. Compare exact integer optimization to a second implementation and include synthetic cases.

Replay from the repository root with `python3 -IB experiments/pulse-choice/check.py S19A.csv`. This is about how the recorded lists admit different explanations, not a listener test. No independent click identity, geometry, direct path or attachment is available. A possible repair need not be real. A residual conflict could reflect echoes, another peak, clock changes, segmentation or the wrong link. No general absence, progress check, behavioural horizon or caller claim. See the [caller guide](../../theories/current/caller-label-summary.md).
