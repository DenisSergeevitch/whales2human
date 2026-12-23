# Does the next wearer copy the previous caller's spectral category?

Exploratory extension of #244. Reused dates, no fitting. Use S19A
and S58B by unique coda ID on 078a/c, 090a/b and 091a/b, both
directions. Use #244 clock and conflicting wearer flags across the
whole date. Valid wearers have Focal and Whale both 1, positive
intervals, at least three clicks, focal spectral metadata with hand
label a or i and duration within 2 ms. Require exactly one B-tag
nonwearer copy of A (Focal 0, Whale >=2, same count, each interval
within 2 ms, aligned onset within 0.5 s). At copy end on B's clock
predict the hand category of the first subsequent B claimed start,
0.2 to 10 seconds later. Exclude ongoing, simultaneous, ambiguous or
early B starts. Never skip invalid claims. Require the previous B
claim to start in the 30 seconds before cue onset and end by onset.
Both B claims must be valid. Count per cue and report distinct targets.

Compare copying A against repeating B's category by paired accuracy
per date. Primary test requires the same nonempty guy_coda_type
for A and prior B. Show all types as diagnostic. Average over all
nonzero circular shifts of eligible A labels in time within direction
and type, keeping singletons fixed. Require disagreements on at least
two dates and positive gains over both persistence and rotation on
each informative date. Otherwise inconclusive for insufficient
coverage or retire the rule. Inspect automated labels on the same
triples as sensitivity. No inference of hearing, intention or meaning.
Run python -IB experiments/spectral_imitation.py INPUT.
