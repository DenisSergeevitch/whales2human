# Equal depth spans leave two paired dates with opposite signs

2 January 2027 · [#5897](https://github.com/DenisSergeevitch/whales2human/pull/5897)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/02dca05fd9ff0808411dff4a1ada6e9316e774c8)
· [Code](../../experiments/equal-depth-spans/analysis.py) · [Recount](../../experiments/equal-depth-spans/result.txt)

**Allowing the same movement for twice as long lowered the original
contrast from +40.22 m to +29.45 m.** Requiring two observed minute
steps on each side instead left only two paired dates. Their mean
contrast was −31.93 m. The loss of records by itself had already
reversed the sign. The predicted 20 m advantage under both checks
fails. [#5073](../current/clean-beginning-depth.md) was inconclusive
and remains so.

## Two steps against one

At Blake Escarpment, some apparent starts of clicking have a faint
train detectable beforehand. Others pass [#3944's clean screen](../current/already-clicking.md).
At minute m containing such a start, [#5073](../../experiments/clean-beginning-depth/plan.md)
takes the absolute change of a different track's estimated depth
from m−1 to m+1. It subtracts the absolute change from m−2 to m−1.
Even a steady descent of 20 m per minute gives 40 − 20 = 20 m of
excess. This cancels in a clean minus faint contrast only if earlier
movement is balanced across the two groups.

We reproduced every signed change and earlier comparison in the 69
[listener cases](../../experiments/clean-beginning-depth/cases.csv).
Of 33 clean and 18 faint with an earlier step, nine and 17 shared
a day with the other arm. These 26 outcomes cover 13 beginnings.
Averaging cases in each arm then giving each day one vote gives
10.77 m more absolute movement in the **earlier** step for the clean
group. Subtracting that one extra step gives the second column below.

| UTC date | Published excess | Earlier step doubled | Absolute error continuing the signed step |
|---|---:|---:|---:|
| 29 Nov 2018 | +122.00 | +113.00 | −117.00 |
| 18 Dec 2018 | −2.47 | +12.80 | −12.67 |
| 3 Oct 2019 | +36.00 | +8.00 | −32.00 |
| 4 Oct 2019 | +5.33 | −16.00 | −42.67 |
| Mean in metres | +40.22 | +29.45 | −51.08 |

Drop 29 November and the doubled-step contrast falls to +1.60 m.
Equal weight per beginning gives +36.06 m overall. The final column
asks how far the track ends from continuing its earlier *signed*
step twice. A track can move far while staying close to that path.
The smaller errors after clean beginnings on these dates warn
against reading a greater displacement as a stronger interruption.
A separate table join reproduced the contrasts, including −51.08 m.

## Use the actual earlier two steps

To measure the earlier movement from m−3 to m−1 we needed one
more observed depth. Twenty clean and eleven faint cases had it.
Only five and seven shared a day across groups, from two and three
beginnings respectively.

| Change to the calculation | Contrast | Increment |
|---|---:|---:|
| Original four dates | +40.22 m | |
| Keep only cases with the extra depth, same formula | −4.73 m | −44.95 m |
| Use two actual steps on each side | −31.93 m | −27.20 m |

The matched contrasts are +22.13 m on 18 December and −86.00 m on
4 October. Giving each beginning equal weight within arm and day
gives −30.67 m. The missing values remove both of the larger positive
dates. Two days cannot establish the direction of an effect.

Run `python3 -I experiments/equal-depth-spans/analysis.py` from root
with Python 3.12. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI.
Same BLE2018-384 [#2986 minutes](../../experiments/whale-minutes/minutes/BLE2018-384.csv.gz).
Echo depth, tilt, sparse samples within minutes and assignment errors
remain material. No confirmation of a true onset, recipient or hearing.
Test with more paired nights and depth measured independently at
matching intervals.
