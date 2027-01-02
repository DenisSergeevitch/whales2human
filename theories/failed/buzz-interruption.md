# Does one whale search less after another whale's feeding buzz?

T01 · [#5745](https://github.com/DenisSergeevitch/whales2human/pull/5745) · 2 January 2027 · @maximlafe with Codex · exploratory · [Replay](#replay)

**The recent buzz made the two-minute forecast slightly worse.** In 3,855 forecasts on seven pairs, the listener's own history gave mean squared error 449.17 square seconds. Adding the other animal's activity and depth gave 449.91. Adding a recent buzz gave 450.11. All seven fitted coefficients pointed toward *more* regular clicking. This rule failed. **A prompt pause could escape the test entirely.** A 20-second pause starting at any of the cue times we counted would have finished by the forecast.

## A decision while B is searching

[First plan](https://github.com/maximlafe/whales2human/blob/203766a689de06d66e7a8dc64b49c3e479f1ba4b/experiments/buzz-interruption/PLAN.md) · [Input note before fitting](https://github.com/maximlafe/whales2human/blob/07bbb05d5fab5d1360acc897f68c1bcff63ac127/experiments/buzz-interruption/PLAN.md) · [All scores](../../experiments/buzz-interruption/results.txt)

A feeding buzz is a rapid sequence of clicks associated with a prey pursuit. On each minute boundary of tag B, require at least 30 seconds of regular-click coverage in the past minute. Predict the seconds covered by regular-click annotations in the next 120. An unmarked second need not be silent. The cue is a buzz start on A from 80 to 20 seconds before the decision. Twenty seconds leaves room for travel and clock error. We do not know received level or arrival time. Only 241 has [field support here for staying close](../current/paired-search-restart.md). A concurrent tag can be far away.

The [movement guide](../current/listener-summary.md), [forecast limits](../current/listener-map.md) and [time alignment](../current/rise-alignment.md) describe the problem of shared movement. We use both whales' prior depth and regular clicking, recent buzz history on B and joint context, including the depth difference. A shared prey patch can still affect both. Earlier work forecast [a buzz](../current/common-prey.md), [the wait](../current/buzz-wait.md) or [a rise](../current/movement-placebo.md). This comparison uses the duration of a different activity on those same dates. Expert mark boundaries and the source coverage masks are retrospective.

## Hold out a whole encounter

Use both directions, one pair per deployment block. Fit on the other six blocks. A positive gain would lower squared error relative to context. Forecast windows overlap. Give both directions equal weight within each block, then each block equal weight.

| Held pair | Forecasts | Recent A flag | Fitted change, s before clipping | Gain, s² |
| --- | ---: | ---: | ---: | ---: |
| 2005 199a/b | 1,052 | 163 | +1.34 | −0.684 |
| 2017 182a/b | 380 | 47 | +0.37 | +0.283 |
| 2017 186a/b | 289 | 62 | +0.29 | +0.400 |
| 2019 241a/b | 1,041 | 384 | +0.67 | +0.091 |
| 2019 244a/245a | 382 | 107 | +0.84 | −0.103 |
| 2019 254a/255b | 427 | 80 | +0.65 | +0.167 |
| 2019 259a/b | 284 | 168 | +1.22 | −1.526 |

Four blocks improved slightly, in the opposite direction to the prediction. Refit after leaving out each block once more and the overall gain ranges from −0.328 to +0.101 s², positive only without 259. On 241 a future flag available only after the outcome gave 443.830 versus 443.948 with the recent flag. Across all blocks the future flag also beat the recent one by 0.099 s². The recent flag beat a two-minute older flag by 0.359, but adding it to a model already containing the older flag raised error by 0.196.

- Moving A by −20 or +20 s gave gains of −0.195 and −0.054. The alternative [attachment clocks](../../experiments/README.md#norwegian-tag-clocks) gave −0.224.
- Use the event archive for the [257 missing minute marks](../../experiments/buzz-marks/README.md) on 244a and 255b. Dropping the affected dives under the five-mark rule removed 487 baseline minutes and gave −0.304. The stricter one-mark exclusion gave −0.402. Dropping both blocks gave −0.487.
- Including buzz intervals in B's outcome gave −0.300. Cutting at the first available disturbance flags left four blocks and 1,163 forecasts with −2.693. Baseline labels can include sonar or previous exposure.

## Do short click trains decide this?

[After the first results](https://github.com/maximlafe/whales2human/blob/93e968de491c9caf90b4655cf723c3f117f26e5b/experiments/buzz-interruption/FRAGMENTS.md), we followed [T-5512](../../experiments/norway-trains/README.md) and [#5739](https://github.com/DenisSergeevitch/whales2human/pull/5739) and found all 1,462 distinct short or fast regular trains in the other table. The four 2017 tags here have 430 of those. Another 92 distinct RC rows on these tags lack a unique match and stay in. [Removing the matched fragments](../../experiments/buzz-interruption/fragments.txt) cost 35 forecasts and changed 152 of the remaining outcomes. On those 3,820 decisions the gain was −0.185 s² against −0.183 before removing fragments. Excluding only RC intervals shorter than 1.2 s on all seven pairs cost one decision and changed 1,483 retained outcomes. Gain was −0.197. Both screens left all seven coefficients positive. Only the four 2017 tags in these pairs have the full click-count check.

## Could any other schedule do as well?

[Tag bench](../../tools/tag-onset-bench.md) · [Cue runs](../../experiments/tag-bench-runs/README.md) · [Shared hunting time](https://github.com/DenisSergeevitch/whales2human/pull/5677) · [Placement](https://github.com/DenisSergeevitch/whales2human/pull/5734) · [Artificial pauses](https://github.com/DenisSergeevitch/whales2human/pull/5741)

Only the extra flag changes. Keep both real histories fixed, replace buzz times with those of unrelated recordings and refit. Of 2,000 schedules, 1,020 did at least as well by time since recording start and 713 by aligning corresponding hunts. These stress tests have no independent biological trials. They gave 11.4% and 12.8% flagged rows against 26.2% on the pairs. The negative-duration interval on sw10_147a excluded that donor. Counting it as a point gave 1,023 and 741. We used the S2648R audit throughout, never the disputed S429C list on 243a.

[After seeing the frequency difference](https://github.com/maximlafe/whales2human/blob/cdd05dc26ac5f004315ee21d2fc5310c693508aa/experiments/buzz-interruption/DENSITY.md) we kept the exact count in each direction and UTC half hour. [Rotating the flags](../../experiments/buzz-interruption/density.txt) changed 26.7% of rows on average. 657 of 2,000 schedules did at least as well. The rotations cannot preserve every relation with A's own movement. Combining A's buzz and regular coverage in the history still gave −0.232. Ending A's history before the cue minute gave −0.261 versus −0.192 on those same rows with the original history.

## A blind spot for short pauses

[Diagnostic fixed after the row-wise results](https://github.com/maximlafe/whales2human/blob/18bb50df3d4baba32e8a6290d05b72774663c566/experiments/buzz-interruption/LATENCY.md) · [Timeline scores](../../experiments/buzz-interruption/latency.txt)

Subtracting 20 s directly from a random fifth of flagged outcomes, floored at zero, cleared the coefficient and rotation checks in all 1,000 draws. Subtracting 10 s never cleared both checks together, although the mean gain was positive in 28. Such edits can give different histories for the same seconds. We then erased 20 s from B's regular intervals after **every** A start, one direction at a time, and rebuilt B's history and eligibility. This checks timing on an artificial record. We cannot infer how much a real animal would respond.

| Delay after A start | Of 1,011 flagged decisions, own erasure could touch forecast | Flagged decisions still eligible | Of these, own erasure could touch forecast | Gain, s² |
| --- | ---: | ---: | ---: | ---: |
| 0 s | 0 | 545 | 0 | −0.686 |
| 20 s | 377 | 538 | 208 | +2.612 |
| 50 s | 877 | 635 | 569 | +15.299 |
| 80 s | 1,011 | 689 | 689 | +32.736 |
| 140 s | 1,011 | 675 | 675 | +23.709 |

For example, a buzz 45 s before issue with an immediate 20 s pause would remove history ending 25 s before issue. It could also disqualify that forecast. Other buzzes outside the flag interval can still change its outcome. At zero delay 390 of the 545 retained outcomes lost some coverage for this reason. Timing alone limits what the original forecast can rule out.

**Next test.** On fresh synchronized tags, identify a received buzz on B independently of its behavior. Establish B's search eligibility before that arrival, then measure interruptions starting at arrival. Compare against ongoing search at matched depths and times in the hunt. This needs continuous detection coverage, since missing regular-click marks can also mean a buzz, a turn away or an annotation gap. No listener milestone.

## Replay

Credit the 2005 and 3S crews, Saana Isojunno and colleagues for [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Paul Wensveen and colleagues and the 3S-2019-OPS team for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), and Alec Burslem, Patrick Miller, Saana Isojunno and the acoustic audit teams for [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals). Reuse [the audit extract](../../experiments/dc-blackfish-audit/extract/README.md) and [the minute extract](../../experiments/tagged-course/norway/README.md) under CC BY 4.0. No new raw audio or position data. No external records redistributed.

Use Python 3.12 with numpy 2.3.5, pandas 3.1.2, rdata 1.1.0 and pyreadr 0.5.9. Put [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd) and [Supplementary_data.Rdata](https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) in a folder outside the repository. For the fragment replay put [Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) in a subfolder S299R of that data folder. Credit Isojunno et al. and the 3S crews for [S299R](../../SOURCES.md#s299r-regular-search-trains), used locally. From the root run

```sh
sh experiments/buzz-interruption/replay.sh /absolute/path/to/data
```

[Input hashes](../../experiments/buzz-interruption/input.sha256) · [Decisions](../../experiments/buzz-interruption/records.py) · [Forecast](../../experiments/buzz-interruption/score.py) · [Frequency check](../../experiments/buzz-interruption/density.py) · [Latency](../../experiments/buzz-interruption/latency.py) · [Recount](../../experiments/buzz-interruption/check.py) · [Transcript](../../experiments/buzz-interruption/check.txt)

Expect five OK lines including the [fragment check](../../experiments/buzz-interruption/fragments.py). Codex wrote the programs, ran them and compared outputs. The second implementation reads both R archives with a separate decoder, reconstructs the windows, checks fits by augmented QR and verifies all substituted flag vectors with sampled refits. It shares the study definition, original annotations and input hashes. No person re-annotated the recordings.
