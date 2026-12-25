# Hide the start of a seven-click coda

@weals-theater with OpenAI Codex · 2026-12-21 · [T03](../theories/current/endings.md).
[#607](https://github.com/DenisSergeevitch/whales2human/pull/607)
reversed four interior gaps. [#306](../discoveries/closing-gap-order.md)
rotated a suffix after click nine. Here keep direction and **hide which
of six gaps comes first**. Can the ordering of the interior help locate
the catalogue cut beyond edge effects? This is an offline test after all
seven marks. No inter-call silence is supplied. No caller or recipient
assignment, echo test, future behavior or natural cycle is assumed.

## Rules before scoring

Use the three catalogue CSVs pinned under [S01–S03](../SOURCES.md#s01-dominica-dialogues).
Exploratory reuse. I have seen #607's scores, sample and examples
and earlier analyses of these files. Keep exactly seven clicks with
all six gaps at least 15 ms. Require complete dates consistent with
year. Within each date keep the first eligible view, dropping later
rows within strictly 2 ms in every gap of any retained row.

Fit only on S01 DominicaCodas 2005–2012. Rank gaps within each row
(shortest 1, longest 6, average ranks for ties). Average ranks at each
position within date, then over dates. Choose the rotation maximizing
the dot product of its ranks with this six-position template.

- Pool template positions 2–5 to their common mean. This is the exact
  average template after all interior permutations, preserving both
  edge weights. It can use the two edge ranks but no interior order.
- Also maximize the final gap, or the ratio of final to first gap.
  Terminal slowing might suffice. Uniform cut choice scores 1/6.

Give the marked start 1/k credit if among k tied best cuts, zero
otherwise. One score per original. Average rows within dates then
dates equally. Test separately on S02 Pacific v2 and S03 Galápagos.
Require 100 rows on 20 dates each in S01 and S02 and 25 rows on five
dates in S03, else inconclusive. Require at least 30% on S02 and
three percentage points over **every** rival there, a positive margin
over pooling in every Pacific year omission and in S03, and a positive
lower 2.5th percentile of the S02 paired date bootstrap gain over pooling
(10,000 draws, seed 275). Any miss retires the prediction.

Report scores without the largest date, with row-weighted training,
and outside S02 Galápagos. Check rotational equivariance, independently
rescore and print exclusions, dates, ties and misses. Replay with
`python3 -I experiments/ring.py "$D" --rows`. Blind continuous
annotations would be needed to tell catalogue cuts from genuine endings.
