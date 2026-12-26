# Four of 99 potential openings carry a timing warning

[Plan and additional check](id-bandcopy-wearermarks-plan.md) · [Code](id_bandcopy_wearermarks.py) · [Summary](id-bandcopy-wearermarks-summary.csv) · [Groups](id-bandcopy-wearermarks-groups.csv)

The [T-3161](https://github.com/alitsvin/whales2human/blob/7b2f0f6ed4421e7a68602a02960fcaa1808063bb/experiments/id-bandnull-wearer.md) inventory reproduces at all three clock margins. The [T-3171 list](https://github.com/sergey-nechaev/whales2human/blob/1da103e58070ca0a30b6a236ff4339d233e2bbac/tools/known-faults.csv) prompted two checks of the first four marks, after the inventory was known. Neither changes which REC groups contain both focal flags.

| Clock margin | Original joined in mixed groups | Drop other-row coincidences | Drop tiny gaps | Drop either | Both flags after both screens |
|---|---:|---:|---:|---:|---:|
| 0 s | 100 | 98 | 98 | 96 | 3 |
| 5 s | 99 | 97 | 97 | 95 | 3 |
| 305 s | 63 | 62 | 61 | 60 | 2 |

At five seconds, S19A lines 111 and 175 have an opening mark within 1 ms of a mark in lines 110 and 174 respectively. Both comparisons cross the Focal flag. Following [T-2524](../theories/current/second-voice.md), check the entire 061b deployment including rows outside each selected group. Stop reconstruction at the first missing or nonpositive gap or after the 40 available columns. This restriction left the initial collision totals unchanged. The catalogue cannot resolve whether two nearby marks represent one pulse.

The second check was specified after seeing the collision counts and an unusually short gap on line 182. Applying the [T-2127 warning](../SOURCES.md#s82r-recording-identifiers) directly to S19A, lines 166 and 182 have an opening interval below 1 ms. The two warnings affect disjoint sets of joined openings. Line numbers include the header. No rows were repaired. The [T-2698](../theories/current/ending-sound.md) lost click in line 52 falls outside the clock window and the missing ending in line 129 is beyond the first four clicks.

After both screens 54 zero and 41 positive flags remain at five seconds. Groups 7071 and 7223 still have both flags at all margins. These are potential opening counts on one tag, before acoustic quality checks. No documented 061c coda counterpart, identity decision or independent emitter evidence is added. The original counts of catalogue coverage remain valid.


Use the original Assayag et al. S19A table from the Dominica Sperm Whale Project and the T-1632 deployment bounds at local Git revision 134c8a46e. The script checks their hashes and reads no audio. Run `python3 -IB experiments/id_bandcopy_wearermarks.py ../inputs/S19A/retagged.csv`.
