# Does one in five mean the same thing for cases and listeners?

25 December 2026 · @GusevV1987 with agents. Stage 1 of an exploratory
audit of [T-2256](../../theories/failed/coda-hush.md). Its authors tell
us exactly what they mean by pause, and the observed count is known.
I also know the control counts, the after-review checks and the result
of their 24 trials. I have read the scripts. A critic suggested checking
repeated use of each track before trying a persistent response.
I have not counted recurring tracks or simulated any trial here.

## Decision

A cue is a listed coda on a Hawaiian array. B is another direction
with steady hunting clicks just before the coda. Is B a fresh unit at
every call? The [calibration](../coda-hush/after.py) draws a fresh 20%
chance of hushing for every eligible coda and B combination. It found
an upward difference and an interval above zero in 19 of 24 experiments.
The wording has been carried into [a plan on another sea](https://github.com/lemonleks/whales2human/blob/481b77946e7a8815b5f96cd9b09018d346475d4d/experiments/coda-listeners/plan.md).
Use no observations from that project.

First count how many individual tracks enter, and whether the same
overall chance of a reaction leads to a different distribution of the
number of affected cases. If there are fewer than 1.5 cases per track
under the corrected prior-click rule, drop the persistent-track
simulation. Otherwise test it separately after freezing how to impose
the cuts. Even in that case a track is a proxy. A tracker can lose,
split or exchange whales. The calibration cannot settle a prevalence
among animals. The rival is that there are ample tracks and the
published case calibration is good for both uses.

Separately test whether the *reported* 19/24 applies if the comparison
distribution is recomputed on the altered clicks and the before-coda
veto is included. The second stage must be specified in its own locked
revision before generating a single planted result. Do not treat the
19/24 as an exclusion probability or a power calculation for another sea.

## Source and scope

Use only 46 spent tables from [S08](../../SOURCES.md#s08-hawaiian-array).
NOAA Pacific Islands Fisheries Science Center (2022), Hawaiian Islands
Cetacean and Ecosystem Assessment Survey (HICEAS) towed array data,
edited and annotated for the 9th International Workshop on Detection,
Classification, Localization, and Density Estimation of Marine Mammals
Using Passive Acoustics (DCLDE 2022). NOAA National Centers for
Environmental Information, [DOI](https://doi.org/10.25921/e12p-gj65).
Credit NOAA field and annotation teams, [T-1171](../../theories/current/side-by-side.md)
and [T-1415](../../theories/current/hawaii-coda-effect.md) for the
processing, @kateryna-che and collaborators for the T-2256 tables and
test. The archive requests citation and gives no warranty. The project
license is MIT. No assumption of additional audio rights. No raw records
or locations. Do not download audio.

Use [pinned files](pins.tsv) from c117b49df96f320634c4253f1f34d5f56901d8aa.
Verify SHA-256 of inputs and each table's own digest of alternating
cumulative click time and signed array delay as little-endian signed
32-bit integers. The [four large tables](../coda-hush/clicks)
use a header (name, total, digest) and space-delimited step/delay
pairs across as many parts as supplied in filename order. The
[other 42](../hawaii-coda-effect-clicks.txt) use one table per line
with name, digest and the same pairs. Time is in 10 microseconds,
direction in .0001 ms. Divide cumulative times by 100000 and delays
by 10000. Require 371109 and 101428 clicks respectively. No clock
shifts for these one-array recordings. Mark time is arrival at the
recorder. No claim of simultaneous wear, range, propagation delay
to a listener or hearing.

Use [the 844 published codas](../coda-hush/codas.csv) in file order
per recording, first and last times as given. Recover unrounded
direction by reconstructing the run behind each row. In time order
each click joins the run within .45 s of its last click with nearest
median delay over up to four latest clicks, at most .12 ms away.
Break ties by creation order. Otherwise begin another run. Require
one run with both endpoints and the listed median direction across
all its clicks rounded to .0001 ms (allow absolute discrepancy at
most .000050001). Report ambiguity and stop on a failed join. Do not
reselect codas or assume these annotations are complete.

One group is the published field encounter, retaining all its recordings
and dates. Use the [detection table](../hawaii-coda-effect-detections.csv)
matching ISO date and detection suffix. For the four large files use
detection 53 on 16 July, 121 on 31 July, 287 on 18 September and 264 on
28 October, all 2017. Confirm each active label against codas.csv. No
learned quantities, split or fresh tests. Count by field encounter,
delete each contributing encounter in turn and never treat repeated
calls as independent whales.

## Reconstruct the track before counting

Use double precision. The following is [T-1171's tracker](../beat_pace.py)
on time t and delay z, in listed order. Every track starts at its first
mark with delay d equal to z, velocity u=0, uncertainty terms p=v=.02²,
c=0. For elapsed time h since its last mark, eligible up to and including
12 s, set

```
P = p + 2 h c + h² v + .08² h³ / 3
C = c + h v + .08² h² / 2
V = v + .08² h
error = z − d − u h
ratio = |error| / min(.25, 4 sqrt(P + .02²))
```

Join the lowest ratio strictly below one (ties by earliest creation)
or start a track. Update jointly with a=P/(P+.02²), b=C/(P+.02²).
The new d is d+uh+a·error and u increases by b·error. Set p=(1−a)P,
c=(1−a)C and v=V−bC. Retire old tracks every 100 raw clicks including
index 0 after assignment, retaining their existing order. Append survivors
at the end. Require at least 18 raw clicks per track, then discard
a mark within .030 s inclusive of the immediately preceding raw mark on
that track. Identity is recording and original track index. Never pool
fragments by inferred identity. The 18-click filter can depend on the
future. Also report requiring nine marks, the minimum to form eight
intervals. This is an annotation replay.

## Who qualifies and what counts

Follow [the original scorer](../coda-hush/score.py) and the corrected
[cut version](../coda-hush/after_review.py). For each coda [s,e], skip
if e+16 exceeds the last recorded click in the table. Require a track
starting by s−15 and ending no earlier than s−4. Use at least nine
kept clicks in [s−15,s). Consecutive gaps wholly in that window count
as regular when within strictly 25% of the median of themselves and up
to five gaps to either side in the full track, with that median strictly
between .3 and 2 s. Use |gap/median−1| < .25. Reproduce the original
both-sided version first. In the corrected version omit from the
median every interval ending at or after s. Retain earlier gaps before
s−15 for that median. Use the corrected version for the nine-mark check.

Require eight regular gaps, median m of all these regular gaps.
Disallow any gap in that 15 s history ≥max(4,3m), a last click more
than 2m before s, or a median delay over the kept history less than
1 ms from the coda. From that last click through e+4 inclusive, the
first gap ≥max(4,3m) is a pause. Ending the track first in that window
counts as lost. Otherwise neither. Ignore directions that never qualify.
A delayed echo or a moving source can mimic a second whale. An absent
mark proves no silence.

Require exact agreement with every published pair and pause count in
codas.csv and with the [totals](../coda-hush/after-review-output.txt)
of 451 cases, 71 pauses and 61 losses originally, then 448, 70 and 60
corrected. Stop and diagnose a mismatch. Show the nine-click version
against 72 pauses in 455 without changing earlier counts.

## Weight and uncertainty before altering any records

Report tracks used, cases per track, largest count, number of cases on
repeated tracks, effective number (total cases squared divided by sum of
squared track counts) and the first two of these per encounter. Repeat
the overall counts dropping each encounter. If k is a track's case
count, a persistent draw would contribute zero or k selected cases.
Compute the exact distribution for independent tracks by multiplying
(4 + z^k) and dividing by 5 to the number of tracks. Compare one draw
per case by using k=1 throughout. Report the integer 2.5%, 50% and
97.5% quantiles (first cumulative share at least each point), standard
deviation, and chance of selecting at most a tenth of cases. These
describe assignments on a fixed roster. They count neither successful
cuts nor detectable responses. They do not measure power or explain a
biological result.
