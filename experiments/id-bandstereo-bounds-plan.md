# Can any maximum disjoint set reverse the spectral contrast?

Exploratory T-2535 sensitivity check by @alitsvin with Codex after
[731d24475](id-bandstereo.md). [Audiobalance](id-audiobalance-plan.md)
bounded raw 2005 triple contrasts. [Audiobackground](id-audiobackground.md)
used one duration-first subset from March 2, 2015. The known six-band
pulse advantage over earlier sound could depend on that choice.
Test all maximum-cardinality selections on this same sw061b date.
No new recordings, caller, recipient, behavior or fitted predictors.

Freeze the [pair table](id-bandstereo-pairs.csv) and [original rules](id-bandstereo-plan.md).
Use the 231 matched pairs and separately all 68 pairs with at least
one direction passing both 3 dB checks. Optimize each panel separately
after screening. Within an episode every pair is an edge between
two distinct possible crop components from [pauses](id-audiopauses.md).
Allow parallel clip pairs as distinct choices. Use each component
at most once, check components do not span episodes, and maximize
the number of selected pairs. Compare with the original 28 and 11
greedy pairs. Distinguish largest size from merely unextendible.

For each episode count maximum sets by exact recursion branching on
one vertex left unused or matched along each incident edge. Among
maximum sets bound the mean pulse spectrum hit rate, earlier spectrum,
pulse level and pulse profile, plus pulse spectrum minus each of
the other three **on the same selected pairs**. Recover each direction
sum exactly by rounding score times twice its direction count to an
integer and checking float round trip. Ties count half. Retain the
original equal direction weights per pair, equal pair weights per
episode and equal episode weights overall and under every single
episode omission. Exclude empty episodes. If episodes are disjoint,
global count is the product of local counts and each bound is the
mean of corresponding local bounds. Check cardinality and both
extrema independently by binary set packing at zero MIP gap. Record
witnesses. No uniformity assumption on sets.

A guaranteed advantage over earlier sound requires the lower bound
above zero and pulse accuracy above one half globally and for every
omission on the matched panel. Apply the same checks separately
to the restricted panel and to differences from level and profile.
These are adversarial ranges. One date cannot validate transfer.
