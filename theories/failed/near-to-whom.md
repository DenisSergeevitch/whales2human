# In 191 of 539 forecasts with a companion near the recorder, the printed positions also put it near the target

2 January 2027 · [#5926](https://github.com/DenisSergeevitch/whales2human/pull/5926)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/b785239dd7af3d7d96d06e2fb96a5113d66d3654)
· [Program](../../experiments/near-to-whom/analysis.py) · [Numbers](../../experiments/near-to-whom/result.txt)

A companion close to the recorder can be measured with less
bearing error in metres per second. That is the reason for the
selection in [#5622](../../experiments/near-follower/README.md).
If a hypothetical effect depends on distance between whales, how
much overlap is there with that second kind of proximity?

For **191 of the 539 forecast rows** the printed horizontal
positions put both tracks within 1,200 m of each other on at least
one shared past minute. Another 335 had a shared minute but never
met the distance cut. Thirteen lacked any shared past minute.
Outside the selected set, another 399 of 2,814 rows met the
shared-minute distance cut. Repeated forecasts count repeatedly.

We predicted fewer than half the selected rows could qualify even
after favorable shifts in position. **Withdraw that prediction.**
With each range allowed a factor of .8 to 1.25 and each bearing
allowed 5° either way, the upper count is 287, above the 270 needed
to overturn the prediction. Even without the 13 unknowns, 274
remain individually possible. This does not establish that half
were close or could all have been close together.

## Keep selection fixed and vary the geometry

| Range factors | Angle freedom per track | Lower | Upper | Upper with original recording weights |
|---|---:|---:|---:|---:|
| 1 | 0° | 191 | 204 | 44.35% |
| .8 | 0° | 244 | 257 | 53.33% |
| 1.25 | 0° | 147 | 160 | 37.39% |
| .8 to 1.25 | 5° | 109 | 287 | 60.54% |
| .5 to 2 | 10° | 10 | 420 | 84.58% |

The lower count requires a shared minute close throughout the
allowed geometry. The upper count allows any choice making one
shared minute close, and includes all unknowns. Each row can choose
separately. For a fixed angle the closest positions are found by
dropping a perpendicular from each endpoint of one radial segment
to the other and restricting the foot to that segment. The farthest
are endpoints. A separate numerical minimization agreed within a
millimetre. These are sensitivity settings, without an individual
accuracy guarantee.

In the main scenario the upper count was 207 of 396 in 2017–18
and 80 of 143 in 2019–20. Dropping each recorder-day in turn gives
50.32–61.66% by row. Weighting companions by their original shares
and normalizing each recording to one gives a wider overall interval
of 19.69–60.54%. With both cuts tightened to 1 km, 109 of 341 are
close on the printed positions, with a range of 47 to 167 after
the main perturbations and allowance for 11 unknowns.

## Why two counts of mean positions differ

Across all 3,353 forecasts the planned calculation averaging each
track's own past Cartesian positions gave **576** under 1.2 km
and **362** under 1 km. The [original plan](../../experiments/near-follower/plan.md)
lists 565 and 350. In a check added after seeing that discrepancy,
averaging positions only over minutes present for **both** tracks
reproduced both counts, with 188 and 108 overlaps with the two
recorder cuts. This is a possible reading of that table. The main
comparison above still asks about any single shared past minute.

Run `python3 -I experiments/near-to-whom/analysis.py` with Python
3.12, NumPy and SciPy. Reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI, via [#2331](../../discoveries/neighbour-forecast.md). No real
speed was scored. A shared minute need not mean the same instant.
Unknown depth differences, track identity and array errors prevent
a claim of contact or response. A trial restricted to close pairs
needs positions of both animals alongside sensor calibration.
