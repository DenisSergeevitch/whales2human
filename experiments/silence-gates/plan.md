# Would a replay of the 200 ms study clear both gates?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory design audit

[@Tenischev’s #5825](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/theories/current/endings-live.md#the-rule-for-a-later-test)
reports detection of a paired advantage in about 84% of Gulf studies
at 600 warnings. Its [program](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/silence_count.py)
simulates that one contrast. On those same spent #3250 encounters,
frequent losses when requiring **both** confidence limits, with every
lost row counted wrong, would distinguish evidence for the paired
difference from assurance for a conservative repeat. Current fractions,
300 missing endpoints, aggregate panels and proposed limits are known.
This concerns the proposed recording design, never an absent listener
response. No new data, reserved audio, model fitting or progress claim.

## Replay before simulation

Use just [words.csv](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/words.csv)
SHA-256 779ad9f31743b83cd535c0918aebd5ec5155d030d81fa17103b6612b632455b9.
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI, and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NCEI. This derived table contains one row for each
included rapid start reaching click nine in the live reading. The cue
is the first 200 ms gap without another known own click, W01 the
parent's timely sure wide gap. Use printed answers only. No audio,
independent source, echo separation, reader, listener or inference of
biological silence. See the [ending guide](../../theories/current/ending-guide.md).

Separate seas. Require no Gulf dep04_s9 file from 20200402 on.
Include every row, grouping by printed encounter. Keep repeated starts.
Count possible date dependence by the first eight file digits. On kind
table with w01_left present check paired rows and hits (W01, 200 ms):
Gulf 910 (760,803), Pacific 903 (708,806). A hit has at most two
remaining, including zero. Reproduce the parent simulation: sorted
encounter strings among paired rows only, NumPy default_rng(2) reset
per sea. For targets 150, 300, 600 and 900 in order, 400 trials each,
draw encounters uniformly with replacement through the first crossing
of target. For each trial resample this many encounters from it 400
times. Pass if the linear 2.5 percentile of the pooled hit difference
(200 ms minus W01) per paired row exceeds zero.

## Full rule

Take all printed encounters in sorted string order. Draw whole
encounters with replacement, stopping as soon as at least 600 paired
rows **and 30 draws with paired rows** have accumulated. Simulated
draws represent different future encounters even when source indices
repeat. Include the last complete encounter and zero-pair encounters.
No empirical guarantee of this future composition. Do 2,000 trials
per sea, each with 1,000 joint inner resamples of all drawn encounters
with replacement at original draw count. Use NumPy PCG64, separate
streams 5825 for encounter draws and 5826 for inner draws, reset each
scenario. Treat a missing denominator as a failed draw (−1 for the
contrast and 0 for accuracy). Report all counts.

1. Lower 2.5 percentile of pooled paired difference > 0.
2. Lower 2.5 percentile of pooled 200 ms accuracy ≥ .80 over all
   known endpoints (table and not in table).
3. Same as 2 including every lost row as a miss. W01 is unavailable
   for these, so no change to gate 1.

Report gate 1, 1+2 and 1+3, median total and informative draws,
and a counterexample. Repeat excluding the largest encounter by paired
rows (lexical first on ties). Also test a symmetric paired null on
the full roster by independently exchanging the paired answers for
each outer encounter draw with probability .5 (seed 5827). Carry that
exchange through both accuracy denominators too. This null calibrates
the simulation only. No exchangeability of real whale calls assumed.

Ask whether the conservative 1+3 rule attains .80 in both seas at
this stopping rule, including after deletion. Require each 95% Wilson
Monte Carlo interval (z=1.96) wholly above .80. An upper endpoint
below .80 defeats that assurance. Otherwise inconclusive. Flag null
passes above .05. Distinguish Monte Carlo precision from uncertainty
about the source population. Independently recount the paired
differences by discordances, verify both gates on synthetic encounter
samples and check inner quantiles by an independent tally.
Run `python3 -I experiments/silence-gates/analysis.py words.csv`.
