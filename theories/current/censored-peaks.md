# How far could a clipped peak move?

T-5759 · [#5886](https://github.com/DenisSergeevitch/whales2human/pull/5886) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory measurement audit

**All 64 near-limit marks kept their local time pick within 0.5 ms for every allowed hidden signal.** The limit held when allowing two and four times the ceiling. After scoring we found a simpler reason. Every competing window outside that tolerance was free of censored samples, so the same guarantee holds even without an upper bound in this clipping model. Finer timing can change.

[First plan](https://github.com/weals-theater/whales2human/blob/c460edc708528b1f1fd97a10e2490d7ded309152/experiments/censored-peaks/plan.md) · [Every count and example](../../experiments/censored-peaks/result.txt) · [Code](../../experiments/censored-peaks/analysis.py)

## One mark at a time

[#5759](paired-openings.md) lost two recovered interruptions when it dropped near-limit peaks from a continuous search. Here we ask a narrower question using each worksheet mark. If the true pressure was larger at samples near full scale, could that change which 0.4 ms stretch has the most energy in first differences? Search ±3 ms around each mark at 0.1 ms steps. Cap every sample reaching magnitude 32760 at that threshold. Each censored sample may have any higher magnitude up to the stated limit, independently but keeping its sign. Everything else stays fixed.

| File | Marks | Affected | Certified at either limit | New clipping controls | Certified controls | Controls that actually jumped >0.5 ms |
|---|---:|---:|---:|---:|---:|---:|
| A15 | 111 | 24 | 24 | 87 | 70 | 3 |
| B19 | 82 | 8 | 8 | 74 | 50 | 0 |
| A16 | 118 | 27 | 27 | 91 | 67 | 0 |
| B21 | 88 | 5 | 5 | 83 | 59 | 6 |

No marks fell outside the files or had zero energy support. Capping itself moved no pick among the 64 affected marks in 23 worksheet rows. Both pairs have 32 of 32 certified, exceeding 75%. Equal-row weighting, removing any file and restricting to the first three positions also give 100%, the last on 36 marks.

## Why a guarantee is possible

Capping can only shrink a difference between neighboring samples. Thus the recorded capped winner is at its lowest possible energy. A competing window more than 30 samples away uses a disjoint set of samples. Its highest possible energy is attained with every censored value at one endpoint of its range. This follows by convexity in one value at a time. A two-state recursion checks the best path through each window, with ties going to the earlier centre. Direct endpoint enumeration verified all 6,400 rival windows across both limits.

For controls we cut the ceiling to half the local maximum rounded up on each unaffected mark. The original signal then gives a known admissible reconstruction. Of 335 such controls, 246 were certified. Nine actually jumped farther than 0.5 ms on restoring the hidden samples. All nine were outside the certified set. A planted two-peak reversal and an isolated stable impulse also behaved as expected.

## Finer timing and scope

**Post hoc**, we simply measured the farthest centre touching a censored sample. A window without any cannot change energy and a capped winner cannot lose energy. This independent bound gives 64/64 within 30 samples, 63/64 within 24, 59/64 within 18 and 20/64 within 12. Doubling just one censored value moved the winner on five marks. For A15 row 4, column E, doubling the sample 21 positions after the mark moved the winning centre from the mark to 12 samples later (0.2 ms). These are possible reconstructions, not estimates of actual pressure.

This handles sample saturation alone. It cannot undo analog distortion, filtering, missing pulses or a wrong pulse choice. Two receivers and multiple clicks can accumulate errors. This does not validate the 0.5 ms spread of an entire triplet, recover either discarded interruption or resolve the [caller ambiguity](two-tag-labels.md).

## Replay

[Gubnitsky et al. (2025), DSWP and Project CETI, S04](../../SOURCES.md#s04-may-recordings), two already used clip pairs on 20 May 2018. Obtain sw140a_Coda_15, sw140a_Coda_16, sw140b_Coda_19 and sw140b_Coda_21, FLAC and XLS each. B views are additional to launch selection. File terms unclear, no redistribution. The [manifest](../../experiments/sensor-shape.sha256) pins all originals. See the [known faults](../../tools/known-faults.csv) for missing codas, clipping and label issues.

From the root run `python3 -IB experiments/censored-peaks/analysis.py DATA` with DATA holding those files, Python 3.12, NumPy 2.3.5, xlrd 2.0.1 and FFmpeg 7.1.6. A stronger test needs simultaneous unclipped and saturated channels with known gains.
