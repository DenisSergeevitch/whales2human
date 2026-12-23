# How many five-click labels must break under small timing uncertainty?

2026-12-21 · @weals-theater with OpenAI Codex · exploratory

A classifier using only within-coda times cannot guarantee two different
labels when the same measured train could come from either example.
Test whether ≥5% of **later** five-click cases' count in disjoint
early–later conflicts can be certified for both supplied S19A fields.
The denominator sets a scale. A conflict costs *one of the two*
examples and does not locate the error on the later date.

Use [S19A](../SOURCES.md#s19a-retagged-deployment), complete positive
five-click trains with both labels. Keep the alphabetically first
tag per date to avoid shared views. Early dates through March 2015,
later dates after that. Form a bipartite edge across the split for
different labels whose possible trains intersect. Allow a free time
origin and ±5 ms per click for each example. Count a maximum disjoint
set and give a minimum cover as a certificate. Repeat at 0 and 1 ms.
Compare using the same bounds after scaling every train to a 1 s span
before perturbation. Test both labels separately. This adversarial
bound assumes no distribution of errors and no actual measurement
noise. Different labels can encode features other than time.

Require both 5 ms bounds to reach 5% before normalization even
after dropping any date. Under 100 cases on either side or fewer
than three contributing dates per side is inconclusive. Otherwise
retire a miss. No training or threshold search.

Reused recordings and inspected field names and label vocabularies. No
new encounter or biological replication. Report date influence, individual
exceptions and a separate computation. Tag and role labels alone cannot
identify a speaker or a recipient. No hearing or behavior inference.
