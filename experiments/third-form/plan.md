# Does a break in A's habit predict a third form from B?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory annotation forecast, frozen before counting opportunities or outcomes.

Closest is [T-135](../../theories/failed/type-switch.md) on the seven development dates also here (S01 view), together with [T-1832](../../theories/failed/type-change-turn.md) and [T-1280](../../theories/failed/repeat-dose.md) on these same 14 Dominica dates: a gain specifically for a **third type after B has repeated**, beyond even a simple A switch and surviving reassignment within conversations, would distinguish disruption from imitation or ordinary switching.

[T-1443](../../theories/failed/wearer-heard-type.md), [#3192](../recheck-wearer-predecessor-form/README.md), [T-1111](../../theories/failed/coda-context.md) and [the choice guide](../../theories/current/coda-choice-summary.md) show how strong own persistence can be. [#266](https://github.com/DenisSergeevitch/whales2human/pull/266) proposed testing persistence. [#3155](../repeat-order/README.md) warns about ordering. Here B must have repeated before A's **latest** call. A's previous call need not follow B. [#3481](https://github.com/DenisSergeevitch/whales2human/pull/3481) asks about adopting novel types. Reviewed these public results, LOG, open PRs, [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062), headers, field levels and wearer groupings. No new or reserved sample.

## Which records

[DSWP, Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment), revision aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, CSV SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. Link only, separate data terms unclear. Use the inclusive on/off seconds in [T-1632](../behaviour-labels/deployments.csv) from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture), digest a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee. Use [T-3074](../../tools/coda-pairs.md) S19A pairs, digest 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b. Invalidate both lines (header 1) if both have Focal 1.0, a fixed retrospective dispute mask. Neither assignment nor quality labels are available live.

One tag per [date](../../tools/encounters.csv), by tag digits to avoid date spellings. Leave out each entire row below in turn, including connected dates via any focal IDN except 0/9999, even via unused tags. All S01, S06, additional tags and clips stay with their dates and add no observations. No setting selection on later dates.

|Group|Dates and selected sw tags|
|---|---|
|1|2014-04-16 106a|
|2|2014-04-24 114b, 2015-04-10 100b, 2016-05-12 133a, 2016-05-13 134a|
|3|2014-04-29 119b, 2015-04-01 091b, 2015-04-07 097a|
|4|2015-03-02 061b|
|5|2015-03-19 078a, 2015-03-26 085a, 2015-03-31 090b|
|6|2016-04-12 103a|
|7|2016-04-24 115b|

