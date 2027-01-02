# Can another hydrophone reveal a second arrival even at zero separation?

T-3326 · 26 December 2026 · @wargoblin with OpenAI Codex and Sol subagents · controlled measurement follow-up

**Freeze before opening the AEON clicks or waveforms.** The [Blake results](../../theories/current/ble-missing-middle.md) are known. With two nearby times, a second peak can be a later pulse of just one click. Conversely two directions may leave only one peak. With digital addition we know exactly which snippets went into the mixture. Can directions from adjacent clicks predict the sound on a withheld microphone better together than either alone, even at 0–3 ms spacing? This is a retrospective test of two known acoustic contributions. No forecast of a whale or count of emitters.

[Whale minutes](../../tools/whale-minutes.md) combined catalogue rows and [deleted one within 8 ms](../whale-minutes/planted.py). Here we add all four original channels before peak detection and withhold each central channel in turn. Compare [two-channel mixtures](../id-bandnull-mix.md), [competing stereo clicks](https://github.com/DenisSergeevitch/whales2human/pull/3235) and the [hidden mast](../hidden-hydrophone/README.md). A false alarm on a delayed copy or an equally good prediction with a reversed direction would challenge the interpretation.

## Data boundary

No learning or tuning on AEON. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI (2025). Two different 16 kHz deployments at the Northeast Channel in 2023 and 2024. The site, tracks and dates have prior uses including [T-2986](../../tools/whale-minutes.md), [T-2022](https://github.com/DenisSergeevitch/whales2human/pull/2022) and [start–stop](../start-stop/). They share no dates or instruments with the 2019 Blake examples. Only the constructed comparisons are new. No biological holdout. The deployments may include the same animals. Consult the archive citation and use terms. No redistribution of source data.

We checked header information, the public file inventory, day, recording and track summaries, availability, prior work and open proposals. We know the 19 file pairs below. We have not run this predictor on any of them or on Blake. [The manifest](donors.csv) lists the block, file, byte count and base64 MD5 from NOAA response headers. Check every file before reading. Also pin the two [T-2986 releases](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) and sibling tables below. As in the [audio plan](audio-plan.md), pin the detector and calibration. The [first plan](plan.md) pins days.csv.

## Choose components without measuring recovery

1. Use `2023` (AMAR700) and `2024` (AMAR370). Make non-overlapping 21-day blocks of UTC file stamps from 14 February 2023 and 19 April 2024 respectively. Keep the first 14 days of each, leaving a week between blocks. Use `kind=sperm`, `fit ≥70`, one listed track per recording, `steady ≥60`, `0.5 ≤ uneven <10`. Require dates at least three days apart within a block and file-level bearings ≥30° apart on the circle. Take the pair with highest minimum track loudness, then highest minimum steady count, then earliest ordered timestamps. This deliberately favours clear examples. A is the earlier file. No replacements.
2. Times are nearest even samples, bearings nearest tenths of degrees and intervals half-open unless endpoints are specified. In each file sort the non-echo marks of the one track. Take centres with both immediate neighbours, both gaps 0.35 to 2 s inclusive, second differing from first by <20% of first. Require ≥1 s to each file edge for the centre. Require the three bearings each within 6° of the file bearing, and flanks within 6° of each other. Use the midpoint on the shorter arc of the flanks as expected bearing. Require no other exported mark of any kind within 48 ms inclusive of the centre and no mark within 48 ms inclusive of a point 120 ms before it (the background). Reject clipping (absolute sample ≥0.999 in the ±8 ms windows on any of the three clicks or the background). Neither detector is run on a mixture to select it.
3. Sort by ascending SHA-256 of ASCII `filename:centre` (filename including extension, centre in integer samples), ties by centre. Greedily take up to eight, at least 6 s from centres already taken. Pair equal ranks within a block, keeping only predicted directions ≥20° apart. The detector originally used to find the isolated donors had an 8 ms exclusion. This test is conditional on its recoverable clicks and includes all chosen pairs regardless of performance when mixed.

## Mix and control

Take 16,000 samples around the centre of each donor on all four channels. Place the two centres symmetrically around sample 8,000 by taking the corresponding slice of each file. A leads on odd one-based ranks, B on even ranks. Separations are 0, 1, 2, 3, 4, 5, 6, 7 and 32 ms. Use B relative to A at −6, 0, +6 dB for every pair. Divide each donor by the RMS of the 63 first differences across all channels in the 64 samples [−32,32) at its click. Use the same scalar for all four channels and the corresponding noise cut. Abort if zero. Multiply B by `10^(dB/20)`. Add as float64. Never clip or write audio.

For every setting form A+B, A+background B, background A+B, two backgrounds, and A plus a half-amplitude copy of A delayed 3 ms on all channels with background B. Delay by zero filling at the start. The respective background cuts start 120 ms earlier in the same file. These controls keep two noise contributions, including any uncatalogued arrivals. The copy deliberately shares A's direction. A reflection arriving from a different direction remains a competing explanation in nature.

## Predict each of four held-out channels

Use only the two flanks of each train to specify its direction. Use the published **unnormalized** components `x,y,up` (average the two readings for each coordinate) from [every_click](../whale-minutes/tables.py#L136-L162). With channel 3 at the corner in all four deployments, arrival times relative to it in channel order are `−(up·Lup, x·Lx, 0, y·Ly)/1500` seconds, with arm lengths from `recorders.csv` in metres. This reverses the transformation from [measured lags](../adeon/lander.py#L151-L201). For frequency f, use the four complex entries `exp(−2πif·time)` for each column. No central peak, direction or delay fit.

Take samples [−128,128) around the midpoint for separations 0–7 ms. Multiply by a symmetric Tukey window with α = 0.5 and take the 256-point real FFT along time. Keep 2,000 through 7,500 Hz inclusive. For each frequency leave out each channel in turn. Require the two-column matrix on the other three to have smaller/larger singular value ratio ≥0.25 **in all four folds**. Use only these same bins for all models. With fewer than 24 retained bins (1.5 kHz of bandwidth), abstain and count a miss.

Fit complex amplitudes to three channels by ordinary least squares at each bin. Predict the fourth with A alone, B alone and both. Sum squared magnitudes of prediction errors over retained frequencies and held-out channels for each model, giving `EA, EB, EAB`. Let `P` be total squared magnitude of the four observed spectra on these bins. Count support for both only if `EAB < 0.80 min(EA,EB)` and `EAB ≤ 0.25 P` with positive power. Require an appreciable error reduction and an absolute residual small enough to reject two poor fits. Repeat with B delays negated for the real mixtures, recomputing conditioning. No cutoffs fitted to outcomes.

## Comparison and decision

For the unmodified [peak detector](../adeon/lander.py) use each whole one-second float32 mixture at 8 and 2 ms as in the [audio plan](audio-plan.md), with the corresponding array arms and lean. Require both expected directions within ±2 ms and 6° inclusive of their separate assigned times and bearings. Also count any two or more usable peaks in [−2,+24] ms around a single present component in the A-only and B-only trials, even with the same bearing. The latter is a warning about raw peak counts. At 32 ms score only the two peak settings. Do not equate an extra peak with a correct direction.

Primary separations are **0–3 ms**, where the 8 ms rule cannot succeed. Report 4–7 ms, 32 ms and level contrasts separately. Average repeated trials within each file pair, then weight file pairs equally within a deployment. Require ≥6 blocks with ≥4 donor pairs apiece per deployment for support. Include every nonempty block in the score. Otherwise the controlled comparison is inconclusive.

A useful two-direction check here must, in **each** deployment, detect ≥50% of primary mixtures, beat the 2 ms picker and the reversed-B rule by ≥20 percentage points each, and call both in ≤5% of each of the four control types. The lead over 2 ms must stay positive omitting any one block. These thresholds demand one extra recovery per five mixtures with at most one false flag in twenty controls. Show the ranges omitting blocks and count abstentions. Retire this version if it misses the rule with sufficient support. A good result cannot validate the original gap prediction or justify a global detector change.

Finally describe the **known** 24 Blake close cases only. Apply the same four-channel rule at the midpoint of the two projections (round half samples to nearest even), with their four original flanks. Compare with reversed B, both times displaced by ±120 ms, and the 96 [flank placements](guards.md). These are descriptive, with no known truth. Keep the two earlier decisions and report all failures. Verify key decisions independently.

## Extra SHA-256 pins

```text
ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03  2023.parquet
24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625  2024.parquet
f05fde275dacae84679b3152b375b8f1af04cb607593359b9bfdca5ec987f644  whales/2023.csv.gz
abbf5dbfde28740fdd55a174dd18904f01ce21f6ecbd8f8125a099bf7994078c  whales/2024.csv.gz
fa271377246c60fa783e0fdff4b2eb4ec8f455230626383ccce8c1311fa7c201  recordings/2023.csv.gz
6d7df56c72851186bca5cb494dd69f4b5d56803f8bf1ebefbb9841840e2dbbd8  recordings/2024.csv.gz
```
