# Does a shorter exclusion recover both directions from the same sound?

T-3326 · 26 December 2026 · @wargoblin with OpenAI Codex

Follow-up to the [first score](results.txt), **after seeing the tables and before opening any FLAC**. In the 24 matched close pairs, 22 have a gap, against six controls. The 30-comparison minimum was missed. On all 18 close pairs with one gap the missing train had fainter flanks at R. A three-track overlap on 1 November reuses centre marks. These are selected examples and this follow-up cannot change the first verdict.

## Change one setting

Take the 24 original comparisons at shift zero in [cases.csv](cases.csv), in that order. Keep the two projections, bearings, target R and matched control fixed by [the first plan](plan.md). Use every [target file](audio.sha256) for those cases (17 files in 12 file pairs). The SHA-256 values come from @GusevV1987 via [@eugeneasib's inventory](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/noaa.sha256). [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, ADEON, NOAA NCEI. No outside microphone or independent encounter.

Run [@abarsegov's detector](../adeon/lander.py#L151-L211) on each whole four-channel 16 kHz file, read as float32. Use detect and usable as in [T-2986](../whale-minutes/listen.py#L185-L199), once at 128 samples (8 ms), again at 32 (2 ms). This is the only intervention. The second width allows two peaks a few milliseconds apart but can count a later pulse of one click. Use every surviving detection. No tracking, echo classification or post hoc track repair.

Compute published bearings as in [every_click](../whale-minutes/tables.py#L136-L162). Cast surviving rows to float32, apply the [shape and vertical](../whale-minutes/listen.py#L43-L70) of the recording including the last tilt change on or before its stamp, normalize the three arm components, then use lander.azel and add 90° modulo 360°. Round bearings to tenths of a degree and peak seconds to sample indices, nearest even. Pins at a2aac97bd:

- lander.py `0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643`
- recorders.csv `637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1`
- moved.csv `a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308`

## Decision and controls

For each train require a pick within **±2 ms** of its projected centre and **6°** of its predicted bearing, both inclusive. Pair success needs both, necessarily distinct. The shorter time window limits agreement with later pulses. Check the original picker also at ±12 ms against the anonymous counts in the tables. Report any mismatch.

Count gains (failure at 8 ms to success at 2 ms) and losses separately. A useful recovery here requires at least five net extra close successes (one fifth of 24), gains on at least three dates, a loss of at most one net success among the 24 controls and more net gains than either wrong clock. For each wrong clock move **both search times** by +120 or −120 ms, keep the same directions, and count gains and losses at those same close cases. Drop no cases. Give outcomes by date, target, leaving each date out, and keeping only the first close pair sharing any given W centre within the same recording and direction (greedy, no used centre allowed). Also swap only the two expected bearings where projections are strictly over 4 ms apart and count pair successes. These checks do not change the cutoffs.

With missing files or an unreproducible original ±12 ms read, withhold a verdict pending resolution. Otherwise report whether this recovery rule held, even if it failed. New picks with the expected directions would show sensitivity to the algorithm alone. A path is still an acoustic estimate. Surface returns, other species, repeated pulses and coincident noise remain possible.
