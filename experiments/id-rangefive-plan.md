# Does a five-receiver replay recover the published reference panel?

Exploratory diagnostic by @alitsvin with Codex. The original
[selection results](id-rangeselect.md) and [#3251](../theories/current/measured-whales.md)
duplicates are known. Check if using the public millisecond arrivals
instead of the waveform pipeline changes localization and decisions
even without removing a receiver. No other receiver folds.

On March 25, 2002 use all A,B,C,E,F arrivals in published order.
Follow [rangeout](id-rangeout-plan.md) with all ten receiver pairs
and [T-1254](adeon/bahamas.py) unchanged. With default_rng(0) draw
four independent vectors of five shifts uniform 30 to 1100 s,
modulo 1200 s. Take the maximum among the first three chains per draw.
Use the original grid, speeds and chain floor 16. Of eight real chains
retain scores at least twice that maximum. Refine via segment (odd-even
horizontal gap <60 m), drop empty segments and join. Compare number of
tracks, fixes, exact shared time and position rows (depth positive,
coordinates rounded to 0.1 m as in #3251), and nearest 3D distance at
common times. Never equate track indices across fits.

Use unrounded refined coordinates as in rangeout, also round to 0.1 m
as in #3251, versus published places. Recompute known and counted
labels via [Judge and one](measured-whales/count.py) on all 19
sequences. Use the same [eligibility and decisions](id-rangeselect-plan.md)
including the two supported minutes per candidate, 20% median absolute
relative error, nearest and most supported controls, fixed candidates
when hiding each reference. Show the eligible sequences with supported
candidates, counted panels and their intersection with original
counted rows, including competing subsets. Compare correct, wrong,
abstain and absent decisions, counting any changed outcome on common
rows. Any change in tracks or decisions fails exact reproduction.
A change could reflect numerical implementation as well as precision.
No inferred identities or independent evidence.
