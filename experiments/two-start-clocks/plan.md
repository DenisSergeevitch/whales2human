# Could the first mark have reached B before its list started?

27 December 2026 · @ormeilu with Codex · exploratory timing audit, T-1362

In [#3692](https://github.com/DenisSergeevitch/whales2human/pull/3692) rows 3 and 13 on 2 March and 1 April 2015, the later list B belonged to the earlier diver, but ±5 s could swap both starts. **A strictly positive margin from earlier shared sounds alone, even subtracting travel to B**, would separate a possible early cue from arbitrary clock order on these same dives. Unlike [#2608](../paired-arrival/arrival-result.md), the target is the order of two *different list openings*, not who recorded a common pulse first. I expect at least one such margin with one second of travel allowed. Zero defeats the prediction for this method.

## What is already known

I saw the [parent output](https://github.com/ormeilu/whales2human/blob/220360c4b05565a7c6b9155eabcbd4ede56c5377/experiments/departure-order/output.txt), including 2.2650 and 3.0483 s nominal first gaps, B already down in both and the shared-run flag on 13. Also [T-1384](../../theories/current/left-before-click.md), [movement guide](../../theories/current/listener-summary.md), [T-1338](../../theories/current/click-maker.md), #2608's earlier-match counts on related dives and [clock corrections](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off). [#3387](../../theories/current/direct-coverage.md), [#3389](../../theories/current/ray-curvature.md), [#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435) and [#3640](https://github.com/DenisSergeevitch/whales2human/pull/3640) warn against assuming complete direct paths, a fixed ray, constant clock or known emitter on 090. That day supplies no links here. As in [#3385](../stay-clock-support/README.md), later calibration cannot enter the early test. No photographs.

| Date, split | Local A / B and inclusive wear seconds | Views bound together |
|---|---|---|
| 2015-03-02 development | 061b 0–26738 / 061c 0–21743 | 061a too, S01, S19A, S06, S07 possible excerpts |
| 2015-04-01 spent | 091b 5373–29500 / 091a 0–31504 in pressure time | S01, S19A, S06, any clips, group with March 31 |

Only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt (Marques f35af43, field teams including DSWP, no separate licence, verify [SHA](../left-before-click/inputs.sha256)) and [S06-derived wear limits](../behaviour-labels/deployments.csv) from Jacobs et al. v2 as at 7aac8c49f3. No new sample, fit, partial dates or reservation. Use only tag and sss for sw15_ plus these suffixes. [Faults](../../tools/known-faults.md) include double listings and unequal buzz coverage. Check against the [32 excluded tags](../unlisted-tags/results/sonar.txt). Keep all marks for the original target definition. Neither a gap nor absence of a match means silence. Add 11.23 s to 091a wear end only. Its click clock has no reported skip. No sensor replay.

## Lock the two cases, then discard the offsets

Rebuild [#3692's pairs](https://github.com/ormeilu/whales2human/blob/220360c4b05565a7c6b9155eabcbd4ede56c5377/experiments/departure-order/plan.md) for these two tag pairs. Sort unique local times from zero. Add 3833.84 s to 061c, 2011.47 to 091b, zero elsewhere **only to locate published cases and show the comparator**. First mark or gap >300 s, ≥10 marks in [start,start+60). Adjacent starts sorted by time then tag, unlike tags, neither consumed, gap ≤600 s, both lists begun at least 300 s before first, second empty in [first−300,first−3). Consume both. Take second pair in March and first in April. Require first ten marks per side within wear for interpretation. Show the nominal first and tenth margins to B's first and ±5 s baseline, also allowing 20 ms total error. These future-selected pairs cannot score a live forecast.

## A clock without target alignment

Adapt [the eight-mark screen](../paired-arrival/arrival-plan.md#withhold-the-cue). Restrict each list to wear. In each prefix ending **strictly before its own start minus 300 s**, match every eight consecutive marks to all windows on the other tag without an offset. All seven gaps in [0.2,3] s, population SD >0.025 s on each tag, corresponding gaps differing by ≤0.002 s. Only unique mates both ways. Count eligible windows, candidate pairs and retained pairs. Reverse B's seven gaps within each window as a decoy. Deduplicate matched marks, flag any multiple mates or nonincreasing B across increasing A, and group by gaps >60 s between successive matched A marks. Repeat dropping each whole group from these fixed matches. Separately redo on **later** lists strictly after each own start +300 s, never pooling with earlier support. This tests whether retrospective alignment would change an answer. Neither side uses the opening train inside those cuts.

Let a,b be local target times (A first or tenth, B first). Each matched reference r gives
D_r = (b − b_r) − (a − a_r). If B's clock correction relative to A changes by at most p = 50 ppm per local B second, the true B minus A target gap lies in

    D_r ± (U + 0.020 + p |b − b_r| + 0.020) seconds.

Use [#2608's stresses](../paired-arrival/arrival-plan.md#withhold-the-cue) U = 1 s then 2.5 s, the two 20 ms allowances for reference and target respectively. U bounds differential path time of a common emission from any source. A separate [0,U] extra time from A's mark to B models a local A source, negligible local path and a direct arrival (1,500 or 3,750 m at 1,500 m/s). None is measured. Intersect all intervals. Check every reference pair for consistency by requiring the absolute difference in D ≤ 2(U+0.020) + p times their B separation. Empty, inconsistent or ambiguous links withhold an answer. Without links allow every offset. Show the smallest path cap permitting zero in the gap interval and in the interval after travel, including consistency. For ambiguous timing check both signs explicitly using one constant correction, zero residual and differential paths within ±U. These are timing solutions only.

Report strict positive, negative or unresolved for raw gap [L,H] and exposure margin [L−U,H]. Positive means enough time even for the longest allowed path, negative means too late even at zero. Also give the largest travel time guaranteed by the lower bound when positive (strictly less than L). Require positive first exposure margin on full earlier support at U=1 with no reciprocal decoy, also show survival under every single-bout deletion and wider cap. Compare click ten, when the train can first be recognized, on identical cases. This cannot identify the maker, listener, masking, clipping, missed direct peak, filter latency or actual reception. B's own dive history and shared hunting could explain both starts.

## What could this study detect?

One bounded order changes what is possible in that example. Two independent date signs at best give one-sided 1/4, one after omission gives 1/2. No absence of response inferred, no Listener check. Report both dates separately, so removing one leaves exactly the other. Independently recount from original times and test a synthetic offset and altered future. Replay with Python 3.11+ via `python3 -I experiments/two-start-clocks/score.py /path/to/clall.txt`. Publish derived differences and counts only.
