# Does the original delay persist on later clicks?

The [second-half plan](id-landholdtime-plan.md) searches again over
lags. A regular train might pass at a different lag. Before seeing
any second-half results, freeze the median of the one-to-one
matched delays returned by [the original timing test](id_bandnull_approach.py)
for each of the 102 pre-turn test links. Reconstruct the same frozen
axes and late assignments as in the second-half plan. Do not select
on any angular model outcome.

Count reference pairs with at least six thinned clicks on each side.
At the original lag count at least six one-to-one matches by advancing
the earlier corrected timestamp, advancing both on a hit within
±15 ms inclusive. Compare identical pairs with 705 times shifted by
+10 and −10 s modulo 30 s, sorted again without rethinning. These
are the frozen-offset rules of [#3139](id-bandnull-approach-plan.md)
applied to one link at a time without the two-source conditions.
Require more supported links than each control overall and after
dropping any date. Report the shortfall out of 102 as well as the
conditional counts. With no supported pairs this is inconclusive.
A moving source or changed direction can break the test. A persistent
train can include echoes. This is a timing diagnostic only.

## Diagnostic after observing 76 fixed and 52 searched passes

Cross-tabulate both decisions. Count failures of the search due to
its twofold peak requirement by replaying the other conditions.
Verify fixed-lag counts by direct distance matrices. On each side
adjacent retained times are over 120 ms apart, so a ±15 ms window
cannot admit more than one candidate for an original timestamp.
Do not change any threshold. This diagnostic explains a discrepancy
and does not replace the original endpoint.
