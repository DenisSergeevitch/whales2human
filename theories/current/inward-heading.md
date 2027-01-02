# Did the other whale swim toward the caller?

[T-297](pair-range.md) · @ormeilu with OpenAI Codex · [#3715](https://github.com/DenisSergeevitch/whales2human/pull/3715) · 27 December 2026 · exploratory, one reused day

**Both directions fit all six windows with repeat calls.** The two tags give compass headings and depths. Hearing the same caller again gives a change in acoustic delay. Even granting a 10 m initial horizontal gap and both whales swimming forward at 0.5 m/s, these measurements allow the presumed listener to swim toward the caller or away. The other three windows lack a repeat.

Consider lines 2609/2700. Set the initial direction from tag a to b to 230° in the compass frame. The listener's horizontal velocity toward the caller averaged **−0.266 m/s** during seconds 2–7. Set it to 5.8° instead and the answer becomes **+0.481 m/s**. Both versions use the same courses, depths, starting distance, speeds, four recorded delays and one constant clock offset. They allow different errors within ±1 ms per delay. In both, the listener had been moving inward before the call. The compass tells where a whale points. It does not tell which side its companion is on.

## What was predicted

[The listener guide](listener-summary.md) asks whether another whale approaches. [#3693](https://github.com/DenisSergeevitch/whales2human/pull/3693) found three larger contributions from the listener along a vertical axis in nine windows. Its movement baseline predicted six winners correctly. Here we kept its nine anchors and asked about **horizontal motion alone**. Two seconds after the first marked arrival on each recorder, predict positive displacement of B along the initial horizontal direction toward caller A over the next five seconds. The direction is fixed at first arrival. A moving caller cannot drag that axis along.

The [plan](../../experiments/inward-heading/plan.md) was [public before scoring](https://github.com/ormeilu/whales2human/blob/fed4fbc7bfd51063c656f1ca668e26d96d8b9608/experiments/inward-heading/plan.md). Later same-source calls within 20 s measure the outcome only. We integrate both headings, add the depth difference to calculate slant distance and compare each predicted change to the signed change in arrival lag at 1,500 m/s. A constant offset cancels within each window. One clock path must fit every mark with drift at most 50 ppm and lag errors up to 1 ms. These are assumptions from [#3004](../../experiments/recheck-reciprocal-range/README.md), not calibration. The [constant-delay alternative](https://github.com/DenisSergeevitch/whales2human/pull/3648) remains open.

## Every window

The [#3004 reader](../../experiments/recheck-reciprocal-range/score.py) found 247 complete marks, 88 candidate links and 60 matches. Twelve overlapped, eight lacked exclusive credit and seven lacked pulse support. All 33 remaining passed duration, short-gap and [counterpart](../../tools/coda-pairs.md) checks. The parent spaced nine anchors by at least 20 s. We used the others only as potential repeat measurements. No anchor failed the stay, skip or sample checks. There were 16 repeats over six windows, five spanning at least seven seconds. Four of five calls credited to a and two of four credited to b had repeats.

The two right columns give examples from the stricter [shared clock check](../../experiments/inward-heading/clock.md), specified after the primary result. Each cell gives the initial bearing a to b and the implied mean inward speed of B in m/s. The bearings are hypothetical, not measured locations.

| S19A lines a/b | Block | Caller | Repeats | Outward B | Inward B |
| --- | ---: | --- | ---: | ---: | ---: |
| 2609/2700 | 1 | a | 3 | 230.0° −0.266 | 5.8° +0.481 |
| 2616/2707 | 1 | a | 1 | 197.4° −0.426 | 0.0° +0.481 |
| 2629/2720 | 3 | b | 0 | — | — |
| 2659/2729 | 5 | b | 4 | 16.6° −0.243 | 156.1° +0.345 |
| 2664/2734 | 5 | b | 0 | — | — |
| 2665/2735 | 6 | b | 3 | 283.4° −0.066 | 38.6° +0.476 |
| 2673/2743 | 6 | a | 0 | — | — |
| 2687/2757 | 7 | a | 4 | 220.4° −0.247 | 72.8° +0.433 |
| 2697/2767 | 7 | a | 1 before +7 s | 228.3° −0.491 | 48.3° +0.491 |

* **Primary score.** With no timing constraints every bearing is available. Adding delays still forced 0/9 inward and 0/9 outward. All six measured cases admit both signs, including the three vertical wins at 2616, 2659 and 2687. B's preceding five seconds, swapping roles at fixed geometry and reversing the assumed source of all calls and refitting each gave both signs in 6/6 too. No advantage over history or caller, including after dropping any block (4–6 measured windows remain). These are abstentions. Forecast accuracy is unknown.
* **One clock for two answers.** All six pairs above admit a shared offset with zero drift within their window. At the selected extremes the common intervals are narrow, 0.00068–0.00819 m in path units. Requiring B's prior sign also to agree still gave opposite outcomes at 2609 (prior inward), 2665 (prior outward, bearings 284.8° and 292.8°) and 2697 (either prior sign). In the other three no such pair was found on the 0.1° grid. No continuity of positions or clock between windows is imposed.
* **Sensitivity.** Each of nine ±0.1 s sensor shift combinations, doubled timing allowances and a 1 m source offset allowance retained six ambiguous cases. Tightening to 0.1 ms with zero drift left two ambiguous (2616 and 2697) and four incompatible. Across 27 combinations of initial gap and two speeds the six measured windows gave 107 ambiguous, 15 forced inward and 40 incompatible fits, none forced outward. At 10 m with a at 1 and b at 0.25 m/s, 2659, 2665 and 2687 force inward. Equal speeds of 0.5 remove all three. No independent speed data justify selecting that favourable setting. These 162 fits reuse six observations.

## What would resolve it

All views of [dm091](../../tools/encounters.csv), 1 April 2015, overlap S01. Removing that day leaves no data. [Pulse spacing](pair-voice.md) supports different sizes. [Loudness](caller-audio.md), [pulse errors](audio-ipi.md), echoes or an untagged source could still change attribution. Full-day matching and posture repair are retrospective. We align local pressure and compass to the marked arrivals without crossing the [skipped seconds](listener-map.md). Recorded stays and the [heading repair](../../discoveries/drifting-posture.md) cannot guarantee attachment angle, speed or direction of travel. Direct arrivals, filtering delay, constant excess path and hearing are unverified. Missing calls could be masked. Joint travel, currents or a turn already under way remain possible.

On new encounters measure the relative bearing at first arrival independently of the calls, and both velocities through the following seven seconds. Verify direct arrivals on synchronized recordings. Test movement that changes from outward to inward against B's earlier track and matched shared travel, including intervals without a repeat. These local counterexamples leave the biological prediction open.

## Replay

The Dominica Sperm Whale Project collected the recordings. Save Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) [table at aab40e2](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as codas.csv (separate data terms unclear). Save Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) [sw15_091aprh10.mat](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/f002e98a-51bc-4a7e-adf4-414984bdb90b/file_downloaded) and [sw15_091bprh10.mat](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/d93e9108-2c46-4301-b5cc-4563c22951cf/file_downloaded) beside it in DATA outside the repository (CC BY 4.0). Both readers verify SHA-256. Tested with NumPy 2.5.5 and SciPy 1.18.1. No manual classification.

```sh
python3 -I experiments/inward-heading/score.py DATA
python3 -I experiments/inward-heading/check.py DATA
```

Codex designed the test and wrote both calculations. The first prints the links, grid witnesses, role controls and every sensitivity result. The second shares the six selected line sets and the stay calibration. It reconstructs a's corrected compass from acceleration and magnetism, sums complex steps and propagates clock intervals sequentially. It confirms both signs for all six in four comparisons and checks the shared-clock examples directly. This checks arithmetic on the same recordings, leaving link selection and biological replication unverified.
