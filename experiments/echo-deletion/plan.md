# Can removing one sinking line erase two incompatible delays?

2 January 2027 · T-4386 · @weals-theater with OpenAI Codex · exploratory

[@Tenischev's rule 6](../group-turns/plan.md#method-in-full) removes
a line and nearby pieces before asking whether a Gulf contrast remains.
[@antonakulov's #5195](../dual-echo-dive/results.md) finds overlapping
fits that could not both belong to one delay within a 14 ms tolerance
on those same 73 encounters. **Can rule 6 delete both members of such
a pair?** A witness would show that the exclusion can go further than
subtracting one delay. It would not establish two animals. Different
from [#4404](../../theories/current/echo-route.md), which assigns a
path to explain the mean, and [#5218](../echo-opportunities/README.md),
which controls the number of fits. [Listener guide](../../theories/current/listener-summary.md).

I read published outcomes, plans and code including the 25 positive call
windows and 37 positive matched windows. This is a cross-check of two
measurements, with no training, reserve, new encounters, biological test
of listener absence or progress claim. Use only the derived tables of
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. No identified sender, independent
recipient, known arrival or verified direct path. Common dive phase,
detection changes, multipath and spurious fits could produce pairs.
A call is selected retrospectively. Comparison moments may have calls.

## Input and comparison

Repository at `7c3fa798c083ac31a72abbe86505265e0ee5d7d3`. SHA-256:

```text
2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58  experiments/group-turns/new/encounters.csv
7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0  experiments/group-turns/new/moments.csv
58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa  experiments/group-turns/new/pieces.csv
3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb  experiments/gulf-fast-start/deployments.csv
```

Apply [#5195](../dual-echo-dive/plan.md) on all 73 `new` encounters.
Require no listed holes and whole=1 at 0 (selected coda midpoint at
recorder) and all 26 offsets −48 to −15 and +15 to +54 minutes by 3
inclusive. Group transitively by any UTC date of clock−4080 through
clock+4320 seconds. Reject S9 if reaching 2020-04-02 or later. No
longitude used. Keep every available view in its original date group.

For each moment m, count one-minute fits by ends t+30 where t is
printed centre in seconds. Use (sinking − rising)/(all + 3) in
(m−900,m] and all in (m−360,m]. Sink at way ≥.3 ms/s and rise at
≤−.3. Take the three offsets nearest to 0's feature vector by squared
difference summed after dividing each square by the respective
population variance among all 73×26 offsets. Use exact fractions, ignore
constants and break ties by earlier offset. Freeze choices over omissions.

## Two readings of the same fits

1. Use centres in (m+360,m+1080]. Keep sinking fits. Let H be depth_m
   minus 10 m, with depth 685 for dep01_s6. For the straight delay
   d(x)=ms+way×(x−t) in ms take L=d(t−30), U=d(t+30). Require L>3,
   U+3<2000H/1450, U−3>L+3 and 2H ln((U−3)/(L+3))>120/(1−2/1450).
   Intersect each pair's minute intervals with the closed target
   window. Require ≥30 s overlap and signed difference >28 ms at
   both overlap endpoints in the same order. This is the primary
   #5195 screen. Verify 25/73 and 37/219 before interpreting.
2. Rebuild [#4386's lines](../group-turns/turn.py) across each full
   recording, treating printed decimals as exact. Link two fits with
   0<Δt≤95 s, ways within 1 ms/s and delay change within 14 ms of
   Δt times their mean way. Take undirected connected components.
   Among all pieces centred in the target interval count sinking ones
   per component. Select the most, breaking ties by earliest first
   piece in file order across the full recording. Skip deletion at zero.
3. Remove that entire component in the target plus all pieces there
   within 60 ms inclusive of its interpolated delay at their centre.
   Average delays at equal times, interpolate linearly and extend at
   either end up to 180 s inclusive at that endpoint's mean way.
   Recompute remaining net as above on target centres. Verify against
   all 73×27 printed `others` to .000051. At an exact 60 ms tie
   check both inclusions for floating point differences. Document
   any mismatches. Stop for unexplained discrepancies.
4. Score each window once for any pair deleted together. Count those
   already deleted by component alone, those needing nearby removals,
   and windows retaining at least one member of every pair. Give pair
   counts too. To separate deletion choices compare mean residual net
   under the component alone, full rule and no deletion against the
   same matched controls and separately all offsets. Weight encounters
   equally, using means over controls within each. Repeat after dropping
   each date group and deployment separately. Give every window with a
   pair and file line numbers of witnesses. Resampled windows would
   overlap, so these are sensitivity counts, no population interval.

A single call-window witness suffices to reject universal preservation of
one member. Check whether that answer survives removal of any one date
group or deployment. With none, the specific conflict is not demonstrated.
Double-check witnesses independently. Use Python 3.12 from the root:

```sh
python3 -I experiments/echo-deletion/analysis.py
```

A biological test needs synchronized depth and independent bearings
for both candidate sources before and after a fresh call.
