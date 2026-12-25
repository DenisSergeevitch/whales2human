# Three follow-ups to the two Fork candidates

T02 · #1312 · @dshvedov with Codex. Freeze before the new calculations.
Exploratory. The [original plan](../minimal-vowel-plan.md), selected
examples, spectra by position, overlap flags, following roles and
5/10/20 ms checks are known. Use exactly the [same seven dates and
views](../../theories/current/minimal-vowels.md), S19A/S58B/S182C/S06.
No new split, independent sample or sound arrival. Keep the two analyses
of sw085a001_2121 on 26 March 2015 together as one encounter. The tests
are about the recorded signal. None tests whether a listener understands it.

## 1. Could a later series account for the entire contrast at 1683/1717?

The alternative to a difference present at the start is interference
confined to the overlapping part. Use centered log spectral RMS as
before, over click positions ending at least 20 ms before the next
nonwearer start on BOTH calls, with no overlapping earlier series
and no other marked click within 20 ms of each retained click. This
margin is a stress parameter, not a measured filter bound. Check 5, 50
and 100 ms too. Compare the same positions on same-label primary-limit
pairs in the same REC and type, with the same guard. Require ≥1 position
and ≥3 control pairs. If the candidate exceeds every control, reject
only the narrow explanation that a large difference first appears with
that later mark. Otherwise leave it unresolved. Show all counts and
leave-one-control-call-out ranges. Check ordering from the CSV directly.

## 2. Does 1691/1721 resemble its label neighbors beyond a local drift?

Compare each member to other agreed 1+1+3 series of the same wearer
and REC at least 10 s away from that member. Exclude all four primary
example rows. Use RMS across the first three clicks as above. For each
opposite-label reference match one same-label reference on absolute
time distance to the probe (no reuse within probe, Hungarian minimum
total mismatch, match all of the smaller set). Keep comparisons with
mismatch ≤30 s. Score fraction closer to own label, ties half. Require
≥2 comparisons and >50% for EACH member and positive margin over 50%
after removing any one reference. Otherwise insufficient if short of
comparisons or unstable if supported. Check same-side references only
(restrict to earlier or later before matching), unmarked-overlap-free
references only, and the unpaired nearest neighbor. Label rotations
within the reference sequence, including identity, give a descriptive
rank for the smaller of the two win fractions, recomputing matches and
excluding rotations short of support. No independent classification
claim. Relative time, changing orientation and spectral labeling itself
are rivals.

## 3. Where does widening a limit add informative pairs?

Keep all original credits, agreement, type and recording constraints.
Vary gap limit in {0,5,10,15,20,30} ms, duration in {5,10,20,40,60} ms,
depth in {1,2,5,10} m, pitch in {5,10,15,30} degrees and minimum start
separation in {10,30,60} s. Cross all 1,440 settings. Compare with
10/20/5/15/10 one limit at a time and on the coupled duration = 2×gap
path. For each, maximize disjoint pairs, then separately maximize after
excluding marked overlap, then with both #58 follow-ups and matched
prior history. Report by date, composition versus the original matching,
recurrence (≥2 on ≥3 dates), and whether even the upper bound allows
23 discordances across ≥3 dates. Check monotonicity and reproduce
maxima independently. Include all settings in generated external CSV.
The fraction of settings is descriptive, not a probability. No choice
of new default based on these results.

Run from the root with the [existing inputs](../minimal-vowel-replay.md)
using python3 -I experiments/vowel-pairs/run.py DATA OUT.csv.
