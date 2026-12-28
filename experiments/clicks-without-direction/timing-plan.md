# Which part of the reading has to be in time?

26 December 2026 · T-3557 · @EugenDeSavoyen with OpenAI Codex · **after** the [first scores](output.txt), before this diagnostic

The [initial plan](plan.md) stands. With a new fit per reading, vector, direction and length scored 65.26%, 62.38% and 55.46% for order. The length criterion failed on single-date deletions. The three list scores were 67.72%, 64.55% and 56.16%. Neither reduced reading reached the list threshold. Both are different tasks from identifying a caller. The two length predictions failed even if the following works.

One possibility is that the full decoder values the **timing** of length changes. Another is that scaling the direction changes the weighting of noisy measurements, even with no precise timing information. [T-2648](../click-imprint/bands.md) displaced frequency bands. We displace length and direction separately, holding the original vector template fixed. Use every previously scored O full reversal and P list choice on the four complete dates, no new data. Exclude 078 from this follow-up since 078b had no early blocks.

## Fixed-template comparisons

All inputs, checks, clocks, block rules, calibration halves, scoring, ties and aggregation from the [first plan](plan.md) apply. Keep the **original A fit**, including its normalization, unchanged. No calibration on perturbed inputs. On native samples write A = r u for its length r and unit vector u. For each k = ±2, ±4, ±6, ±8, ±10, ±12, ±14 and ±16 seconds, take j = fs × k samples (exact integers on both grids). Form these series **before** second differences and interpolation.

| Reading at sample i | What stays aligned |
| --- | --- |
| A[i] | Both |
| u[i] | Direction, length fixed to one |
| r[i+j] u[i] | Direction, timing of length disturbed |
| r[i] u[i+j] | Length, timing of direction disturbed |
| A[i+j] | Neither |

Use the same k on both tags and on both candidate orders. Read only the original marked times and their reversal for O, the listed train on both sensors for P. No wrap or padding at a record edge or the 091a skip, no interpolation across missing values. Stop if support fails or the intact votes disagree with the original. Average **accuracy** over the 16 shifts within each test. Give all shift scores overall, each date's means, gains and the range of gains on omitting each single date. Also give paired counts of wins lost and recovered against unit direction at the fixed weights. Independently check the choices by forming each shifted stencil locally.

Describe a consistent extra contribution from timed lengths to a task only when intact beats **both** unit length and the mean of displaced lengths by at least 1 percentage point overall (one extra win in 100), both gains stay positive on every date omission and intact beats displaced lengths on at least 3/4 of dates. Apply the same one-point and sign rules for a greater cost of displacing direction than length, using the single contrast between these two disturbed readings. Shifting both should remove the advantage. If either all-shift mean with both moved exceeds 55%, flag that task's timing control as failed. Display losses as well as improvements. These are exploratory checks of a decoder on used data. Breaking the relationship between length and direction may itself spoil scores. A timed contribution need not be independent of direction or due to the whale's production.

## Can pure turns before sampling produce a length cue?

An existence check only, with no attempt to model a real instrument. Use NumPy default_rng(3557), 96 trains of 48 marks at 10 Hz. First mark at 24+80i seconds, remaining gaps independent uniform [0.35,0.75) s in row order, i=0…95. Use 7,680 seconds. At the nearest sample to each mark (round even) let r=0.99, elsewhere r=1. Compare a true reduction along x to averaging two unit vectors (r, ±sqrt(1−r²), 0) within that same sample. Each unit vector can result from rotating (1,0,0) about a constant z field. Compare observed lengths before and after averaging. Use the same scalar decoder and reversal as O, first 48 trains train, last 48 test, including ±17 s controls. Constant length gives identical alternatives and no fit. The two averaged starts of the calculation must coincide to 10⁻¹², yield identical decisions and beat the mean shifted control by ≥10 points for this illustration to work. A failure limits the illustration. Neither the turning rate nor the filter is a field estimate.

Run `python -I experiments/clicks-without-direction/timing.py D/clall.txt D/S06` with the same files as before. Only this diagnostic and its mathematical example are new.
