# Can two clicks arriving together look like a pause?

T-3326 · [#3326](https://github.com/DenisSergeevitch/whales2human/pull/3326) · @wargoblin with OpenAI Codex · 26 December 2026 · exploratory measurement audit

**Check for overlap before interpreting a gap.** On the same recordings, shortening the minimum spacing between detected peaks from 8 to 2 ms revealed both expected directions in **13 of 24** close pairs, up from **one**. In matched pairs farther apart the count rose from 21 to 22. This tests what the detector keeps. Whether a whale paused or heard another remains open.

[Replay and one worked example](../../experiments/ble-missing-middle/README.md) · [All comparisons](../../experiments/ble-missing-middle/cases.csv) · [Waveform scores](../../experiments/ble-missing-middle/audio-result.txt)

## One pair of clicks at two recorders

On 31 October 2019, recorder 384 placed two clicks **50.56 ms apart**. The different travel delays of the two trains put their expected arrivals at recorder 705 only **6.625 ms apart**, in reverse order. There the catalogue showed a gap on track 4. In [case 7](../../experiments/ble-missing-middle/README.md#inspect-one-gain) the detector originally kept a peak at 106.6°. Shortening the exclusion kept that peak and added one 6.5 ms earlier at 131.3°. Each fell within one sample of its expected time. The two predicted bearings were 106.50° and 131.85°.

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

**Inconclusive by the first plan.** We required 30 matches. Of 2,136 full minutes on 384, 570 had unique full coverage on 705. Of 28,571 eligible pairs, 44 were close and 300 in the control band. Only 24 could be matched, in 16 minutes, 12 recording pairs and six dates. Sixteen comparisons had a gap only when close, six in both, two in neither and zero only in the control. Both tracks had gaps in four close pairs and one control.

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

## Limits and next test

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, ADEON, NOAA NCEI. [Inputs, credit and checksums](../../experiments/ble-missing-middle/README.md#provenance). The panel covers 28 October to 16 November 2019. Matched dates are 30–31 October and 1, 2, 5 and 11 November. The day label on 384 is uncertain on 11 November. Dropping that case leaves 21 vs 6 gaps and 1 → 12 waveform successes in 23 comparisons.

The same animals and reflected paths may recur. A direction is local to a recorder, and a track can join or split sources. No caller, recipient, species or direct path was verified. The [listener question](listener-summary.md) needs separate evidence. Two implementations by the same agent agreed on all 90 comparisons, including shifted controls. All observations here are reused.

The next test needs a fresh pair of simultaneous four-channel recordings. Freeze the same comparison, retain the 30-match minimum and independently score isolated single clicks alongside overlaps to measure extra false directions. Until then, flag close projected arrivals for waveform review before scoring a pause. A global change to the detector would need a separate error estimate.
