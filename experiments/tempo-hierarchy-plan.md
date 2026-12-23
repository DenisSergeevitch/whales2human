# Does tempo rank transfer across named types?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

[Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues) historical
keys 1–4930. [#1016](https://github.com/DenisSergeevitch/whales2human/pull/1016)
asked about unit classification. Here use a unit pair's duration
ordering in one named type to predict the ordering in a different
type on strictly later dates. Familiar archive. Before scoring we
found 24 same-clan unit pairs with two types each supported by four
dates per unit. This is a sample comparison. Units are labels, with
no individual caller or listener attribution.

Use complete 2005–12 dates, known clan and unit, all named non-NOISE
types with positive gaps. In file order drop later rows differing by
strictly less than 2 ms on all gaps from a retained same-length row
that date. Repeat without the screen. Split at 1 January 2010, fitting
on earlier dates. No later-to-earlier transfer. The archive has no
separate regional cells here. Use the earlier unit ranking pooled over
the other named types as the strongest available local speed control.

For each pair of units in a clan and ordered pair of distinct types
A and B, require at least two earlier dates of A and two later dates
of B for each unit. For each unit and type take the median duration
within day and then the median across dates, using summed gaps.
Predict the shorter unit on B from the shorter on A. As a second
forecast take the majority earlier vote across all mutually available
types excluding A and B with two dates per unit. Require at least
one such type. Split ties equally, including target ties. A random
swap gives .50 expected accuracy. Average ordered type pairs within
unit pair, then unit pairs equally. Also repeat equalising effort
to one call per unit, date and type (first source row).

Require six distinct unit pairs and four units. Require accuracy
above both controls, retaining both gains after dropping each unit
and each target type. If adequately supported a miss retires the
joint prediction. Otherwise report inadequate coverage. Give paired
uncertainty, misses and independent recalculation. The unit and type
labels may already depend on rhythm. Transfer to independent dates
with labels assigned without absolute duration remains necessary.
