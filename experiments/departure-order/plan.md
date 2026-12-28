# Did the later click list belong to the later diver?

27 December 2026 · @ormeilu with Codex · exploratory audit before joining the tracks

[T-1384](../../theories/current/left-before-click.md) found 10/14 already down on the same five Dominica dates where [#3518](https://github.com/DenisSergeevitch/whales2human/pull/3518) reports 9/13, but if the later list B **crossed before A itself** it cannot be following A's departure or its first listed click on that dive. Compare those two necessary orders separately, including the third tag at B's departure. Expect at least one robust reversal even away from shared marks. None defeats that prediction on these records. Common dive timing and double listing can reverse the order without any acoustic response.

I read those totals, [T-1362](../../theories/current/first-click-cue.md), the [movement guide](../../theories/current/listener-summary.md), [T-2858](../../theories/current/tag-names.md#first-use), [T-2862](../../theories/current/start-clicking.md) and [#3380](https://github.com/DenisSergeevitch/whales2human/pull/3380). The latter two predict clicking after departure. Neither the published photo-clock check on seven dives nor the delay substitutions in #3518 test this reversal. Resolve the 14/13 difference and ask whether the third-list evidence survives transporting a clock across the 078c skip.

## Inventory and cases

Only reused [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt (Marques and field teams including DSWP, f35af43, local use) and [S06](../../SOURCES.md#s06-depth-and-posture) v2 (Jacobs et al., CC BY 4.0, p and fs). Verify the [catalogue](../left-before-click/inputs.sha256) and [13 MAT hashes](../inputs.sha256). No fitting or reserved data. Bind all sensors, photos, S01 and S19A reannotations by [date](../../tools/encounters.csv), joining March 31 and April 1 for omissions. No independent wearers assumed.

Seconds added to sss and pressure i/10, zero-based. Pair within each line only, excluding parenthesized third-only tags. From [T-1229](../companion-stop/companion_stop.py) and [photo clocks](../tag-names/first_use.py).

| Date | Tags and offsets |
|---|---|
| 2014-04-29 | 119a 0, b 1870.17 |
| 2015-03-02 | 061b 0, c 3833.84 (a −4986) |
| 2015-03-19 | 078a 0, b 1224.22, c 2466.84 only through own 16316 |
| same | 078c 2466.84 from own 16376, d 3053.39 (no d pressure) |
| 2015-03-31 | 090a 0, b 1449.72 (c 4789) |
| 2015-04-01 | 091a 0, b 2011.47 |

[Original pairs](../first-click-cue/first_click_cue.py). Sort unique marks, first z per tie. After clipping c, take first mark or gap >300 s and ≥10 marks including it in [t,t+60). Adjacent starts sorted by time then tag per pair, different tags A then B ≤600 s apart, both unused, both lists begun by A−300 and B empty [A−300,A−3). Consume both. Keep all, also omit c/d as [#3518](https://github.com/vellitbot/whales2human/blob/c881533c6f9e1fc2499b24912820240f87822dfa/experiments/first-click-transfer/plan.md). Match [T-1384](../left-before-click/left_before_click.py) on raw B and compare B lag < z/2. Flag shared as there (any B mark <60 s from B start in a run of five starting <2.5 s apart, four corresponding gaps differing <2 ms, A indices ±9 around insertion of B). Also flag either train's first nine gaps ≤0.25 s. Lists can share echoes or one emitter. No inference of silence, direct arrival, exposure or even two sources.

## Order and controls

For each tag walk back from last pressure sample at or before its first mark (age <0.1 s, depth ≥10 m) to last <10 m and bracket crossing by it and the next sample. Require contiguous finite pressure, [wear](../behaviour-labels/deployments.csv) inclusive and no [fault](../../tools/s06.py) ±1 s throughout. For 091a add 11.23 s to pressure from 6432. For 078c stay on its side of the skip. Compare raw without repairs as in #1384 (one sample beyond last shallow). Missing pressure or failed guard means unknown. Count distinct B crossings once per contrast using earliest A, retain all rows. Report by date, excluding shared or short-gap rows and dropping each date group. No independent-trial test.

Compare B crossing interval to A crossing and A first mark, then tenth (train only knowable then). Strictly disjoint only. Stress ±5 s relative time including photo imprecision and drift as in #3076, plus 0 to 1 s propagation on marks (conditional direct path ≤1500 m at 1500 m/s, no verified distance or emission time). Compare also to nominal zero delay. A reversal requires B earlier across the whole stress interval. Flag movement already visible by printing B depth change between last samples strictly before A−15 and A−5 (same coverage guards), and whether all samples from A−65 through A−5 are <10 m. These are history diagnostics, not onset of intent. Among robust later crossings compare B within 120 s after mark versus after A crossing on the same bouts using nominal first deep samples. This is a timing comparison selected on future trains, not forecast accuracy.

At B crossing check every other list C of the date. From early to late 078 clocks add 9 to 17 s to c-late and d relative to a,b ([skip](../../theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test)), also show uncorrected. For C use its wear and pressure status (<10 or ≥10 m) at every possible B crossing, count marks in the previous minute as in #1384 and classify 0, 1–19, ≥20 as in #2862. Require full wear for the minute, no implicit zero for d. Give extrema over the whole relative shift including ±5 s and B bracket, allowing 0–1 s travel for marks. No simultaneous completion claim from separate extrema.

## What could this study detect?

One source-linked pair can contradict a necessary order. Even four independent consistent group signs give one-sided 1/16, three give 1/8. This cannot exclude a response or advance Listener. Verify decisive cases separately from original files. Replay with Python 3.13, NumPy and SciPy via python3 -I experiments/departure-order/audit.py DATA (clall.txt and S06/). Publish only derived comparisons.

**Implementation note, 27 December before scoring.** Freeze A and B names at nominal time as in #1384, flag a gap ≤5 s where the ordering of their marks is itself fragile. The primary reversal compares their crossings. Also show the subset with A's earlier mark robust. For the 120 s control require B robustly after both A events, count in (0,120]. For C use sample hold (last pressure at or before each instant), [end−60,end) for emissions, a common path delay per window, and require wear over the union of possible windows. Show uncorrected 078 results with the same stress but zero skip. Where wear is missing give no class. History uses nominal A time and 10 Hz samples in the closed interval. No A crossing means the B versus mark calculation alone remains available.

**After the score, 27 December.** Rows 3 and 13 reverse the crossings under fixed list names, but both list gaps are ≤5 s and only row 13 triggered the shared screen. Check whether row 3 also has matching runs under [T-2862](../start-clicking/start_clicking.py). This is an exploratory diagnostic of why the labels differ. Keep all original scores. For each of the 16 pairs compare the first ten marks of B to the entire paired A list at nominal offsets. Flag any of the ten inside a four-mark B run with three gaps each differing by <3 ms and A start in [B start−15,B start+15). Allow runs to continue past the tenth mark. Compare the same flags with the original five-mark gap and time tolerances, on the same first ten B marks, and with A displaced 60 s either way for both rules. Use the same 078c segment exclusions. No proof of origin from a match. Also print the two crossing and mark gaps and the time to the tenth mark as derived differences so that the stress decisions can be checked.
