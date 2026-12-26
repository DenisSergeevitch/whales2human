# T-2110 · Can early buoy delays support source labels 30 seconds later?

@SeiOkami with OpenAI Codex. Exploratory audit of spent recordings, frozen before reading the click rows or calculating results.

## Question

The putative source A is a whale emitting regular search clicks. T-2110 labels detections on a four-channel reference buoy by their local arrival-delay trajectory. Other buoys may detect the same emissions on independent acoustic paths. If a label continues to denote a spatially coherent source, inter-buoy delays estimated from its early clicks should support its later clicks more often than clicks assigned to another active label in the very same late window. A local path change, track split or switch, or source movement can erode that margin. Repeating a regular interval, coincident sources, reflections, clock drift, or sparse partner detections can create or erase an apparent link. There is no designated animal recipient or behavioral prediction here. The receivers are buoys and the outcome is acoustic matching.

The closest study is [T-2110, PR #2110](https://github.com/DenisSergeevitch/whales2human/pull/2110), which used whole-track partner offsets for its range and feature-transfer checks and screened resolved fixed-lag echoes in S10. This audit tests fixed **prior-only** offsets against two controls on the same later clicks. [T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) used overlapping S09 dates to forecast pace changes and documented sparse four-buoy tracking. [T-2942](https://github.com/DenisSergeevitch/whales2human/pull/2942) matched separately formed bottom-array trains with an intermediate sensor; [#2908](https://github.com/DenisSergeevitch/whales2human/pull/2908) scores direction switches, and [#2448](https://github.com/DenisSergeevitch/whales2human/pull/2448) predicts a competing-track transition. The added observation is a difference in late partner-arrival support between coactive reference-buoy labels when only their early rows can determine the match rule.

## Frozen rule

1. Use the six disjoint 40 s blocks in each 240 s slice. Local click times are integer sample indices at 100 kHz on the archive-aligned slice clock. Use reference clicks in block seconds [0, 10) for fitting and [30, 40) for the readout. The decision is at second 12, giving up to 2 s for early remote arrivals. Count only complete windows, remove marks predicted outside the slice with their full matching tolerance, and report the exclusions. Use the early navigation samples to gate physically eligible signed partner offsets by the maximum baseline divided by 1474.5 m/s plus 5 ms. Skip a geometry with unavailable early navigation or an allowance above 2 s. No position or arrival data after the decision may choose a label or an offset.
2. For each early reference label with at least five clicks and each partner, form 4 ms offset bins from physically eligible signed differences based on partner samples before the decision. For occupied bin centers count maximum-cardinality one-to-one matches within 8 ms. Rank by match count, absolute bin center, then signed bin center. Require five matches and a lead of at least two over every occupied mode more than 16 ms away. Report insufficient or competing modes. At least two shared usable partner buoys are required for an ordered anchor/rival pair. Select the pair by common usable-buoy count, minimum early support count across its two labels summed on those buoys, then ascending label IDs. Orient it with the label with greater total early support as anchor, using the lower label ID on ties. This makes the rival eligible in the early period and keeps it under the same late conditions. Use the anchor's offsets for both late labels and keep all shared usable buoys.
3. A testable block requires at least five late reference clicks per selected label. Trim both streams to the first common number of clicks after edge exclusions, per buoy. Under the same anchor offset, both labels compete in one sorted maximum-cardinality one-to-one match to partner detections, within 8 ms. When predicted reference arrivals from distinct labels are within 16 ms of each other, remove both sides of that collision from support and keep their slots in the denominators as unresolved. Refit nothing. In the false-link control, circularly shift the partner detections by +7.3 s and +13.7 s within each 240 s slice and replay the **same** predictions, admissible slots and allocation. Average the two shifted anchor fractions. Exclusions before the decision and loss of late coverage are reported separately. A missed match is never evidence of silence or evidence of a distinct animal.
4. The scores are fractions of late clicks matched for the same label, the rival, and the shifted anchor. Average buoys within block and blocks within date before taking equal-date means. Report the full set of block counts, per-date scores and coverage reasons. A descriptive continuity margin requires at least six supported dates, same-label recovery above both controls by at least 0.15, and each leave-one-date-out margin above zero. The 0.15 margin corresponds to about one extra match per seven predicted clicks. Report the range of date-deletion margins and a conservative grouping that joins dates less than 48 hours apart. Rerun late matching at 4 ms and 12 ms tolerances with collision guards twice the tolerance, retaining the frozen offsets. Also perturb all frozen offsets in the late readout by ±4 ms individually as common signed scenarios. Report primary and perturbed denominators. A control matching almost as often as the anchor undermines usable continuity evidence for this design. Too few testable blocks or dates make the audit inconclusive even if individual examples favor one label.

Partner detections are existing derived single-channel peak picks. The archive clock and navigation enable timing checks, but the tables cannot verify clock alignment, all missed or reflected paths, or waveform-level direct arrivals. Shared clock or path errors, range drift and different whales on nearly the same ray can survive. No translation progress check can pass from this conditional audit. A held source-identification claim would require new recordings with independently identified sources and verified paths.

## Inputs and prior exposure

Reuse [S09 WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), Rychen et al. (2026), ETH Zurich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reference labels and detections, partner detections, and rounded 1 Hz buoy navigation are the published T-2110 extract by @rskvazh. Use only the following inputs under `experiments/s09-wideband-rows/`, read by Git from `8f90e2d502a94403471a2b97830e937c86f29dc1`. Verify SHA-256 before parsing. Release only code and allowed summary counts or locators, no raw audio, waveforms or source coordinates.

```text
d5ddf77cef866ef14800209929520f9fafe1c29444ead4030496b0a35f622393  dates_meta.json
31a40d56b32a11ebc5ddd476d45c10b73e4ae3c680e6e603ec7c4f770f1a5189  sw_clicks_2023a.csv.gz
4bb052023f6b64ec977fb8b0777435b62c541fde84ab25afa52dbb1a3b8d1d93  sw_clicks_2023b.csv.gz
9a1e52806febf5c70108b9288beb9cb9df9509664abb495e1dc3bff181ec2800  sw_clicks_2023c.csv.gz
42aa383c59bb7dc1d8413824da18145d08c9ee5bf7e52dc33800495c1268ed93  sw_clicks_2024.csv.gz
3ede5c47eef0669ebd9e24e0cc9bce4d406be13783e323b5609ef1f9edd610c5  partner_timestamps.csv.gz
489ce5cc0271c3d04eb57cbd2c9e3f7526505184b3488dc190592afe1c47e315  buoy_tracks.csv.gz
```

Groups include all buoy views from one date together: 2023-11-30, 12-01, 12-03, 12-07, 12-11, 12-14, 12-18, 12-19, 12-22, 12-24, 12-28, 12-29, 2024-01-01, 01-02, 01-04, 01-05, 01-08, 01-11 and 01-12. T-2110 used these slices. Fourteen dates appeared in T-1030 (seven overlapping elapsed-time slices) and eighteen in T-85. All 19 dates appear in prior manifests. T-2110's published score and tracker details were already known. The 2023-12-15 development date is excluded as in T-2110. No reserved or fresh groups enter the audit.

## Replay and verification

Run from the repository root after implementation.

```sh
python -I experiments/recheck-s09-source-continuity/score.py
python -I experiments/recheck-s09-source-continuity/check.py
```

Both commands read the pinned inputs offline. The check independently recounts the late one-to-one matches and date statistics, verifies that changing late rows cannot affect early choices, and uses deterministic synthetic cases for a known continuation, alias and no-coverage block.
