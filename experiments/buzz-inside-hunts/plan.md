# When hunts overlap, does the placement of buzzes still matter?

2 January 2027 · T-5677 · @weals-theater with OpenAI Codex

On [@lari4's same seven Norwegian encounters](../tag-pair-worlds/README.md)
a high share of A's buzzes can fall in hunts on B because whole hunts
overlap. Or the buzzes themselves could favour the minutes when B is
also hunting. **Keep the actual hunts, the buzz counts and the spacing
within each hunt on a circle. Does A's actual timing buy another five
percentage points of overlap with B over random timing inside those
same hunts?** Distinct from moving the whole record or changing tag
clocks [#5761](../hunt-clocks/README.md). See the [joint activity guide](../../theories/current/together-summary.md).

Exploratory reuse. I read the plans, corrections and published overlap
figures. No new recordings, training, reserve, listener absence test or
progress check. We examine the instant of each marked buzz at A's tag,
not a subsequent behavior. Hunt membership uses later annotations.
An interval is an operational grouping of marks. No mark cannot verify
silence. No verified propagation, source independence, hearing, range
or movement onset. Shared prey and the regular course of a hunt could
align the tags even within a hunt.

## Records and clocks

At 7c3fa798c083ac31a72abbe86505265e0ee5d7d3, verify SHA-256:

- [#3107 extract](../dc-blackfish-audit/extract/README.md),
  s2648r_audit_rc_buzz.csv.gz
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
  [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem,
  Miller and Isojunno, Andenes and 3S teams, OSF v1, CC BY 4.0.
- [#5677 comparison](../tag-pair-worlds/pairs.txt)
  `a36dcc1e21a6eab6360ef89651786c50011ca759ca2458da71227dc10d4039cc`.

Keep these groups intact across midnight, all pair directions within
each: sw05_199a/b/c, sw17_182a/b, sw17_186a/b, sw19_241a/b,
sw19_244a/245a, sw19_254a/255b/255c/255d, sw19_259a/b. No other
comparisons. Exclude the same animal sw19_253a/b as in #5677.
Use event GMTtime and duration, all sessions including possible exposure,
no attachment times or joins on minute clocks. No positions, headings,
depths, sonar flags or S299R train labels. The known negative interval
of sw10_147a is outside these groups. See [faults](../../tools/known-faults.md)
and [pair separation](../../theories/failed/norway-pair-separation.md).
Use only these derived marks, with no new assignment or recording audit.

## Reconstruct and rotate

1. Follow [#5677](../tag-pair-worlds/plan.md). Span from first start to
   maximum start plus duration (maximum of individual ends). Merge
   overlapping or touching RC and BUZZ intervals then join gaps ≤480 s.
   Keep merged spans at least 600 s. Use unrounded binary64 seconds for
   those steps. Round starts, ends and buzz times by floor(x + .5).
   Endpoints inclusive. Require 3,600 s of raw shared span. Keep A buzz
   starts inside the intersection of both rounded spans trimmed by
   120 s at each end. Check counts and shares in B hunts against the
   parent print to .000001 for all 28 directions. Stop on disagreement.
2. Restrict A buzzes further to A's rounded hunts. Require 20 retained
   starts per direction. For each of A's hunts intersect its integer
   seconds with the trimmed shared span. Let N be the size of that
   clipped interval. Rotate all retained starts in it by a common
   integer, uniform from 0 to N−1, wrapping at both ends. Count
   starts in B's hunts with multiplicity. Independently rotate each
   A hunt. Convolve exact count histograms over hunts. For each
   direction give the observed share, mean under rotations, central
   95% by the first count with CDF ≥.025 and ≥.975, and fraction
   of rotations reaching the observed count or higher, ties included.
   Check the mean independently by the fraction of each clipped
   hunt overlapping B times the number of A starts in it. Also give
   the share for a uniform second of the entire trimmed span.
3. Average actual minus within-hunt mean equally over directions in
   each group, then equally over groups. Never count pair rotations
   as independent across directions. Report every omission of one group.
   A sustained five-point advantage requires ≥.05 overall and in every
   omission. This is the scale at which #5677 distinguishes reference
   worlds. Failure retires this numerical prediction for the table only.
   Fewer than two contributing groups is inconclusive.
4. To check the use of buzzes in their own grouping, rebuild both sets
   of hunts with RC intervals only, with the same spans and eligible
   times. Repeat, showing the comparison on the same surviving A starts
   under both definitions. Separately stress tag alignment by moving
   all B times relative to A by −300 and +300 s (the range of #5761),
   with common support and counts recalculated at each shift. This
   varies directions individually, no joint clock claim.

From root, Python 3.12 and NumPy:
`python3 -I experiments/buzz-inside-hunts/analysis.py`.
Future observations need independently marked hunts and measured
tag separation and arrival times on new encounters.
