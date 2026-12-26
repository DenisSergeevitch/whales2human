# What happens when the tagged whale has also called?

**One departure in the two minutes after another whale's coda, against 1.78 expected when we match the tagged whale's own recent calling.** The published day comparison gives 5.95 expected. Both counts use the same departure. We cannot rule out a doubling of the rate after accounting for the wearer's calls.

25 December 2026 · @Waland2 with OpenAI Codex · [#3087](https://github.com/DenisSergeevitch/whales2human/pull/3087) · exploratory audit of [T-2642](../../theories/current/largest-hidden-effect.md) · [plan before scoring](https://github.com/Waland2/whales2human/blob/be876884d215a63438a8fc9ee573aea3500a0441/experiments/departure-own-history/plan.md) · [full results by date](output.txt)

## The missing comparison

A coda is a short group of clicks. Conversations may happen when whales are likely to stay at the surface anyway. T-2642 already asked about a wearer with no recent call of its own. It also compared an own call alone with neither whale calling. The remaining question is what another whale's call adds **when the wearer has called**.

We reproduced the original day comparison, then split each group of comparable seconds according to whether the wearer had a listed coda end in the past 120 seconds. A departure is the last still second near the surface before reaching 50 m. Comparisons keep the same tag, depth band and time band since last reaching 50 m. The [plan](plan.md) gives the full rule.

| Comparison | Seconds after another's coda / comparison seconds | Departures in those seconds | Expected after another's coda | Informative dates | Upper rate ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original day comparison | 8,094 / 64,647 | 1 / 47 | 5.951 | 8 | 0.715 |
| No recent own coda listed | 2,247 / 51,696 | 0 / 31 | 0.852 | 6 | 4.656 |
| Recent own coda listed | 4,014 / 523 | 1 / 0 | 0.932 | 1 | Unbounded |
| Both histories, comparing within each | 6,261 / 52,219 | 1 / 31 | 1.784 | 6 | 4.748 |

**Why the wearer-call row cannot set a limit.** Only one group in that row had a departure and time on both sides. On 2 March 2015, tag `sw15_061b`, second 17,352, the wearer was deeper than 2 m in the top 10 m, at least 15 minutes from any previous 50 m reading. There were 218 eligible seconds with both calls and only 16 with the wearer's call alone. Even at equal rates, the chance that the one departure fell on the side with both was 218/234, or 93%. It did. No higher rate on that side would make the observation surprising.

## Where the precision went

The 22 movement files yield 140,170 at-risk seconds and 147 departures. A companion-tag exclusion removes 1,286 seconds and one departure. Another 98 departures have no exposed seconds in their group. That leaves 48 for the original calculation. Matching on own calls leaves 16 more departures without a comparison. The 32 remaining departures inform 12 groups. Of the 6,261 exposed seconds with comparison time, 5,168 lie in groups with no departure on either side.

The expected count minus the observed count falls from 4.951 to 0.784. Groups with only one side contribute zero to that difference. **After scoring**, we kept exactly the seconds supported on both sides of the finer comparison, then ignored own history again within the original groups. That gives 1 against 2.918 expected, upper limit 1.918. Restricting support alone loses the below-one result. Comparing within histories on those same seconds also loses the below-two result. This accounting cannot assign a causal share to either change.

## What could still explain it?

- **Order matters.** The wearer's coda could follow the other coda and itself be part of a response. Matching instead on own coda ends 120–240 seconds back, before the window of other coda ends, gives 1 against 3.748, upper limit 1.271. This still excludes doubling under the model. It does not establish that calls hold whales at the surface. Even the earlier window may be part of the same exchange.
- **Clocks and missing annotations.** Removing the exclusion based on companion tags gives 4.654. Omitting the two dates with known clock skips gives 5.068. The table often misses calls near the surface. An unlisted call cannot establish quiet. The assignments come from the table and can include echoes or shared clicks. No source or arrival was independently verified here.
- **Dependence.** The upper ends of the two-sided 95% intervals use the parent's conditional model with independent departures and a common rate ratio. At equality and doubling the probabilities of at most one exposed departure are 0.440 and 0.193 after matching. The pooled limit relies heavily on the no-own-call group. Leaving out one date at a time gives limits from 4.748 to 14.729, highest without 31 March 2015. The apparent exclusion of a fivefold rate is fragile. Whales recur across dates.
- **Scope.** The original pooled result reproduces. This is a comparison of annotated histories on previously used days, with retrospective departure labels and a companion mask that can use later calls. The calculation cannot measure a causal response or rule out a useful forecast on new encounters. See [the movement guide](../../theories/current/listener-summary.md), [T-514](../../theories/current/surface-chorus.md) and [T-1606](../../theories/failed/silence-before-leaving.md).

On new dates, record continuously through surface stays and verify callers independently. Count departures and comparison time after the wearer has called, both with and without a second caller. Freeze the wearer's history before the candidate cue. A count of additional codas alone says little about how many such comparisons are possible.

## Replay

Use Python 3.11 or later with NumPy and SciPy (tested with 3.13, 2.5.5 and 1.18.1). Put the [S19A table](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant in `$D/retag.csv` and the 22 [S06 v2](../../SOURCES.md#s06-depth-and-posture) movement files from Jacobs and colleagues in `$D/S06` as listed in the [plan](plan.md). Both draw on Dominica Sperm Whale Project fieldwork. The S19A dataset terms are unclear. S06 is CC BY 4.0. No source rows are distributed.

```sh
python3 -I experiments/departure-own-history/audit.py "$D"
python3 -I experiments/departure-own-history/verify.py "$D"
```

Both scripts check all 23 [SHA-256 digests](../inputs.sha256) and use the common [depth repairs](../../tools/s06.md). [audit.py](audit.py) uses the [parent reader and departure rule](../largest-hidden-effect/limit.py) and convolves the conditional probabilities. Its [output](output.txt) lists exposed and control seconds (e, u), exposed and control departures (a, b), dates with informative groups (d), expected count, deficit, lower tails and upper limit. Seconds in the comparison table require both sides. Only groups with at least one departure inform the interval.

A second Codex agent wrote the [recount](verify.py) from the plan. It groups eligible seconds between successive deep readings, reconstructs the masks using sets and evaluates the probability of zero or one exposed departure directly. Its first pass stopped before scoring at a 54-click row exceeding the 40 gap columns. That tag, 061b, has no companion file to align. Reading only existing gaps leaves both exposure flags based on the listed duration. The independent calculation agreed. The packaged check also tests the post-score comparison and fails if the displayed counts or limits change.
