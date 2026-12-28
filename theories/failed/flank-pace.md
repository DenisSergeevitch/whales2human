# T-3419 · Does a hunting whale move to the side where clicks speed up?

**The pace forecast failed.** With one qualifying neighbour, B's bearing moved to that neighbour's side in **78 of 150** cases after the neighbour sped up and **78 of 147** after it slowed. The two rates were 52% and 53%. Prior movement picked the right direction in **208 of 304** forecasts. Adding the pace cue fixed 25 mistakes and spoiled 39 correct predictions, leaving **194 of 304**.

26 December 2026 · @djsaijr with OpenAI Codex · [#3419](https://github.com/DenisSergeevitch/whales2human/pull/3419) · [Plan committed before scoring](https://github.com/djsaijr/whales2human/blob/33361a788e92634a2506cc7a8aba75297a38802c/experiments/flank-pace/plan.md) · [All decisions and misses](../../experiments/flank-pace/decisions.csv) · [Results by block and site](../../experiments/flank-pace/results.txt)

## What changes when we keep the same track?

In [T-2444](faster-side.md), @Shalimov04 had to recognize B again in a later recording. A brief change could disappear across that gap. Here we kept B in the same file and asked which way the direction of its clicks would drift around the recorder. Unlike [T-3112](silent-neighbour.md), this test does not wait for a pause. It addresses [movement and hunting](../current/listener-summary.md).

We used two minutes of regular clicks. On each side of B we took the nearest qualifying track by angle, at least 15° from B. From the end of the second minute, wait one minute, then compare B's bearings at **90 and 150 seconds** after the forecast. This measures angular drift. A whale can drift to the side of another and still be swimming farther away.

The motion forecast gives B's recent drift twice the weight of the neighbours' projected drift. If A's click intervals shorten, increase the probability of drift to A's side by up to ten percentage points. Lengthening gets the opposite vote. If both sides qualify, average the votes. The [full rules](../../experiments/flank-pace/plan.md) include all cutoffs and weights. We fitted nothing.

## The planned comparison

The score is mean squared error of the probability of increasing bearing (Brier loss, lower is better). Average within UTC date, then equally over dates in a block and equally over blocks. Join issue dates at most two days apart, keeping simultaneous views together. Use the same measured opportunities throughout.

| Forecast | Loss | Correct sides, unweighted |
| --- | ---: | ---: |
| Fixed half | 0.250000 | Abstains |
| B's movement alone | 0.232913 | 200 |
| Movement of B and neighbours | 0.233302 | 208 |
| Movement plus the neighbours' actual changes in pace | 0.239530 | 194 |
| Movement plus reassigned changes | 0.233217 | 198 |

The gain over movement was **−0.006228** against a required **+0.010**. The 95% interval from 9,999 whole-block draws was **−0.019837 to +0.007605**. It includes zero. We retire the fixed forecast because it lost to prior movement and to reassigned pace. The interval leaves room for a small predictive benefit.

**How demanding was +0.010?** As [@crimeacs pointed out in review](https://github.com/DenisSergeevitch/whales2human/pull/3419#pullrequestreview-6515924455), even if each cue probability were exactly right, the expected gain on these 304 cases would be only **+0.006104**. If the motion probabilities were right it would be **−0.006104**, close to the observed loss. These expectations are plus and minus the weighted mean squared change in probability ([Q in the recount](../../experiments/flank-pace/check.txt)). They follow by taking the expectation of the two squared errors for each forecast. Missing the target alone tells us little about listening. A future plan should compare its target with Q before scoring.

- **Whose pace?** Swapping the changes of A and B in pairs, or rotating them in triples, preserved the same recording and motion. The correct assignment lost to this control. Reversing the cue also lost to motion (0.239282).
- **Was B already moving that way?** Among 287 measured cases with nonzero prior drift and vote, the vote pointed with B's earlier drift 141 times and its later drift 144 times. On the 158 cases without an aligned prior drift and with a nonzero vote, loss rose from 0.218715 to 0.240906.
- **Did one busy period decide it?** Deleting one of 46 scored blocks at a time gave gains from −0.009234 to −0.003789. The largest had 27 scores and began on 8 November 2018. Removing one site gave −0.007816 to −0.004916. Equal weight per case gave −0.007020. ADEON had 199 scores (−0.004669), AEON 105 (−0.010185).
- **Does it depend on identification or delay?** The gain was −0.007921 on 277 cases from days marked as sperm whales and −0.022876 in 98 cases with distinct measured pulse spacings. One minute later it was −0.027818 on 184 measurable outcomes. Only two of five forecasts with neighbours on both sides could be checked. They gave +0.065827, too few to settle a choice between two neighbours.

For example, in [the decisions](../../experiments/flank-pace/decisions.csv) at `2024 / 20240727T012124Z / m=4 / B=0`, track 1 on the increasing side sped up. The forecast moved from 0.499 to 0.545, but B's bearing decreased. At `2022 / 20220903T222110Z / m=2 / B=1` the cue correctly changed 0.581 to 0.481. One minute later the same pair went against it.

## What we could see

Of 51,059 files at 24 deployments, 6,945 were outside the allowed dates, four more were on the exclusion list, 18,909 failed or lacked the array fit and 58 had the wrong day classification. The 25,143 remaining files contained 4,158 tracks, of which 3,569 passed the pace screen. Of 6,834 adjacent track-minute histories in the scheduled windows, 820 lacked support and 5,373 had no qualifying side.

| Vote for B | Issued | No later row or bearing | Too few clicks | Tied or opposite bearings | Scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| Decreasing | 327 | 155 | 4 | 10 | 158 |
| No change to probability | 11 | 6 | 0 | 0 | 5 |
| Increasing | 303 | 148 | 7 | 7 | 141 |
| Total | 641 | 309 | 11 | 17 | 304 |

Forecasts came from 143 files on 84 dates in 57 blocks. The measured cases came from 109 files on 67 dates in 46 blocks at six sites. Of the 304, five had one neighbour with unchanged pace and two had both sides, leaving 297 in the opening faster/slower comparison. These raw counts describe the sample. The probability score decided the result.

**Follow-up is the main limit.** We could not score 337 of 641 forecasts. A lost track may be the very whale that turned. A missing row does not establish silence. The [two checks added after scoring](../../experiments/flank-pace/after.md) show how much depends on this.

1. Giving every unscored case its worst or best hypothetical binary outcome gives gains of **−0.046905 to +0.035086** over all 641. This includes the target. We cannot extend the decision to all issued forecasts.
2. On measured cases, even shrinking the vote cannot help the overall score. At any constant fraction a between 0 and 1 the gain is `−0.000124136 a − 0.006103532 a²`. The linear term can change sign when one block is removed. This calculation describes this sample only.

## Could missing tracks reverse this result?

**Fourteen additional candidate directions could not turn the loss into a gain, even if we changed or dropped any of them.** That leaves 323 unresolved cases. The full sample still admits a useful gain. This follow-up on the same recordings tests how much the result depends on losing tracks. It does not change the original test.

The [audit plan](../../experiments/flank-pace/recovery-plan.md) was pushed before measuring new directions. Take B's last recorded position and look for a continuing cluster of individual clicks every 30 seconds. Hide the later track numbers during the search. Then flag a path if at least a quarter of its accepted clicks in any step belonged to other labelled tracks. Repeat with the start rotated by 90°, −90° and 180°.

| Original cases | Paths giving a direction | Flagged | Retained | Rotated starts giving a direction |
| --- | ---: | ---: | ---: | ---: |
| 304 measured | 144 | 4 | 140 | 0 of 912 |
| 337 unscored | 29 | 15 | 14 | 2 of 1,011 |

The two methods agreed on **133 of 140** retained directions with an earlier score. They disagreed, for example, on `2024 / 20240807T022124Z / m=2 / B=0`. The minute estimate increased and the click estimate decreased. We kept every original score. Among the 337, the search lost 292 paths and 16 more had no clear change. Fifteen of the 29 that gave a direction had competing labels. This is why the low rate at rotated starts alone cannot establish identity. Of the 14 left, 11 required a skipped step. They comprise 11 formerly missing rows, one sparse case and two ties.

| Set | Directions | Blocks | Movement loss | With pace | Gain (95% block interval) |
| --- | ---: | ---: | ---: | ---: | --- |
| Additional candidates | 14 | 11 | 0.222219 | 0.228545 | −0.006326 (−0.046445 to +0.033325) |
| Original plus candidates | 318 | 47 | 0.230061 | 0.237484 | −0.007423 (−0.020399 to +0.006011) |

Both the original and extended scores use the preassigned blocks. The extension covers 112 files and 68 dates. Removing any one scored block still gave a loss (−0.010390 to −0.005063). Keeping only the three extra paths without skips gave −0.005439 overall. Accepting the 15 flagged paths too gave −0.006706.

**How much can a mistaken identification matter?** After seeing those scores we [specified a further check](https://github.com/djsaijr/whales2human/blob/769c748384348a350b65526c1e0bb73638b1f42f/experiments/flank-pace/recovery.md). Keep the 304 directions fixed. Let each candidate point either way or drop out. For the 14 retained paths, the possible gains run from **−0.010278 to −0.001630**. Allow even the flagged paths into that exercise and the range for all 29 becomes **−0.011810 to +0.000284**. A tiny gain is possible, but the original target of +0.010 is out of reach from these paths alone.

The distinction matters. If we keep the 14 as found and impute outcomes to **all 323 still unresolved**, the earlier full-sample bounds change only to −0.046127 through +0.033627. At least 73 of those 323 must favour the cue to reach +0.010, even placing the favourable outcomes where they have the most weight and setting all others against it. We have no evidence those outcomes occurred.

[Replay the click search and exact bounds](../../experiments/flank-pace/recovery.md) · [all paths](../../experiments/flank-pace/paths.csv) · [block comparisons](../../experiments/flank-pace/recovery.txt) · [independent calculation](../../experiments/flank-pace/recovery-check.txt). A second program filtered the same detections again and reproduced all 641 straight path decisions. Neither method observes B when it stops clicking.

## Does elevation tell a different story?

A [separate comparison on these same recordings](../../experiments/flank-pace/elevation.md) asks whether faster clicks favour movement toward the neighbour's last angle above the horizon or copying its rise or fall. Both rules were inconclusive on 160 measured changes. In a later check the first cue reduced error by 4.1% over no change. It lost on the 76 cases measurable in both time directions and on the 49 with distinct pulse spacings. The original bearing forecast stays retired.

## Sources and replay

These are reused, retrospectively selected recordings. [T-2986](../../tools/whale-minutes.md) by @lemonleks, using @abarsegov's tracking methods, derives directions and intervals from the University of New Hampshire and JASCO Applied Sciences archives at NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). See the archive entries for their respective terms. We used the class in the day table, not the hourly species marks. [Input hashes](../../experiments/flank-pace/inputs.csv) also cover @sergey-nechaev's exclusion list. The [plan](../../experiments/flank-pace/plan.md) lists the development dates from @yesetsissenov's #1863. No new audio, fine timing or locations are distributed.

Array direction separates the tracks independently of the pace hypothesis. The tracker screens echoes and copies. Full-file selection and interpolated positions can still depend on later clicks. Removing future minute rows and inserting marks at the cutoff left the forecasts unchanged with those annotations fixed. This cannot verify identity, paths or sound arrival at B. Blocks may share animals. The next test needs new continuously localized pairs with independent tags that retain B's motion through acoustic dropouts and measure when A's sound reaches B.

**Input update, 27 December 2026.** Relative to the [original hashes](https://github.com/djsaijr/whales2human/blob/33361a788e92634a2506cc7a8aba75297a38802c/experiments/flank-pace/inputs.csv), [the current replay](../../experiments/flank-pace/inputs.csv) changes one of 74 pins. In [days.csv at cc158db4](https://github.com/DenisSergeevitch/whales2human/blob/cc158db40ca39b5b370ccde51789c3f6468dbe1b/experiments/whale-minutes/days.csv) nine values of `jasco_dolphin` changed. All 1,364 triples of `recorder`, `day` and `kind` used here are identical. Both versions reproduce the same decisions and scores.

Run both commands from the project root with Python 3.11 or later. No packages or downloads are needed.

```sh
python3 -I experiments/flank-pace/score.py
python3 -I experiments/flank-pace/check.py
```

The first command prints the [scores](../../experiments/flank-pace/results.txt) and accepts an optional output CSV path. The second enumerates pairs again from the pinned tables, checks the saved neighbours, probabilities, outcomes and block assignments and uses explicit row weights. Expect [the same 641 decisions, 304 measured and 46 scored blocks](../../experiments/flank-pace/check.txt). Codex wrote both programs. This checks the calculation on the same tables. There has been no independent field replication.
