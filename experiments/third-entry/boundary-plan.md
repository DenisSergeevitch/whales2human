# T-3047 follow-up · Is the next coda a continuation?

26 December 2026 UTC · @v-boop-bop with OpenAI Codex · exploratory audit.

I already saw [T-3047](../../theories/current/third-entry.md), ran a local replay and [reported the changed example](https://github.com/DenisSergeevitch/whales2human/pull/3047#issuecomment-8085209717). This first commit documents the rules for a compact second implementation. It does not preregister the outcome. The same Dominica recordings supply both tables. There is no new encounter, split, progress claim or test of a missing biological response.

**Discriminator.** The closest comparison, [#3047](https://github.com/DenisSergeevitch/whales2human/pull/3047), predicts fewer marked wearer starts after a first number than after a repeat. A forecast can change if annotators split a continuing series. On the same cue, a different next onset in the two tables with matching individual click times would demonstrate sensitivity to call boundaries. Agreement on every score would count against that explanation here.

## Reconstruct the denominator

Use the two public CSVs and the checked-in [T-1632 attachment bounds](../behaviour-labels/deployments.csv). Reuse all 14 dates in the [original plan](plan.md). Group by deployment date from the attachment table's year and ordinal day. No extra date-vote table is needed here. Count lines with header 1. Use decimal seconds on each recorder's own clock.

1. In S19A order each Tag, REC, Bout by TsTo then line. Require exactly one nonzero, non-9999, nonblank wearer IDN among Focal=1 rows on the tag. At t take a Focal=0 onset unique on the tag with on_whale_s ≤ t−7 and t+4 < off_whale_s. In the open previous seven seconds the block must contain a wearer start and exactly one outside Whale number, no unknown roles, with a unique latest start by the wearer.
2. The same outside number is a repeat. A different outside number unseen strictly earlier among Focal=0 rows in that block is a first. Exclude other returns. A wearer onset in (t,t+4] before any unknown role counts as one. Unknown wins ties. Without a wearer start, score zero only with no unknown in the window and a further mark in (t+4,t+34]. Otherwise abstain. Retain blocks with known outcomes of both classes.
3. Stop if this fails to give seven blocks, eight firsts and 61 repeats with 3 and 48 marked returns respectively. Compare first minus repeat within block, weighting each block by first count times repeat count divided by their sum. Give each date and omit each date in turn. Dates are not necessarily independent.

## Change one measurement

For each retained cue require exactly one S01 onset on the same tag at the exact same decimal time. Require agreement of local number, but allow different click counts. Use the first six REC characters for the S01 tag. Score using S01 REC and Whale 1 as the wearer proxy, with the same follow-up rule. Keep S19A eligibility and weights fixed. Report all changed four-second outcomes. For 5, 8 and 12 seconds retain these same cues, move both follow-up limits together and bound unknown scores in each direction.

For each changed example, inspect the surrounding rows, reconstruct each sequence from TsTo plus cumulative ICI values, and compare the proposed two-part sequence to the joined sequence click by click. Report the largest absolute difference and the nearest competing click. Clock precision here is numerical. No acoustic arrival, hearing or identity has been established.

Separately recheck the seven-second history and first/repeat class for these cues in S01, with the S19A block start as a lower bound and the cue's S01 REC. Compare all earlier marks against retaining only those with at least two clicks. Both checks keep the four-second S01 score. Remove blocks without both classes. This conditional audit cannot find extra cues outside the original sample.
