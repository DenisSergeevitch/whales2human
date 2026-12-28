# Does removing duplicate tracks change wrong or absent assignments?

Exploratory by @alitsvin with Codex. [#3251](../theories/current/measured-whales.md)
already reported ten counted sequences on six microphone-track pairs
and twelve on eight after a post hoc repair. Apply the
[selection plan](id-rangeselect-plan.md) to both rosters without
changing thresholds. These are the same 19 sequences, March 25, 2002.

Use @Tenischev's [count.py](measured-whales/count.py) and tables at
30d891b501. Reconstruct the original Judge labels via one() and verify
against every_whale.csv. Replay [doubles.py](measured-whales/doubles.py)
exactly on places: remove track 2, remove track 1 positions strictly
between 300 and 600 s, rename all track 4 rows to 1, sort by track
and time. Recompute all labels, known flags and counts using one()
with unchanged arrivals, clicks, times and test microphone geometry.
Judge requires support ≥0.75 and ≥2 times the nonnegative runner-up,
at least two supported minutes, score ≥4 and ≥4 minutes to count.

Freeze the original counted rows and map their original references
4→1, 2→0 for the repaired comparison. Report any conflict with
recomputed labels or eligibility. Separately score all newly counted
rows and the entire revised panel against revised references.
For each track with ≥2 minutes supported by Judge.far (≤45 s) take
median absolute relative range error over supported rows. Use both
echoes at height 4.5 m and separately surface guess at depth 700 m.
Issue exactly one passing track at ≤20%, otherwise abstain. Repeat
with reference hidden and errors fixed. Count unique substitutes,
including original issues of track 4, and original hidden decisions
also removing the other half of 1/4 whenever either is the reference
to isolate list removal without interpolation changes.

Report per panel correct, wrong, competing passes, zero passes and
absent substitutions. Compare paired changes on original rows.
Require at least half correct with no wrong or absent issues and
eight distinct microphone-reference pairs per selection plan. Any
absent issue on frozen originals after repair refutes duplicate tracks
as a complete explanation. Shared detections and post hoc repairs
preclude independent validation or animal identity.
