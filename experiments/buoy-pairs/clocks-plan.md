# Can synchronisation rule out one source emitting twice?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Post hoc extension. The [first decision](plan.md) failed at 20/108.
The [position search](positions-plan.md) constructed 82 two-pulse
single-source examples under free offsets. Their first solutions
required spreads from 76 to 486 ms. That is many orders above the
buoys' reported <1 µs accuracy to UTC. We checked the [source
guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md),
inspected positions against T-1469 and started extracting navigation.
No new scores. All dates already used. Keep the fixed 108 and original
decisions, regardless of the outcome here.

## Data and allowances

Use the same S09 files, attribution, clocks, row IDs and grouping
as before. From each HDF5 file's recorders/Rec-{A,B,C,D}/track
read x,y,z at the second nearest to each local mark from the file
start, seg_start plus its relative time, ties to even. Index as in
[T-1469](../s09_3of4_pace.py). Check these arrays against the
T-1469 snapshots at their stated times. Keep only local differences
and depths in a small derived table. Round stations to mm and centre
each pair horizontally on the first row's A.

Take the earlier local mark's position for each nominal receiver.
For both marks allow the rounded separation between that receiver's
two recorded positions (up to whole mm), plus 1 mm for rounding and
r = 2 m, the position accuracy in the guide. Treat r as a scenario
for total residual position error, including time sampling and sensor
offset. The stated accuracy provides no hard bound on all such errors.
Allow 1 ms picking error plus 1 µs clock error independently per mark.
Call the position allowance plus c times the total time error W_i.
Keep c = 1469.1 m/s, v = 10 m/s. Use straight rays, flat surface,
nonnegative source depth, the original path multiplicity and arbitrary
omissions. Distinct arrivals can be assigned differently on every buoy.

## A necessary test on all eight arrival times

Consider two pulses t seconds apart. If just one is represented we
can set t = 0. Otherwise t is at most

    [c (latest mark − earliest mark) + D_max + 2 max W_i] / (c − v)

by the triangle inequality, where D_max includes all virtual stations
(direct at positive depth h, image at −h). Include pairs at one buoy.
At each station with c g_i > 2h_i + 2W_i the two marks must use both
emissions, hence intersect with

    [(c g_i − 2h_i − 2W_i)/(c+v), (c g_i + 2h_i + 2W_i)/(c−v)].

Round endpoints outward to µs. Split at multiples of 1 ms, covering
closed endpoints, optionally trying coarser bins first to prune.
For a bin [p,q], assign the two local marks in all 12 ordered ways
to distinct first or second emission, direct or reflected arrivals.
The distance to the corresponding nominal virtual station from the
**first** emission, plus c times that emission's unknown time, must
lie in one of the following intervals per mark at time s.

    first emission       [c s − W_i, c s + W_i]
    second emission      [c (s−q) − W_i − vq, c (s−p) + W_i + vq]

Intersect repeated paths and enforce reflected minus direct in
[0,2h_i] on those intervals. Test every surviving combination.
Let B be the smallest upper endpoint across stations. Subtract B
from the intervals to get [a,b]. Then each true nominal range d to
the first source is in [R+a,R+b], R = B − c times first emission
time, R ≥ 0. Enforce all pairwise triangle inequalities as necessary
bounds on R or exclusions. Require Z ≥ 0 and |Z−h_s| ≤ R+b for
virtual station (x,y,h_s), with signed depth h_s.

The source coordinates (X,Y,Z) give an affine quantity per buoy

    A_i = X² + Y² + Z² − R² − 2x_i X − 2y_i Y.

Writing N = x² + y² + h_s², squared distances imply

    L = 2aR + max(a,0)² + 2h_s Z − N ≤ A_i
    U = 2bR + b² + 2h_s Z − N ≥ A_i.

For negative a the lower bound uses d² ≥ R²+2aR, also valid if
R+a < 0. Require each lower at a buoy to be ≤ each upper there.
Compute w_i as alternating signed three-row minors of the matrix
with rows (1,x_i,y_i). Then sum w_i A_i = 0. For w and −w require
the weighted sum of any L for positive weights and U for negative
weights to be ≤ 0. Eliminate Z by pairing each lower and upper.
Check if the resulting bounds on R intersect. Use exact integer or
rational inequalities with baselines rounded outwards. A surviving
combination is undecided. A rejection requires exhausting every bin
and assignment. No exclusions from failed numerical searches.

## Tests

Count exclusions overall and by date. Does the proportion exceed
one half pooled and leaving each date out? How many of the 82 are
now ruled out? Compare with the local duration overlap alone at
these allowances. Show the same veto at r = 0 with exact clocks,
at r = 5 m and 3 ms picker error, and separately at 10 ms clock
error with primary position and picker allowances. Repeat the
two-location construction of the second plan at each mark's own
updated station position, counting the overlap with exclusions.

At each of the 108 new geometries repeat the reference-underwater
500 m direct and image control, alternating paths on a moving
source, and distant second-source controls as in the first plan,
using all geometries without a gap cut. Round marks to µs. Keep
the nominal stations fixed during simulation. Include an assignment
using both paths of emission one on A and B, both of emission two
on C and D, 0.25 m east after 25 ms. Rejecting a true one-source
control invalidates the calculation. This tests the eight-mark model
only. Calibrated time cannot authenticate a peak or count animals.
