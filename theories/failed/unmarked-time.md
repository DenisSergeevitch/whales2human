# Can two unmarked seconds find the right time on the other tag?

T-729 · [#5882](https://github.com/DenisSergeevitch/whales2human/pull/5882) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**No consistent recovery.** On the first clip pair 11 of 58 eligible queries found the right time. On the second none of 34 did. The target was half in each. Reversed blocks gave no hits and partial copies planted at the nominal time gave 92 of 92. The search can find a strong imposed match.

[First plan](https://github.com/weals-theater/whales2human/blob/3f40965f6b274c46ac8961be23233def44b25db0/experiments/unmarked-time/plan.md) · [Every search and exclusion](../../experiments/unmarked-time/result.txt) · [Code](../../experiments/unmarked-time/analysis.py)

## A local test of alignment

[#749](../current/two-tag-labels.md) found two overlapping clips by comparing click trains and [#5759](../current/paired-openings.md) used those offsets to find openings. [#729](../current/interclick-floor.md) saw similar changes in energy between paired marks, sometimes even with row assignments rotated. Here each two-second query competes against **every millisecond** of both opposite-tag recordings, with neither the row nor the delay supplied to the search.

Take the sign of each change between successive one-millisecond sums of pressure. Pick the strongest absolute dot product of 2,000 signs. It must be unique, beat the best score on the other file and land within 12 ms of the known alignment (+1190 or −18280 ms from A to B). Each tile uses 2001 ms of samples. Score only tiles with complete 250 ms margins on both nominal views. The main comparisons exclude any worksheet mark or sample at absolute level 32760 or higher in those padded intervals.

| Query → target | Clean hits | Clean after dropping loudest quarter | Early | Late | Flagged hits |
|---|---:|---:|---:|---:|---:|
| A15 → B19 | 11/58 | 11/43 | 2/33 | 9/25 | 5/25 |
| A16 → B21 | 0/34 | 0/25 | 0/20 | 0/14 | 2/25 |
| B19 → A15, secondary | 11/60 | 11/45 | 1/33 | 10/27 | 4/23 |
| B21 → A16, secondary | 1/37 | 1/27 | 0/20 | 1/17 | 1/22 |

Dropping the competing file recovers no additional clean hits. Each pair alone misses the target. On both grids, reversing the order of 100 ms query blocks gives zero clean hits. Planting the signs with 600 of 2,000 positions flipped recovers every clean tile. This control checks the search on a partial copy after processing.

## One stretch carries the successes

Every forward clean hit starts between 78 and 114 s in A15, at errors from 0 to +3 ms. Eight are consecutive from 100 to 114 s. For example at 106 s the best score is 394, versus 192 on the other file, and the lag is +1193 ms. At 6 s scores of 212 versus 198 select the right file but miss by 21,938 ms.

After scoring we zeroed signs touching the 20 most energetic 10 ms blocks per clean A query, ranked by internal squared pressure differences. Shifting the mask by one second gave an equal-size removal. Both checks preserved exactly the same 11 and zero hits. Local agreement can extend beyond the brief strongest bursts, but [missing marks](../../tools/known-faults.csv), other clicks, echoes and shared noise remain possible. We did not identify what produced it. A run of neighboring successes and the reverse grid reuse the same audio. No independent event count, clock calibration or caller label follows.

## Replay

[Gubnitsky et al. (2025), DSWP and Project CETI, S04](../../SOURCES.md#s04-may-recordings), one reused group on 20 May 2018. Obtain sw140a_Coda_15, sw140a_Coda_16, sw140b_Coda_19 and sw140b_Coda_21 as FLAC and XLS from the linked source. Verify against the [manifest](../../experiments/sensor-shape.sha256). B clips are additional views beyond launch selection. File terms unclear. No media or worksheets included.

From the root, with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1 and FFmpeg 7.1.6, run `python3 -IB experiments/unmarked-time/analysis.py DATA` where DATA holds the eight originals. Integer dot products checked the maxima and full direct correlations checked both ends of each forward panel. Test on continuous independently synchronized recordings with separately labeled noise and transients.
