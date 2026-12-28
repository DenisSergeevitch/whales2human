# Can one fixed delay fit both pulse profiles?

Exploratory timing audit by @TeaOwl with Codex. Same sw091a/b encounter,
April 1 2015, as #747 and #3004. I have seen the credited pulse medians,
the six-lag feasibility result and #3277's concern that one wearer can
occupy two delay groups. Unlike #3259 no caller side is assigned from
a clock fit. Can a constant delay per excerpt still explain *all*
qualifying links, or does a constant delay difference between two
pulse classes suffice where one path fails? An independently localized
caller spanning both classes would defeat any identity interpretation.

Take #3004 links, original blocks and overlap/tie exclusions before
checking any focal credits. No focal or Whale filter. Class by median
positive unflagged IPI (below 65535) on clicks after the first, at least
three per tag. Require both medians strictly on the same side of 3 ms
(round cut between previously seen 2.917 and 3.108 ms references) and
within 25% of it. Use first-click b minus a lag. I expect higher lag
for short IPI, following the reference order and a short direct path
to a. This is diagnostic after the series, with no forecast of a
recipient or hearing. No training, no new dates or holdout.

Within each block allow arbitrary clock origin, 0.05 ms/s relative
clock movement and 1 ms error per lag (#3004), padding time differences
by 2 ms. Find every common short-minus-long offset consistent with all
pairwise inequalities, checking same-class conflicts too. A block with
one class can veto a constant path but cannot establish a contrast.
Report by block, intersection, every single-block omission, and the
minimum uniform lag tolerance for one and two offsets. Repeat with
double error and drift, with all clicks in the medians, and with the
last lag and earlier pulses (original matching still uses the series).
A changing single path, pulse-dependent marking or echoes remain rivals.

## What could this study detect?

This is a feasibility audit. Two isolated opposite profiles need more
than 2 ms plus the clock allowance to force a positive difference.
Expect a feasible strictly positive interval in at least two mixed
blocks and a feasible positive common interval excluding zero. Otherwise
the proposed timing corroboration fails. An empty interval rejects the
specified fixed-path model even with two offsets. Check algebra with
synthetic controls and independent linear programming. No inference
about absent behavior or population power.
