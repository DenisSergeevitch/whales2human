# T-730 · Lead order in mixtures

**At equal energy and a half-millisecond separation, two templates recovered
both orders in 100 of 115 constructed pairs versus 85 for the better single
template.** Inconclusive across dates.

[Plan](../../experiments/superposed-lead-plan.md) ·
[Replay](../../experiments/README.md#lead-order-in-mixtures) · [Gubnitsky et
al., S04](../../SOURCES.md#s04-may-recordings) ·
[#730](https://github.com/DenisSergeevitch/whales2human/pull/730)

## Test

Can two earlier templates identify which track peaks first when later clicks
overlap? [#587](https://github.com/DenisSergeevitch/whales2human/pull/587) split groups of marked clicks, [#665](https://github.com/DenisSergeevitch/whales2human/pull/665) tested delay errors and
[#677](https://github.com/DenisSergeevitch/whales2human/pull/677) compared stereo levels. Here the components and separation are
controlled. Use disjoint successive rows with starts at most three seconds
apart in one clip. Demean and normalize the two opening pulses of each row
over ±1 ms around their peaks. Superpose the second pulses at 30 samples
separation. Repeat with the order reversed. Use both first pulses as
templates after each mixture ends.

For each assignment add the peak absolute inner products between each
template and its assigned slot, allowing ±6 samples of jitter. Choose the
higher score. Require both swaps right per pair. Compare each template used
alone, controls 30 ms earlier and the actual components as templates. Seek
30 pairs per date, more than 60% both right and a lead over each single
template and displaced control per day and deleting each recorder.

## Order swaps

Of 758 rows, six were too short or crowded, 243 failed the signal or window
screen, 255 lacked a close successor and 24 were left over. That gave 115
pairs. A and B follow original row onset order. Entries count pairs with
both assignments correct.

| Setting | Pairs | Both templates | A only | B only | Earlier | Actual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 May | 110 | 95 | 77 | 81 | 25 | 110 |
| 23 May | 5 | 5 | 3 | 4 | 2 | 5 |
| Both dates, 15 samples | 115 | 81 | 74 | 71 | 29 | 112 |
| Both dates, 150 samples | 115 | 108 | 103 | 97 | 50 | 115 |
| Both dates, 30 samples, B half amplitude | 115 | 102 | 111 | 20 | 39 | 114 |

At 30 samples and equal energy the joint rule got 213 of 230 individual
choices. Both orders failed in sw140b clip 27 rows 51 and 53, where exact
components got both right. That file supplied 22 pairs. Removing sw140b left
eight pairs with seven joint wins versus four and five for single templates.
All five second-date pairs came from clip 7.

When B lost half its amplitude, A alone beat the joint rule by nine pairs.
Interference can change slot rankings even with the exact components. Known
slot spacing, exact centering on second-pulse peaks and normalized energy
make the main test favorable. Synthetic peak order does not establish
emission or arrival order in the wild.

## Limits and check

Both dates were already studied. Keep each day together and exclude
alternate views as in the launch inventory. No training or independent
replication. First-sheet rows can reflect annotation practice or multiple
paths from one source. No reliable caller identities, assigned listeners or
behavioral outcome. Repeat with measured mixtures and independent component
times at several level ratios.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile formed both orders by
padding each component separately, scanned the 13 offsets explicitly and
reproduced every primary decision for 230 mixtures and five rules. The
public script uses ffmpeg and gave byte-identical output on rerun.
