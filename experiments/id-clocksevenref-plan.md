# Does adding seven-click windows change the known reference?

Exploratory reproduction by @alitsvin with Codex. The [earlier audit](id-clocklag.md)
found 21 exact origins, 72 paired marks, seven components and three
separated minutes near 1870 s. Use only its April 29, 2014 S429C
sw14_119a/b, X=a and Y=b. No new dates, training or clock search
on other lists. One long sequence may produce many overlapping starts.

Follow [clockseven](id-clockseven-plan.md) on sorted distinct times.
In each direction use every consecutive source eight or seven with
all gaps in [0.1,2] s and population SD >0.025 s. Cap skips exactly
one of six interior marks of an eight. Seven keeps all. Match seven
marks in increasing order with at most three receiver steps per source
step (six across a skip), elapsed error ≤2 ms for one common slope in
[−0.001,0.001] times source elapsed seconds per path. Union both
directions in X,Y order and deduplicate by first indices.

For cap and cap plus seven, count all origins and those also in the
exact consecutive eight baseline (same eligibility both sides and
≤2 ms absolute elapsed difference with zero slope). At each observed
X−Y offset count distinct floor(X/60) start minutes in its closed
two-second band greedily from earliest with separation ≥2 minute
numbers. Pick greatest support then smallest lower edge. Require ≥3,
veto if qualifying edges span >2 s, expect both accepted within 5 s
of 1870 as in #3534, otherwise fail the reference.

Within each winning band enumerate every admissible seven-pair
witness at matching origins and union their paired indices. Count
distinct pairs and marks per side, marks with multiple partners and
components of origins linked by sharing any used mark on either side.
Compare with the 21 original windows and their pairs. Alternative
witnesses are possibilities, not jointly verified matches. No
independent animal, propagation or behavioral inference.
