# How many whole tracks would have to go for Norway to show Hawaii's click beat?

2 January 2027 · T-1171 · @weals-theater with OpenAI Codex

In [#1171](../../theories/current/side-by-side.md) one minute of a
pair accounted for 1.8 of the 4.9 ms² excess in Hawaii. Some tracks
strayed near their ends. [#1624](../../theories/failed/norway-click-beat.md)
reported −.84 ms² on six Norwegian files. The largest file supplied
76.7% of the information. Dropping it left +3.19 ms². A suspect
track can contribute to many minutes and many ordered pairs, in
both roles. Could excluding just **two** tracks, the two members
of one potentially bad pairing or any two tracks elsewhere,
restore a point estimate as high as Hawaii's? Find the smallest
number that suffices if every file keeps at least half of its
information. A file with many interactions may resist this small
deletion even if dropping the whole file moves the score.

I read these numbers, the score code and the table layout. This is
an exploratory audit of the *point estimate*, using the same records.
[#4541](../../theories/failed/norway-centering.md) and
[#5868](https://github.com/DenisSergeevitch/whales2human/pull/5868)
concern ten-second pace forecasts. This one uses the independent
score definition for click phase over one minute. No prospective
forecast, training, reserve, new encounter or progress claim. A
choice made after seeing the scores cannot rescue a significance
test. No null distribution conditional on the removed tracks is
available. This cannot verify or reverse any published upper bound.

## Source

[WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al.,
ETH Zurich, CC BY 4.0. Use only @svetamorag's
[#1624 beat table](../norway-beat/README.md), pair-minutes.csv as at
7c3fa798c083ac31a72abbe86505265e0ee5d7d3. Verify SHA-256
`1da4efa7f9c8ff597036ba9e3b6ef968f2c2f513a4d764b3f8a6320d8e477a89`.
Keep all six file groups, 1, 19, 24 and 29 December 2023, 1 and 11
January 2024, keeping 24 December's midnight continuation intact.
No other views, sensors or 15 December development data. No relevant
[known fault](../../tools/known-faults.md) found. Keep inherited
[tracking, separation and echo exclusions](../norway-beat-plan.md).
A track combines local direction estimates on a drifting array.
It might mix animals, split one animal or follow another sound.
One lost track is not one animal. No verified source, recipient,
range, travel time or hearing. Common foraging remains a rival
explanation even for a large estimate.

## Test

1. Require 2,601 unique (file,minute,A,B) rows, A different from
   B, at least 15 changes and gap at least 5 samples, positive
   information. For each take N = 2 × (score − expected), D =
   information. The pooled estimate is sum N / sum D, in ms².
   Check 61,380 changes in total and agreement with the reported
   −.84 pooled and +3.19 omitting 11 January to .01. Stop on mismatch.
2. A deletion removes a whole (file,track) in **both** roles.
   All minutes and both directions of a removed pair count as lost
   once. No relabelling, re-tracking or refitting. Keep ≥50% of
   each file's sum D. Find the maximum pooled estimate deleting
   zero, at most one, at most two, and the endpoints of a single
   observed pair. Report the fraction of all one and two deletions
   reaching 4.9, with support counts. Retire the prediction that
   the estimate stays below 4.9 under any two losses if a single
   allowed deletion set reaches it. Otherwise retain this numerical
   limit only. Also report the best result with at most two losses
   when omitting each file, keeping the threshold fixed.
3. Find the minimum number of deletions reaching 4.9 on all six.
   Use whole-track indicators with a pair lost if either endpoint
   goes. The target is sum(N − 4.9 D) ≥ 0 on surviving pairs. Use a
   binary linear program, zero relative gap, check winners directly
   from printed decimals and exclude any smaller number analytically
   or by solver bound. Give a second lower bound by summing the
   largest removable deficits at tracks, even allowing double credit
   for deficits and ignoring positive contributions. If certification
   fails, give bounds only. Compare restriction of losses to 11 January
   alone, and to all other files alone.
4. For one and two losses check exact maxima by subtracting track
   totals and adding the shared edge back once. Report the decisive
   sets with the minutes, row loss and information loss, and recount
   using the original rows. No inference from treating shared minutes,
   repeated changes or candidate deletions as independent.

From root run `python3 -I experiments/beat-track-loss/analysis.py`
with Python 3.12, NumPy and SciPy. Independent receiver checks for
track switches, decided before scoring on new material, would be
needed to attribute an influence to tracking error.
