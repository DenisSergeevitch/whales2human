# Does agreement of two hidden-unit routes improve rejection?

Local exploratory study by Codex for @alitsvin. [#1200](name-or-abstain.md)
tested rhythm and tempo agreement given unit. Local calfquota
(f68a98fe3) equalized shape and duration within labelled cells.
Known calfseason (70d11c02e) evaluated single routes. Here test
agreement of two unit routes on the same resulting name, against
a daily offer budget over all queries. The name model is shared,
so agreement is not independent confirmation. Local history only.

Keep calfseason's exact 4,116 S24G calls and 78 dates (Excel days
since 1899-12-30). Primary 2007–10, all years and 2005 separately.
Compare strictly earlier daily history against January 1 snapshots
of that history frozen through each year. Use 3–10 clicks, positive
duration and gaps at four decimals, remove all copies of day/gap
duplicates. Invalid queries abstain. No test-day label filters.
Predict type via unique nearest Euclidean centroid of daily mean
gap shares within count, earlier valid non-noise calls excluding
pooled and including unnamed. Select nearest unit using normalized
count/predicted-type histograms (including missing token) of other
valid calls that day or query alone. Earlier unit profiles average
daily histograms with type predictions frozen before each earlier
date. Do not separate mixed days.

Both selectors use the same predicted type and count, restricting
historical valid non-noise four-digit nonzero ID templates to chosen
unit. Need two candidates, unique nearest template averaging daily
gap-share means, distance strictly below half separation to closest
rival. Missing route or tie abstains. Keep nonempty identical peer
and own offers only. Compare full peer, own, and the same number K
of peer offers that day sorted by distance divided by that radius
then ascending raw gap vector. No name or noise input to selection.
No tuning or live deployment claim.

Count offers over all queries, correct / wrong named and precision
on issued four-digit queries, first raw date by name separately,
pooled 6070/6068 errors and unknown 0/59871 offers. Also report
agreement overlap, recalled correct names and all-offer precision
bounds allowing all unscored offers wrong or correct. Compare on
each schedule separately. Omit each evaluation day and each true
four-digit name after selection without refitting. Require strictly
more correct, no more wrong named or pooled offers and higher named
precision than the matched ranking through omissions. Report any
unequal post-omission budgets. Run python3 -IB
experiments/id_calfconsensus.py ../inputs
