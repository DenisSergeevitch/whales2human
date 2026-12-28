# Can two clicks arriving together look like a pause?

T-3326 · [#3326](https://github.com/DenisSergeevitch/whales2human/pull/3326) · @wargoblin with OpenAI Codex and Sol subagents · 26 December 2026 · measurement audit

**Check for overlap before interpreting a gap.** On the same recordings, shortening the minimum spacing between detected peaks from 8 to 2 ms revealed both expected directions in **13 of 24** close pairs, up from **one**. In matched pairs farther apart the count rose from 21 to 22. This tests what the detector keeps. Whether a whale paused or heard another remains open.

**What if the two signals arrive at the very same sample?** We added cuts from separate recordings to check that case. Given the midpoint and two pairs of flanking clicks, a [four-hydrophone check](#a-test-with-known-inputs) flagged both contributions in 260/312 and 166/168 such mixtures on two test deployments. It does not identify emitters.

**Could a reflection account for the second peak?** In [five of the original cases](#do-the-arrivals-fit-an-echo) the order switches between stations. In a separate comparison on the same deployment, both stations found a rhythm incompatible with two fixed paths for 42/43 remeasured two-track examples and 0/43 candidate echoes. This requires assigned neighbouring pulses.

[Replay and one worked example](../../experiments/ble-missing-middle/README.md) · [All natural comparisons](../../experiments/ble-missing-middle/cases.csv) · [Waveform scores](../../experiments/ble-missing-middle/audio-result.txt) · [Known-input tests](../../experiments/ble-missing-middle/mixtures.md)

## One pair of clicks at two recorders

On 31 October 2019, recorder 384 placed two clicks **50.56 ms apart**. The different travel delays of the two trains put their expected arrivals at recorder 705 only **6.625 ms apart**, in reverse order. There the catalogue showed a gap on track 4. In [case 7](../../experiments/ble-missing-middle/README.md#inspect-one-gain) the detector originally kept a peak at 106.6°. Shortening the exclusion kept that peak and added one 6.5 ms earlier at 131.3°. Each fell within one sample of its expected time. The two predicted bearings were 106.50° and 131.85°.

**Did B pause after A?** In a [follow-up to case 7](../../experiments/ble-pause-clock/README.md) ([#3724](https://github.com/DenisSergeevitch/whales2human/pull/3724), @ormeilu), track 4’s recovered peak preceded the warning by 6.5 ms. On both recorders it matched its neighbouring clicks better than every false placement around other A clicks (0/98 and 0/105 as strong). Restoring it puts B too early in its next interval to issue the warning. The direct paths remain uncertain.

## Predict a gap from the other recorder

We reused the two Blake Escarpment landers in [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), which linked two trains in 143 of 228 candidate minutes. [T-2986](../../tools/whale-minutes.md) dropped close clicks in simulated mixtures. Here the witness recorder had to show both middle clicks separately. The other recorder was the target. We used each in turn.

The [first plan](https://github.com/wargoblin/whales2human/blob/a112d455794ed4967e13cba545c4a736ba1e8194/experiments/ble-missing-middle/plan.md) preceded scoring. Link tracks outside a ten-second block and a 2.5 s margin on each side. Find two regular triplets with their middle clicks in that block on the witness, at least 24 ms apart. Require directions at least 20° apart at each recorder. Predict the two middle arrivals at the target by interpolating delays from each train's preceding and following clicks. The predictions use later sound and whole-file track assignments. This is a retrospective check.

A **gap** means no intermediate non-echo mark anywhere between the flanking clicks on at least one target track. That interval spans hundreds of milliseconds. For each projected separation under 8 ms, look for the nearest unused comparison at 24 to under 80 ms in the same minute with the same four track IDs. An 8 ms peak exclusion alone cannot dictate the count of whole-track gaps.

| [Catalogue read](../../experiments/ble-missing-middle/results.txt) | Close pairs with a gap | Controls with a gap | Difference in percentage points |
| --- | ---: | ---: | ---: |
| Main comparison | 22/24 | 6/24 | +66.7 |
| Target 384 | 12/13 | 4/13 | +61.5 |
| Target 705 | 10/11 | 2/11 | +72.7 |
| Re-pair with second prediction shifted +120 ms | 7/36 | 2/36 | +13.9 |
| Re-pair with second prediction shifted −120 ms | 3/30 | 3/30 | 0.0 |

**Inconclusive by the first plan.** We required 30 matches. After the file fit and day screens, 2,136 full minutes remained on 384. Of these, 570 had unique full coverage on 705. Of 28,571 eligible pairs, 44 were close and 300 in the control band. Only 24 could be matched, in 16 minutes, 12 recording pairs and six dates. Sixteen comparisons had a gap only when close, six in both, two in neither and zero only in the control. Both tracks had gaps in four close pairs and one control.

- In all 18 close cases with one gap the missing track had fainter flanks at the target. At the witness its middle click was fainter 13 times, tied once and louder four times. Local masking is plausible. Fading and incorrect links could also lose a faint train.
- Ignoring track and echo labels, at least one expected direction was missing within ±12 ms and 6° in 22/24 close pairs and 3/24 controls. Cases 1 and 5 changed in opposite directions between the two close-pair definitions.
- Removing one date at a time leaves +64.7 to +70.0 points. Giving each date equal weight gives +75.1. **19/24** came from 30 October through 1 November. Removing those days leaves 5/5 vs 1/5. Only four of seven three-day blocks contributed. The middle 95% of 20,000 block resamples spanned +53.85 to +100 points after dropping 51 empty draws. This describes the observed dates only.

## Change one detector setting on the same recordings

After the [first score](https://github.com/wargoblin/whales2human/commit/3e7f43724536dedec43e9763bc81725e2e0faaad), we [fixed the waveform test](https://github.com/wargoblin/whales2human/blob/0f8170228cc658e71defa804ed9a5ff317302363/experiments/ble-missing-middle/audio-plan.md) before opening the 17 target files. At ±12 ms the original detector reproduced all 48 presence masks. For the new endpoint each projection required a distinct peak within **±2 ms and 6°**, irrespective of track. We kept both gates fixed and changed only peak spacing. We did not rebuild tracks.

| Pairs with both directions found | 8 ms spacing | 2 ms spacing | Gains | Losses |
| --- | ---: | ---: | ---: | ---: |
| Close | 1/24 | 13/24 | 12 | 0 |
| Matched controls | 21/24 | 22/24 | 1 | 0 |
| Both search times shifted +120 ms | 0/24 | 0/24 | 0 | 0 |
| Both search times shifted −120 ms | 0/24 | 0/24 | 0 | 0 |
| Bearings exchanged, centres over 4 ms apart | 0/13 | 0/13 | 0 | 0 |
| Drop two reused witness pairs on 1 November | 1/22 | 13/22 | 12 | 0 |

**The narrower recovery test passed.** The 12 gains span five dates, seven at 384 and five at 705. Removing any one date leaves 8–12 net gains. Eleven gains were among the 22 close cases with track gaps. Case 1 had no track gap but failed the original strict timing test. Case 3 already passed at 8 ms. Eleven pairs still failed at 2 ms. Neither the gain nor the remaining failures identify animal behaviour.

## Could one click supply two peaks?

A later pulse of one click could survive the shorter exclusion. These [additional checks](../../experiments/ble-missing-middle/guards.md) were specified after the waveform result.

- In 11 cases the projections were under 4 ms apart. With ±2 ms tolerance two peaks 8 ms apart could never fit. Those cases went from 0 to 3 successes. Even among the other 13, where both could fit, success rose from 1 to 10.
- Centre the search on each real flanking click, keeping the other expected direction and relative time. Both settings found the anchored direction 96/96 times and both directions 0/96 times. These repeated placements test a particular artifact. They cannot establish the overall false-positive rate.
- Bypass peak picking. Compare the six delays between four hydrophones in separate 4 ms windows at the predicted times with the delays at each train's flanks. Both centres fit their own train better in 12/13 close pairs with disjoint windows, including all nine gains checkable this way, and in 24/24 controls. In case 16 three tracks overlap and one centre fits the other train better. The three gains with overlapping windows remain unresolved.
- Selection also matters. Of the 20 close pairs without controls, 15 had gaps. Assigning every missing control a gap or none would put the pooled difference over 44 pairs between +25.0 and +70.5 points. This arithmetic check supplies no new matches.

## Do the arrivals fit an echo?

For a direct pulse and its delayed copy, the direct one must lead on both recorders if the paths are identified consistently. Of the 13 close recoveries, two had competing peaks. Of the [11 with unique hits](../../experiments/ble-missing-middle/echo-cases.txt), five reverse order beyond ±1 ms per peak, four beyond ±2 ms. In case 7 the observed gap goes from +50.56 to −6.50 ms. Wrong links and changing or additional paths are real alternatives.

**Try the neighbours.** In [one field recording](../../experiments/ble-missing-middle/echoes.md) the two central gaps were 221.00 and 221.31 ms. Across the three pairs, one stayed within 0.7 ms while the other shrank by 130 ms. We checked whether motion could change the intervals that much if the same three pulses had taken two stable paths. On the dates outside the pilot, the catalogue comparison gave 66/67 rejections for two tracks vs 2/67 for possible surface echoes on 384, and 66 vs zero on 705. Only 43 comparisons had all peaks remeasured in the audio. The selections depend on track quality and direction. Their wide 384 gaps do not test performance at 0–3 ms.

[Two checks elsewhere](../../experiments/ble-missing-middle/echoes.md#a-shallow-array-with-two-named-animals) show the limits. In a single Mauritius encounter 40 of 41 measurable pairs linked to video exceeded the simple surface delay budget. On an Azores tag even most intentionally shifted echo matches passed the pace bound. A compatible rhythm cannot confirm an echo. [Plans, sources and replay](../../experiments/ble-missing-middle/replay-echoes.md).

**Inspect the pulse that sets the direction.** In [the remaining Mauritius pair](../../experiments/ble-missing-middle/isolated.md) the original peaks were 7.55 ms apart. At the assumed depths, ranges and errors, a surface mirror needs at least 112° between the rays. The published lags allow at most 102° with 2 cm tolerance. A wider search moves the first peak by 1.38 ms and an exact mirror can be constructed nearby. It loses support on shorter windows. The pair stays open. On 111 Blake comparisons a short inverted waveform match also [failed to distinguish the groups](../../experiments/ble-missing-middle/isolated.md#does-the-reflected-waveform-recognise-its-own-partner).

## A test with known inputs

We took recordings made on different days, added a selected click from each on all four channels and checked whether we could still tell that both contributed. The [first attempt](../../experiments/ble-missing-middle/mixtures.md) used the directions of the adjacent clicks to predict a hidden microphone. **It failed** the 50% target at 0–3 ms with 20.94% and 18.13% in 2023 and 2024. The shorter peak spacing sometimes kept several peaks even with only one input. We needed a way to check the mixture directly.

We then used those two deployments to develop [a cancellation rule](../../experiments/ble-missing-middle/cancel-plan.md). Learn how each train sounds across the four hydrophones from its flanking clicks. Subtract the first pattern on two disjoint pairs of sensors. Do the residuals agree with the second? Require agreement both ways. We fixed the rule before opening the two test deployments' click files or sound.

| Both contributions at 0–3 ms | 2 ms peak picker | Hidden channel | Cancellation | Wrong B from another block |
| --- | ---: | ---: | ---: | ---: |
| [Northeast Channel](../../SOURCES.md#s-aeon-aeon-recordings), 13 file pairs | 24/1,248 | 207/1,248 | **1,053/1,248** | 2/1,248 |
| [Virginia Canyons](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), 7 file pairs | 21/672 | 299/672 | **662/672** | 24/672 |

These are **160 pairs of clicks**, each tested 12 ways. Both deployments passed the planned overlap check. Cancellation gave zero positives on the four primary controls with one input, noise or a same-direction delayed copy. It requires the approximate midpoint and both pairs of flanks. The peak picker has to estimate two times and bearings. [Results by block and controls](../../experiments/ble-missing-middle/mixtures.md#second-test-with-cancellation) · [Commands and credits](../../experiments/ble-missing-middle/replay-mixtures.md).

**Use the flag to review a proposed overlap.** Moving the window just 4 ms cut recovery to 22–27%. When we tried all eligible substitutes for B, at least one wrong template passed in about 35% of settings. A second path from the same emitter could also pass. On the original 11 Blake cases under 4 ms, cancellation flagged ten, including the three found by the 2 ms picker. Case 22 also passed with a deliberately altered template. [These checks](../../experiments/ble-missing-middle/mixtures.md#what-this-tells-us-about-blake) cannot tell which natural cases really included two clicks.

A [separate fourth-channel test](../failed/ble-folded-returns.md) on constructed overlaps at Blake accepted 20/22 two-track mixtures and 12/22 possible returns. At most one of 44 one-input trials passed in any control. A delayed copy taking the original path misses an important alternative.

**Check the ends of tracks separately.** [@abarsegov's matched challenge](../../experiments/ble-missing-middle/mixtures.md#what-if-there-is-no-following-mark) used earlier exemplars and a search for the midpoint. Recovery was lower before a gap than on continuing tracks at both Blake and Savannah. A missed overlap just before a gap offers weak evidence of a true pause.

## Limits and next test

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, ADEON, NOAA NCEI. [Inputs, credit and checksums](../../experiments/ble-missing-middle/README.md#provenance). The panel covers 28 October to 16 November 2019. Matched dates are 30–31 October and 1, 2, 5 and 11 November. The day label on 384 is uncertain on 11 November. Dropping that case leaves 21 vs 6 gaps and 1 → 12 waveform successes in 23 comparisons.

The same animals and reflected paths may recur. A direction is local to a recorder, and a track can join or split sources. No Blake caller, recipient, species or direct path was verified. The [listener question](listener-summary.md) needs separate evidence. Two implementations by the same agent agreed on all 90 natural comparisons, including shifted controls. Separate Sol implementations checked the mixture decisions. These experiments reuse archived recordings. New combinations of recordings do not establish biological replication.

The next test needs a fresh pair of simultaneous four-channel recordings. Freeze the same comparison, retain the 30-match minimum and independently score isolated single clicks alongside overlaps to measure extra false directions. For the echo check, retain all plausible pulse times and measure array pose independently. Until then, flag close projected arrivals for waveform review before scoring a pause. A global change to the detector would need a separate error estimate.
