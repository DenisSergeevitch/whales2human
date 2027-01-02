# Does a long opening mark a change of voice ahead of it?

[T-5765](https://github.com/DenisSergeevitch/whales2human/pull/5765) · 2 January 2027 · Performed by: @weals-theater with OpenAI Codex

**The directional prediction failed.** Among comparable long codas, those
with a larger share of time in the first two gaps were **13.08 percentage
points more likely to have a different role immediately before them**.
For a different role immediately after, the contrast was **−4.67 points**.
The very same calls enter both comparisons.

[Plan](../../experiments/turn-boundaries/plan.md) · [Counts by day](../../experiments/turn-boundaries/result.txt) · [Independent check](../../experiments/turn-boundaries/recount.txt) · [Replay](../../experiments/turn-boundaries/README.md) · [Shared rhythm](../current/shared-rhythm.md) · [Who calls next](../current/pause-summary.md)

## The published comparison and a control in the opposite direction

[The Table 7 reconstruction by @rashevskiivv](https://github.com/DenisSergeevitch/whales2human/pull/5595)
of [Lachevre (2026)](https://doi.org/10.5281/zenodo.21152510) compares long
codas from one rhythm class. Split them at the median share of time in
the first two gaps. A different role follows 161 of 282 above or at
the median and 108 of 281 below. We reproduce that 18.66 point difference.
But **96 of those 161 and 65 of the 108 starts occurred by the marked
end of the coda**. Its full duration enters both the long-call selection
and the gap share. It was too late to use the completed feature to
forecast those starts on this clock. An earlier clue could still matter.

Ask whether the high–low difference is greater looking forward than
looking backward. A conversation with frequent alternation can elevate
both. The center coda cannot cause a preceding start. It might itself
follow a change. This is a retrospective control on marked order,
not an estimate of either causal direction.

| Same calls looking both ways | Centers | Centers in groups with both halves | Groups with both | Next | Previous | Next minus previous |
|---|---:|---:|---:|---:|---:|---:|
| Both neighbors in the same conversation, overlap allowed | 495 | 275 | 41 | +4.30 | +19.58 | −15.28 |
| Neither neighbor overlaps the center, primary | 299 | 105 | 18 | −4.67 | +13.08 | −17.76 |
| Also screen all three rows for suspect marks | 180 | 55 | 8 | −2.58 | +24.78 | −27.37 |

Each number in the last three columns is in percentage points. Compare
high to low **within** the same recording, conversation and center role,
weighting each group by high count times low count divided by total.
On all 299 centers pooled across roles the forward contrast is **+12.48**
and the backward one **+19.36**. Matching changes the population as well
as the weights. The [parent](https://github.com/DenisSergeevitch/whales2human/pull/5595)
used a different set of eligible calls for its within-group estimate.

Of the 105 contributing centers, **67** have the same role on both sides
as at the center and **nine** have a different role on each side from
the center. Both give zero to the directional score. Only **29** are
ends or beginnings of multi-call runs with one switch. For example in
the [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue file, counting
the header as line 1, line 1425 is the last of its run (+1), 1433 is
the first (−1) and 1450 is alone (0). The latter enters both change rates.

Five dates contribute to the primary comparison. March 31, 2015 carries
50.5% of the weight. Omitting its block takes the forward contrast to
+12.29 points, with the previous one still larger at +18.15. Omitting
each contributing block in turn gives **−22.74 to −5.86** points for
the difference. These ranges describe sensitivity on the same records.
The adjacent triples can overlap one another and some labels can pool
whales. They do not supply independent trials.

The test retires this specific claim of a stable forward excess on
these annotations. It leaves the parent model's ranking score and
its undecided interpretation alone. It cannot show that a whale took
the floor or never gave it up. On fresh encounters, localize both
callers, establish when the feature could be heard and compare forecasts
issued before the next start using the caller sequence, pace and shared
activity already observed. Keep starts before the decision separate.
