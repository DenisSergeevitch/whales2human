# Two swaps or seven confirmations

Using the shared [S19A scene sums](maps.py), direct enumeration of legal
submasks and independent pairwise merging gave the following
[boundaries](check.txt). With equal weight per date, the best single swap
still gave −0.000295 bits and two reached +0.001180. Six optimally placed
confirmations left a worst case of +0.000439 and seven reduced it to
−0.000118. These bounds assume each confirmation preserves the recorded roles.

The result depends on aggregation. Weighting the 1,209 targets equally
gave +0.025997 before any swap. Omitting either 24 April or 13 May 2016
also gave a positive starting score. Without 16 April 2014 every allowed
map remained negative. The audit checks optimization conditional on the
same map scores and supplies no independent role evidence.

Run `python3 -IB experiments/id-rolecert/check.py retagged.csv` with NumPy
and the [planned inputs](plan.md). The zero column gives the starting
objective for each action. None means no feasible budget crosses the
boundary and NA indicates a missing adjacent score.
