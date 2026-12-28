# Independent replay of rank transfer

@alitsvin with Codex. [Transfer plan](id-ranktransfer-plan.md) and
earlier sw090 results known. Independently reconstruct group selection
and masked medians, then apply the integer [rank replay](id_rankind.py)
without reading transfer scoring code. Any disagreement on the ordered
digest fails reproduction. No inference about callers or behaviour.

Use the [#3321 source pins and mask](paired-profiles/views.py).
Count every S19A catalogue endpoint globally and verify source labels.
Remove sw090, order partners by tag and number distinct ordered pairs
of raw (Tag,REC,Bout) strings from zero in lexicographic order. Keep
groups even if empty. Drop links with either endpoint repeated. Sort
by left start then left source line. Quarter assignment is irrelevant
to the forward rank rule.

Start from Decimal TsTo, accumulate positive finite gaps through
nClicks until the first invalid gap. Match elapsed times within 1 ms
inclusive uniquely in both directions before masking either mark
within 1 ms inclusive of any other row on the same tag. Keep finite
IPI >2.72 except 65535, convert to ticks by multiplying by 120 and
rounding half up. Require three usable ticks per side, take medians.
Within group use all complete histories ending strictly before current
starts on both sides. Require ≥9 examples and feasible one-, two- and
three-group fits each side. Cut sorted medians only between unequal
values, ≥3 per group. Minimize two-group absolute deviations from
group medians, earliest split on ties. Above midpoint means high.
Require the same rank for every fit deleting up to two training
examples, with any impossible two-group fit failing that side.

Count selection and agreement by group. Hash ordered ASCII integers
group,index,a,b,a2,b2 comma-separated with LF including final. Index
starts at zero among scored rows per group, low=0, stable=1. Publish
aggregates and digest only. The underlying recordings are shared.
