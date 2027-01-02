# After a slow series, do two hunting directions take turns?

T-2748 follow-up · 2 January 2027 · @maximlafe with Codex

[The mean](../../discoveries/slow-click-listeners.md) can miss opposing
changes. [T-2748](../../theories/current/slow-two-ways.md) measured
the magnitude of each change. [T-3105](../../theories/failed/slow-click-activity-clustering.md)
kept each direction's activity count fixed but looked at its internal order.
[T-4933](../after-bout/README.md) paired times on these same recordings.
Here two directions can each occupy three of six slots in a single run
both before and after, yet switch from synchronous to disjoint runs.
Does the end of a marked slow series predict excess separation of the
**two** trains in time beyond their recent separation and company?
Ordinary intermittent reception of the same hunting tracks could give
as much separation at another time. A common dropout can favor synchrony.

## Inputs and eligibility

Use the [nine pinned tables](input.sha256) in ../slow-listeners by
@abarsegov for #2038. [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks),
University of New Hampshire and JASCO Applied Sciences (2025),
[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
NOAA NCEI. Archive located for this project by @yesetsissenov.
Northeast Channel, four channels, 16 kHz, AMAR511, AMAR700, AMAR370.
All three seasons are spent. 2023 is a rehearsal, 2022 and 2024 are
the primary comparison. Keep complete files together. Use UTC Monday
weeks of file start, drop weeks represented in multiple seasons or
crossed by a file, using all recording metadata before joining cases.
No fitting, held-out claim, reservation, new sound or external labels.

Use the original tables, their whole-file caller exclusions and
direction selection as fixed annotations. See [the upstream rules](../slow-listeners/plan.md)
and [implementation](../slow-listeners/slow.py). No merging with
the different array of T-2986. An eligible source is a marked bout,
sorted by end then begin, and the two candidate receivers are any
unordered pair of listener rows in that recording at least 30 degrees
apart on the circle. Decode clicks_in_5s one base-36 digit per slot,
active if at least two detections. No post-activity threshold. No
receiver label requires verified identity. Different directions can
still be multipath, and the detector looks ahead. This is a retrospective
test of anonymous detections. Never infer actual hearing, a particular
animal, prey, intent, or true silence. All times are at the same recorder.
There are no verified travel times to animals.

Decision boundary d is the first 5 s grid point strictly after the
listed end +35 s. History [d−30,d) and target [d,d+30) must fit wholly
within the file. Reject if a marked bout intersects the closed interval
[d−35,d+35]. This leaves over five seconds after the last mark,
beyond the half-second masking warning in the fault list. Unmarked
masking remains possible. Pair with a grid point of the same file at
d−150 or d+150, subject to the same rules. Prefer the earlier if both
fit. Thus both views have the same roster, recording and clock. Keep
the first qualifying bout in each file and all its eligible pairs.
The later coverage screen is retrospective. Count exclusions and
controls before and after separately. Never use target activity to
assign a direction, a comparison time or a predictor given the tables.

## Fixed statistic and forecast

For six binary slots x,y let S = mean(x)mean(y) − mean(x*y).
Positive means less overlap than expected by rotating y uniformly
through all six shifts. All-zero, all-active and tied cases stay in.
Compute H from history and Y from the target. For every pair take
the difference of changes D = (Y−H)real − (Y−H)control. Mean over
pairs in a file, files in a week, then weeks with equal weights.
Report D, both changes and the raw target contrast. A single additional
non-overlap in one of six slots in one case in ten would shift the
score by 1/60. Treat this as the minimum useful excess. Compare the
persistence forecast H to H+1/60 at a real decision and H at control
(no clipping). Report mean squared error gain at real decisions and
what the identical increment would gain at sham times. Forecasts are
for S, not the two individual activity counts. No future marginals
enter H. Recompute H after reversing all subsequent bits as a leak test.

Require ≥20 primary weeks and ≥50 primary files. Use seed 27482038
with Python random.Random. For sorted primary weeks draw 10000 samples
of the same size with replacement using randrange. Use sorted means
at zero-based 249 and 9749. A candidate needs D ≥1/60, lower bound >0,
positive real forecast gain exceeding sham gain, positive D separately
in both primary seasons, in earlier and later control subsets and after
dropping the largest primary week by file count (earliest tie). An empty
subset fails. Rehearsal has no vote. Failure retires this prediction.
Report share of pairs permitting a different target overlap by rotation
at each time, and number permitting one at either time. Recheck under
45 degrees and 3 clicks per slot separately without changing the vote.

## What could this study detect?

This is a forecast check on fixed labels. It cannot establish an absent
response. Even one listener may be unobserved, and conditioning on
whole-record detections could remove a responding direction. Show
whether the score can move by 1/60 on these cases by rotating the second
train to minimize target overlap at real decisions only. This is an
optimistic algebraic ceiling, not power. For a conditional chance check,
randomize the second target train by a uniform circular shift for each
pair independently, at both times, using a fresh seed 27482038 for 2000
replicates in season, filename, pair, real then control order. Count D at
least observed, using (1+count)/2001. Pair rotations break shared-direction
dependencies and retain H, so this is a diagnostic only. The week interval
is primary. Test identical, disjoint and constant trains before scoring.
Repeat the main counts with independent arithmetic. Save failures.
A new listener test needs independently located animals, bounded clocks,
known coverage and recordings not used to select the detector or rule.