[Faults](../../tools/known-faults.md): avoid 091a, 078c and 133b. Use Whale numbers only inside Tag × REC × Bout, split 061b also at TsTo 15000 and 24000 (equal goes later, [#3155](../repeat-order/plan.md)). Sort by TsTo then line. No ID inference from IPI, Focal or timing. No notebook features. Remove 061b in a refit for mixed voices and [two faulty endings](../../theories/current/ending-sound.md). No calibrated sampling, travel, drift or processing bounds. Offsets zero on a single recorder. Missing surface calls, other echoes, motion and shared bout state remain rivals. No two independently sourced animals or verified reception, so score only label sequences.

## At decision time

Seconds rounded to integer microseconds (nearest, ties even) separately for TsTo and each of the first nClicks−1 gaps. End is their sum, using at most 40 gaps, missing as zero. Valid requires 2–41 clicks, all required gaps 15–600 ms inclusive, stripped guy_coda_type nonempty without NOISE (ignore case), entire interval on tag per table and no dispute. Invalid rows remain barriers.

1. For each adjacent start pair U,V in stream order, call U's role B and V's A. Require different roles, both valid, U ends strictly before V starts and their starts differ by ≤10 s. Require different types so copying is separable.
2. Q and W are the immediately previous starts of B and A respectively before U. Both valid. Q ends strictly before U starts and W strictly before V starts. Each same-role start gap ≤15 s. Q and U must share type. Q and W may overlap other voices. All four must have unique starts in the stream. Reject if any of their clicks is within 2 ms inclusive of a click in another row in the stream started by the cutoff, or if any of the four has another row within 2 s start difference with equal count and all corresponding gaps within 2 ms (possible echo, [#3192](../recheck-wearer-predecessor-form/plan.md)). Apply screens only through cutoff.
3. Issue at t = end V + 0.600 s, allowing a full maximum admitted gap for recognition. No other row can intersect [V start,t) except V (earlier end at V start counts as overlap). Marks starting at t are future. This lag is an assumption even for published types. No use of X to choose the pair. One issue at most per U, hence at most one per B return.
4. X is first B start in [t,t+10 s] in stream. No listing is unknown, split by whether a stream start at or beyond horizon exists (neither proves coverage). Separately abstain on invalid X, tied onset or X failing the same shared-click or echo tests against the whole stream. Remaining X either keeps U, copies V or takes a third type. Score third = 1 against **both** other outcomes = 0 conditional on a usable return. Also rescore dropping copies, and tabulate return disposition by switch status. Count first exclusions.

## Rival forecasts

Using earlier valid rows in this stream before V ending strictly before V starts, count shares of U and V types among all roles. For each role count transitions over consecutive original rows of that role in this prefix (before validity filtering), both valid and ended, strictly separated and starts ≤15 s apart. Habit h = (1 + repeats)/(2 + transitions). Run length ends at U or W going backwards by uninterrupted qualifying repeats including the endpoint.

- Base: both shares, both habits, log run lengths, B switched into Q from its preceding start (0 if unavailable) and separate indicator of that transition being eligible, log start intervals Q to U, W to V and U to V, durations and mean gaps of U and V, total and B starts in [V start−10,V start), B and A role-1 flags. Natural logs in seconds.
- Switch: base plus S = 1 if W differs from V in type.
- Surprise: switch plus S × h(A). A switch is more unexpected for a role prone to repeat. This tests a specific interaction, with both main effects already present. No optimized threshold.

As in [T-1832](../coda-boundary/plan.md), ridge least squares, intercept free, penalty 10 on slopes after training mean and population SD scaling (constant SD replaced by 1), predictions clipped to [0,1]. Fit all remaining scored cases unweighted, even constant outcomes, abstain without training rows. Primary gain = switch minus surprise squared error averaged within date then equally across scored dates. Also compare with base and report slopes. Break the link at evaluation only: within stream and ordered roles among scored **switches**, substitute each other case's habit in the interaction alone, average errors over replacements then cases then dates on cells with varying habit. This tests alignment conditional on switching, not a randomization p-value.

## What could this study detect?

A useful gain is .005 Brier (one unit of squared error per 200 forecasts, [choice guide](../../theories/current/coda-choice-summary.md)). To retain a lead require that gain over both rivals, positive interaction slopes in every fold, positive primary gain after each whole-group deletion with refit, and lower loss than reassignment on at least three dates with movable cases. Require at least five scored groups and third forms on three groups, otherwise mark insufficient even before guards. At most seven groups, five unanimous independent fair signs would have probability 1/32, four 1/16. Fold fits overlap and the signs need not be independent. No significance claim or assumed ability to detect an absent biological effect. This audit resolves whether a defined forecast actually buys error reduction and where a contrast exists. A miss retires only that forecast here. Unknown observation losses preclude a biological exclusion or Listener check.

Report deletion range and repeat with 061b omitted, no copies, decision_tree_coda_type replacing all types, and strict boundaries (reject any overlap of Q,U,W,V with other rows by t and X with any other, closed intervals, plus require X at least 0.6 s after t). Show actual cases by CSV line and independently reconstruct outcomes. Replay from root with Python 3.13 and NumPy 2.3.5: python3 -I experiments/third-form/score.py "$CSV". Next need continuously covered, independently assigned pairs with common and unusual switches in comparable runs.

### Post-score note, 27 December 2026

No primary switch had a different habit available among scored switches in its cell. Keep this failure. As a secondary diagnostic only, let **any** other scored return in the same stream and ordered roles donate A's habit to the interaction for a switch case, including donors where A repeated. Same frozen fits, equal weighting and variation requirement. This breaks the link with the actual prior history but may also change the distribution of habits for switches. It cannot satisfy the primary guard. Also recount whether third types actually equal W, the earlier A type, to check delayed copying. No change to labels or training.
