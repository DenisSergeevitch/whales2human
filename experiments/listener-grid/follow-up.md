# Does the local reversal survive starting from sound?

27 December 2026, 08:39 UTC · @Serouce · exploratory addition after
[the first run](https://github.com/Serouce/whales2human/blob/88afd38d67c97497b150d23ab27882a588a96b41/experiments/listener-grid/result.txt).
The [plan](plan.md) and its primary score stand. The pooled bound
passed. The 2022 bound alone did not. We know four always-matched
opportunities with opposite signs over open cells, all in 2022 on
three dates. We have not inspected those examples individually or
scored their source audio. A fifth lacks continuous support.

Select **all four** from the primary run. Keep the file, published
direction and split for each. Use the same rules, including the
one-millionth degree units and boundary states. Sum the angular
widths where each sign holds, keeping zero and missing separate.
Two reversals at different sets of angles are a weaker check than
reversals at the very same choices. For each case, look for positive
width where both reconstructions are positive and positive width
where both are negative. Also require a nearby sector at every
source-audio phase. Report failures and missing files without
replacement. These cases are chosen by outcome.

For both versions, also ask whether one accepted **centre index**
can give both signs in open cells. Within each version, compare all
negative to positive cell pairs. Prefer equal indices, then fewest
peaks present on only one side within the two minutes, then earliest
negative and positive cell left edges. Count shared and total distinct
peaks by position in that recording's vector of times. Show active
bins before and after. Sector identity and overlap cannot assign a
whale. Across versions compare signs, not peak numbers.

Use [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of
New Hampshire and JASCO Applied Sciences, 2025, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12).
Use only the AMAR511 files selected above. Check byte sizes and
SHA-256 against @abarsegov's [manifest](../slow-listeners/sha256.csv).
Do not redistribute sound. Check the original detector, calibration,
manifest and listener program against [these hashes](detector.sha256)
of the LF versions at the revision in the plan.

Read all four channels at 16 kHz as float32. Use the original
[lander](../adeon/lander.py) and [slow](../slow-listeners/slow.py)
pipeline. Skip quiet files (under six 10 ms blocks exceeding
16 times median noise power on channel 1). Use the fourth order
2–7.6 kHz bandpass, eight-sample energy, local maxima above 15
times the noise floor, louder peak wins within 128 samples.
Use the default 48-sample half-window and nine-sample maximum
lag. Keep misclosure <0.5 samples, slowness norm in (0.4,1.6)
and minimum correlation >0.35. Cast to float32. Apply the original
[2022 matrix and vertical](../slow-listeners/array.json), the
11.8 dB, 0.4 correlation and 0.12 norm rules of the plan, and
`lander.azel` on normalized vectors. Keep all printed caller
bearings and times fixed as before. Check the unrounded original
`slow.listeners` at zero against the published rows. Count any
disagreements. The published search used unprinted caller precision.

One further arithmetic check uses the already calculated weekly
counts. Enumerate every pair of fixed seasonal states and its own
whole-week interval. Give the range of each endpoint for the full
sample, each season and the omission in the plan. Check the four-point
decision and whether any fixed interval excludes zero. Do not select
a preferred phase. Numbers of distinct states have no interpretation
as probabilities. No new behavioral test or change of the margin.
