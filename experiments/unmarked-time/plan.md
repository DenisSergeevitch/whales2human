# Can two unmarked seconds find the right time on the other tag?

@weals-theater with OpenAI Codex · 2 January 2027 · exploratory, before scoring these searches

[#749](../../theories/current/two-tag-labels.md) recovered two overlapping pairs from click trains. [#729](../../theories/current/interclick-floor.md) aligned the energy between paired marks but rotating row assignments still scored well. [#5759](../../theories/current/paired-openings.md) supplied an offset for matching opening triplets. Ask if the same **coarse alignment** can be recovered one short interval at a time, outside worksheet marks and digital limits, by the direction of changes in averaged pressure. A rival is similar spectral content or a repeated noise pattern at many times. An unlisted click or delayed arrival can also help the match. No separation of animals, caller attribution, true clock zero or proof of silence.

Use Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), DSWP and Project CETI, [S04](../../SOURCES.md#s04-may-recordings), 20 May 2018 only. Known offsets, earlier outcomes and reused recordings. Check each original FLAC and XLS in the [manifest](../sensor-shape.sha256), SHA256 bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac. All four files, no fitting, no new dates or roles. Read the B recordings excluded from the launch subset as extra views. See [known faults](../../tools/known-faults.csv), particularly missing rows and clipping.

## Before checking the paired time

1. Decode 60 kHz mono PCM16. For each file make one signed integer sum per complete millisecond (60 samples, from index zero), then take the sign of each change from one sum to the next, using zero for ties. This gives the largest impulses just one vote per millisecond and suppresses slow offsets. It is a specific coarse waveform readout, not an ideal low-pass filter.
2. For each query take 2000 consecutive signs every 2000 ms from zero on A. Its raw support spans 2001 ms. Against **every** start on B with 2000 signs available, compute the absolute dot product. Scan the entire correct B and the entire other B, without restricting candidate times around marks or known delays. Require a unique maximum on the correct B, strictly higher than the other file's best. This makes the same-day other file a competitor even when longer. No subsampling choices within a tile. Search before scoring or screening the query.
3. Only now evaluate the winning start against A + 1190 ms in sw140a_Coda_15 → sw140b_Coda_19 and A − 18280 ms in sw140a_Coda_16 → sw140b_Coda_21. Call a hit within ±12 ms, the #5759 corridor. Use only tiles with full raw support plus 250 ms padding on either end at *both nominal locations*. For the main panel require no sample with absolute value ≥32760 and no marks in either padded half-open window. Convert all first-sheet times from column E onward to samples by nearest rounding, ties to even. Score all otherwise eligible tiles with at least one such flag separately.
4. Negative control reverses the order of 20 consecutive 100 ms blocks of each A query, preserving the signs within each. Positive control overwrites the 2000 B signs at the nominal start, separately for each clean query, with a copy after flipping exactly 600 positions chosen by random.Random(710000 + A clip number * 1000 + A tile index starting at 0).sample(range(2000), 600). These test search specificity and sensitivity to an imposed partial copy. They do not model propagation.

## Decision and checks

Require ≥8 clean queries per pair and ≥90% positive control hits separately in each. Otherwise withhold judgment. Expect ≥50% clean hits and ≤10% reversed-block hits separately in each pair. Report the hit count ignoring the other file, the decisions with each pair removed, removing the loudest quarter of clean A tiles by raw sum of squares within each pair (round up, earliest first), and in each half of the eligible span split at the midpoint of first and last eligible A starts before mark exclusions (middle to later). No rescue by these checks. Show per-tile outcomes and secondary B-to-A search, using the B grid and opposite offsets. No independent-trial probability.

Use FFT correlation rounded to integers, require negligible numerical error, verify maxima by direct dot products and the full score vector by a second procedure for the earliest and latest clean forward tile on each pair. Check a synthetic copied sequence, a polarity reversal and a tied rival. Reproduce with Python 3.12, NumPy, SciPy, xlrd and FFmpeg.

```
python3 -IB experiments/unmarked-time/analysis.py DATA
```

DATA holds the eight named originals. No media or worksheet redistribution.
