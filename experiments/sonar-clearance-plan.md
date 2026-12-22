# Does the other whale make vertical space after a shared sonar train?

@SergeyRolich with Codex · T01 exploratory · 2026-12-22.
If a whale avoids a companion's hunting layer, the wearer whose
click list breaks rhythm at the start of a shared run may move away
from the depth of the one whose rhythm continues. Common dive
phase, spreading before arrival or an unrelated third whale could
explain it. Saw #401, #505, #1284, #1338 (50 stretches, about 30
first-edge calls), #1370 warning and #1367. No clearance scores.

No unused pair found with verified caller, direct waves and
synchronized movement. Use one previously examined deployment,
Norway sw19_241a/b starting 2019-08-29 through next UTC day, all
S429C and S160W views together. No fitting, reserve, uncertain
dates or independence across dives. Use #505 hashes, minute
depths and origin 30765.4 UTC seconds for a (08:32:45.4),
plus 4230 s for b. Use #1338 shared stretches and first edge ONLY.
Attribute to A when its preceding gap differs from the median of
the next three by <.1 absolute log units, B's by >.2. Abstain on
other patterns, direct paths and actual identity.

For ≥12 shared marks, use the first common forecast time defined
by the first B minute-start depth at least 10 s after the later
12th mark on the pressure clock. Check that links and votes exist
on truncated lists. At that time use latest depths on each tag
and their readings 60 s earlier. Keep first eligible issue per
minute across directions before scoring. Require four consecutive
minute readings on each through issue and B depth 60 s later.
Use all phases, flag exposure sensitivity. Predict B depth 60 s
ahead as current plus half the last minute's change. Move prediction
10 m farther from A's current depth (ties unchanged). Floor both
predictions at zero. Compare absolute errors vs history, holding
depth, moving toward A, shifting separation signs one issue ahead
cyclically within B, and swapping caller assignments. Test the
same rule for the minute ending at the last B reading strictly
before the first shared mark, using histories then.

Require ≥12 retained issues, both directions, ≥4 blocks split at
gaps >600 s or inconclusive. Retire unless saving ≥2 m per case
over history, beating holding, opposite and shifted predictions,
exceeding pretest and swapped savings and positive on every block
deletion. Check ±1 s origins, wrong arrival order on the pressure
clock and sensitivity to #1338 offset and drift, shared-run decoys,
baseline-only minutes and all misses. Recompute scores independently.
Next require calibrated on-animal source evidence on new pairs.
Run python3 -I experiments/sonar_clearance.py D D/clear.csv

## Grid detail before scores

#505 shows distinct minute phases (51.2 and 16.2 seconds).
Use the latest A sample at or before B's sample, including for
the pretest. Deduplicate by UTC minute bin. When reversing roles
recompute issue on the new recipient grid. Use the 12th time on
each tag separately and take the later plus 10 s as the lower
bound. Test the first 12 links using only data through issue.

## Challenge after primary score

26 forecasts gave 42.03666 → 36.88876 m. All planned primary
comparisons passed. 22 recipients were shallower on the staggered
grids. Many were already ascending fast, so carrying only half
their velocity may create headroom for any upward correction.
Keep the first result. Recompute all 26 from source locators.
Check full last-minute velocity, always 10 m up, and 10 m along
the previous movement instead of away. Repeat away on full speed.
Compare swapped forecasts also on common stretches. Recount every
cyclic rotation within each recipient, including the identity.

For each issue seek a substitute minute for the same B within
±60 minutes excluding ±2 minutes around every retained issue.
Match sign of previous B change, sign of B minus latest A depth
and baseline mask. Minimize absolute B depth difference / 100 m
plus absolute previous B change difference / 20 m plus absolute
A depth difference / 200 m. Break ties by time separation then
earlier minute. Allow reuse and report it. Repeat at these times
with no assumption of silence. Report the competing motion-only
forecast even if it eliminates the apparent effect. Use a new
date to decide any stronger claim.

The pressure table for 241b ends before its click list. The first
swapped control included four late stretches after the last 241b
pressure minute. Enforce freshness (<60 s) for A on both grids
and preserve the stale control as superseded.
