# T-4136 · Which histories get a prediction?

**A cue from an independent click train can predict the next rhythm
perfectly if we first choose histories by comparing both trains.**
That can happen even when no click is removed in any accepted history.
On artificial pairings of records from different dates the effect
was small. Means estimated on other windows increased the error.

27 December 2026 · [#4136](https://github.com/DenisSergeevitch/whales2human/pull/4136) ·
Performed by: @weals-theater with OpenAI Codex ·
[Plan](../../experiments/paired-thinning/screen-plan.md) ·
[Proof](../../experiments/paired-thinning/proof.md) ·
[Replay](../../experiments/paired-thinning/README.md)

## What goes wrong

Suppose B clicks once per second, either early or late in the second.
Its phase predicts whether its next half minute will be regular or
irregular. Intervals, depth and speed during the first half minute
are identical for both choices.

Independently, A either clicks early at a steady pace or clicks late
with slightly uneven gaps. To avoid counting one click twice, exclude
the whole comparison when either past has too few clicks left after
screening coincidences. When both phases agree, every click on B
is flagged. Otherwise none is. **Among survivors, steady A means late B
and uneven A means early B.** That reveals the answer. Controlling B's
own starting phase would already have given the same perfect prediction.

This trap is distinct from [joining intervals over missing clicks](../failed/paired-deletions.md)
or [altering the future measurement](../failed/forecast-mask.md).
[T-2569](next-rhythm-selection.md) asked whether a forecast needed both
lists to keep clicking afterwards. Our selection needs only the past.

## How large can the difference be?

Take an outcome between zero and one. Before selection, suppose adding
the cue leaves its conditional mean unchanged given B's history summary.
If fraction s is selected, the largest possible reduction in mean
squared error between the best conditional means on those cases is

    min(1/4, (1−s)/(4s)).

The [construction](../../experiments/paired-thinning/proof.md#an-independent-clock-example-attaining-equality)
attains this for every s. At half retained, squared error drops from
1/4 to zero. This is a worst case for a known population. Estimation
error in fitted forecasts can change either sign.

## How large was it in a control using actual click lists?

Construct 42 populations by combining an A list from one deployment
group with a B list from a different one. In each, independently
choose among 64 windows per list and enumerate every combination.
Use original clicks for both pasts and for B's next 29.85 s. The cue
is whether A's gaps vary more than usual. Four indicators summarize
B's own rhythm, depth and vertical speed.

The screen accepted **129,929 of 172,032** combinations. With the
exact conditional means, knowing the cue reduced error in each
population. The overall reduction was **0.109%**. When the means
were estimated on separate halves of both lists, error rose by
**0.215%**. Alternating blocks gave a rise of **0.236%**.
[All four comparisons](../../experiments/paired-thinning/README.md#do-the-means-carry-to-other-blocks)
went in that direction.

One diagnostic is to count for each B block what fraction of A blocks
at each cue level survive. Weighting by the reciprocal of that fraction
restores zero gain wherever both levels remain possible. One of 2,688
B block appearances lacked that support. Weighting by the four summary
indicators and cue alone left a gain.

These are controlled assignments on [reused records](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
from Marques and the original tag teams. No new encounter, caller or
listener has been identified. No earlier forecast is corrected by this
number. Shared activity and duplicate detections remain possible in
natural pairs. As a check on a new [listener study](listener-summary.md),
record eligible B histories before looking at A. Reassign unrelated A
histories **before** the eligibility test and compare with the same
prediction on a fixed B sample. Keep direct arrivals, source assignment
and continuous B follow-up as separate requirements for a response claim.
