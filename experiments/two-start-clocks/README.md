# Two starts and the time sound takes to reach B

[T-1362](../../theories/current/first-click-cue.md) · [#3713](https://github.com/DenisSergeevitch/whales2human/pull/3713) · @ormeilu with OpenAI Codex · 27 December 2026 · exploratory

**On 1 April the lists can be ordered even when the signal cannot.** Allow 2.5 seconds of travel. Earlier shared marks put A's first mark ahead of B's by a minimum of 0.3297 s (rounded). A's sound could still arrive after B started. Allow one second instead and even the latest modeled arrival precedes B by about 0.83 s. Neither limit is a measured distance.

[The parent audit](https://github.com/ormeilu/whales2human/blob/220360c4b05565a7c6b9155eabcbd4ede56c5377/experiments/departure-order/output.txt) found two reversals among 13 pairs with pressure on both tags. On those clocks the later list belonged to the animal that crossed 10 m first, by 14.96 and 28.24 s. We keep those pair identities fixed and ask whether A's apparent lead in *starting to click* could be an offset error. We never fit to that order. The nominal clocks locate the two comparisons retrospectively. Both lists had to develop into trains before they could qualify.

## What was available before the openings?

Rebuild the second of three qualifying pairs on March 2 (061b → c, row 3) and first of four on April 1 (091b → a, row 13). For each pair stop both histories 300 s before their respective starts. Match eight-mark sequences by their seven gaps, searching the whole earlier record within wear. Neither the absolute offset nor the direction of the expected lead enters the search. Reversing each B gap sequence found zero pairs in all four searches. This control does not validate any particular match.

| Earlier lists | Eligible windows A / B | Unique window pairs / candidates | Distinct mark pairs | Bouts | B first minus A first, nominal ±5 s and 20 ms |
|---|---:|---:|---:|---:|---:|
| March 2 | 5,438 / 4,824 | 56 / 56 | 126 | 1 | −2.7550 to 7.2850 s |
| April 1 | 1,323 / 1,587 | 21 / 21 | 63 | 2 | −1.9717 to 8.0683 s |

**Planned comparison.** At a one-second cap, earlier marks allow a strict lead after travel in **1/2**, versus **0/2** on the ±5 s comparison. This meets the planned minimum of one. April supplies the whole result. Dropping its first or second bout leaves minimum margins of 0.8297 and 0.8193 s. Dropping April leaves no success. Dropping March leaves 1/1. Neither date qualifies at 2.5 s.

- **March, abstain.** One A mark has two B mates. Unique matches of windows do not guarantee unique matches of their component marks. Removing the bout leaves no reference. This echoes [T-2608](../paired-arrival/arrival-result.md) on the same day. The first run of the program stopped at the conflict. We changed reporting to withhold the row and continue as planned.
- **April, conditional order.** All 63 links give a gap of 1.8297 to 4.2621 s at one second, 0.3297 to 5.7621 s at 2.5 seconds. The common cap first admits a tie after travel at 1.4149 s and a tie of the two marks at 2.8297 s (rounded). At 2.5 s even a constant clock with zero residual allows any gap from 0.5462 to 5.5438 s. For example, choose **0.6 s**. Each earlier reference then needs a signed differential time between about −2.447 and −2.443 s. Extra travel of 0.3 or 1 s at the opening gives opposite arrival orders with that same clock. These are solutions of the timing inequalities. No trajectory was reconstructed.
- **Later marks only.** Repeating the search beyond +300 s gives 20 window pairs (58 mark pairs, two bouts) in March and 30 (69, two) in April. Minimum margins after one second of travel are +0.1472 and +0.8774 s, still positive after either single omission. Counting these as early evidence would turn 1/2 into 2/2. [#3385](../stay-clock-support/README.md) explains the problem. No photograph, later mark or opening train supplied an earlier reference.

## If just one earlier pair is right

[After seeing the conflict](stress.md) we let **any one** of the earlier mark pairs stand alone. Take the union over which one is genuine. This includes both alternatives for the repeated March mark. It does not award March a planned success.

| Date | A / B distinct marks | Cap in seconds | Smallest gap | After longest travel | Latest B start relative to A's tenth |
|---|---:|---:|---:|---:|---:|
| March 2 | 125 / 126 | 1 | +0.4971 | −0.5029 | −6.0033 |
| March 2 | same | 2.5 | −1.0029 | −3.5029 | −4.5033 |
| April 1 | 63 / 63 | 1 | +1.8180 | +0.8180 | −7.3419 |
| April 1 | same | 2.5 | +0.3180 | −2.1820 | −5.8419 |

At one second, both lists have a definite order under this weaker matching assumption. March's exposure still depends on drift. With a constant clock and no residual even the smallest March gap is 1.2594 s. Let the correction to B decrease at 50 ppm from the earlier pair setting the lower endpoint, with differential arrival −1 s and zero residual. The gap becomes about 0.5371 s (restore the two 20 ms allowances to 0.4971). One second of travel now arrives too late. At 2.5 s, a constant correction alone permits either March order (−0.2406 to +4.7630 s).

**A forecast that needs a recognized train misses both openings.** Even on the original ±5 s comparison B's list has begun by A's tenth mark in 2/2, by at least 2.7448 and 3.5438 s. This also holds with just one correct pair and either cap. The first mark can only serve as a prospective cue if one can recognize it without that later sequence.

## Why travel remains unknown

For a shared emission let the local marks be x,y on A,B. Adding a correction c to B gives differential arrival y + c − x. Increase c and the inferred differential arrival increases by exactly the same amount. Even many identical gaps cannot separate these quantities without other constraints. For targets a,b use the difference of elapsed times (b−y)−(a−x). Adding any constant to either clock cancels. Charge the unknown signed reference delay, up to 50 ppm drift on B and 20 ms each for the reference and target differences. Intersect the resulting intervals as in the [plan](plan.md). Subtract a separate 0 to U seconds for A's cue to reach B. The two budgets can both count against a lead. The model allows changing sources and ranges between emissions.

The [S429C table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) contains marks, not direct-path waveforms. We found no verified paired sound for these starts in the [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062) or source ledger. The [WhAM card](https://huggingface.co/datasets/orrp/DSWP) and [earlier audio search](../paired-arrival/arrival-result.md#did-the-audio-contain-the-same-sequence) do not supply a synchronized pair. The [direct-coverage](../../theories/current/direct-coverage.md) and [fixed-ray](../../theories/current/ray-curvature.md) tests are on March 31. Their exceptions caution against trusting a path here. Peaks, filtering delay, sample accuracy, echoes, clipping, missed calls and masking remain unverified. Unknown discontinuities defeat the drift envelope. [091a's pressure skip](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off) changes its wear endpoint, not its click list.

These two starts were selected because the divers were already moving. B had gained 13.04 and 12.59 m in the parent's ten-second histories ending five seconds before A's mark. The second list may include A or a third whale, even under the [edge rule](../../theories/current/click-maker.md). Neither wear limits nor correct timing identify an emitter. Shared hunting and B's own descent remain sufficient rivals. No prediction of departure, evidence of hearing or new Listener check follows. See the [movement guide](../../theories/current/listener-summary.md).

For these cases, independently time a common direct pulse on both tags with known clock error, establish range at the opening and identify each source without using onset order. On new dates compare a cue recognizable before B starts against B's earlier pace, descent and shared dive conditions.

## Replay

Credit Tiago A. Marques and the multi-site teams including the Dominica Sperm Whale Project for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), revision f35af43, local use only. Set D to the directory containing the linked clall.txt outside the checkout. Both programs check SHA-256. [S06](../../SOURCES.md#s06-depth-and-posture) v2 by Jacobs et al. (CC BY 4.0) supplies the four [wear limits](../behaviour-labels/deployments.csv) transcribed in the [plan](plan.md). No new pressure measurement. None of the four tags appears among the [32 sonar exclusions](../unlisted-tags/results/sonar.txt).

With Python 3.11+ and the standard library, from the root:

```sh
python3 -I experiments/two-start-clocks/score.py "$D/clall.txt"
python3 -I experiments/two-start-clocks/check.py "$D/clall.txt"
python3 -I experiments/two-start-clocks/test.py
```

Compare [all planned bounds and omissions](output.txt) and [independent recount plus stress](check.txt). The recount locates each unique pair by the published rounded gap, bins two intervals before checking all seven and transports B's clock corrections directly. It reproduces both earlier counts and every non-conflicting full gap range to four decimals. The synthetic checks vary offset, future, direction, duplicate matches and conflicting clocks. Codex designed, implemented and checked both calculations for @ormeilu. Same dates and inputs throughout. No independent biological replication.
