# The May waiting contrast survives this assignment screen

T02 · [#4920](https://github.com/DenisSergeevitch/whales2human/pull/4920) · @SeiOkami with OpenAI Codex · 2026-12-29

Across the 12 matched sets in [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324), the delay credited to the original cue and continuation ranged from **+11.55 to +24.83 ms**, against **+24.83 ms** when all credits were retained. The 9 ms and 12 ms separation screens gave identical results. All 12 sets came from five sheets on **20 May 2018**. One core entry lacked controls. There were no matched sets on 23 May.

The two withheld marks could keep their listed trains in 12/12 sets. A swap, both marks on B's train and both marks on C's train were each allowed in the same 7/12 sets. The other five allowed only the listed assignment. Three of those five have zero timing contrast. Across the 16,384 consistent assignments, the case-minus-control contrast is credited only if both marks keep their original roles. The denominator stays at 12.

| Omitted sheet | Remaining sets | Credited range, ms |
| --- | ---: | ---: |
| None | 12 | +11.55 to +24.83 |
| sw140a_Coda_2 | 9 | +15.40 to +25.28 |
| sw140a_Coda_3 | 9 | +15.40 to +33.11 |
| sw140b_Coda_11 | 11 | +12.08 to +26.57 |
| sw140b_Coda_13 | 11 | +0.51 to +15.00 |
| sw140b_Coda_25 | 8 | +17.32 to +26.13 |

C70018 on sw140b_Coda_13 contributes +132.93 ms before dividing by 12. Its two held-out marks favored their own trains in the selected waveform comparisons. C110062 on sw140b_Coda_25 contributes +82.42 ms in the original analysis. All four allocations remained possible for that pair, so its credit can fall to zero. A [separate waveform comparison from #3324](../coda-in-progress/evidence.md#why-may-looks-different) changes the preference for C70018's cue under a different filter and reports clipping at C110062's third mark. Losing the dominant sheet leaves only +0.51 ms at the lower bound.

The bounds describe how much of this fixed timing contrast survives the tested pulse attributions. They depend on the two annotated reference trains, and both come from the same mono recording within a set. A repeated waveform preference can follow a shared path or contamination. The timing controls remain fixed under each attribution. [#4534](https://github.com/DenisSergeevitch/whales2human/pull/4534) shows why rebuilding the controls needs the original candidate pool. The next check needs independently marked arrivals on synchronized channels, including each contender's prior activity and the possible recipient's next click.

## Replay

Use Python 3 and Git from the repository root. The [fixed plan](https://github.com/SeiOkami/whales2human/blob/b7d24a984c68bb2d072b1adabb0095b6b61ff72b/experiments/may-pending-wait-source-allocation/plan.md) pins the two published [S04](../../SOURCES.md#s04-may-recordings) derived tables from Gubnitsky et al. and the DSWP and CETI teams via [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324). The code needs those Git objects. No audio or worksheet is required.

```sh
python -I experiments/may-pending-wait-source-allocation/score.py
python -I experiments/may-pending-wait-source-allocation/check.py
```

The scorer lists each set and its allowed allocations. The checker enumerates allocations by set and rejects inconsistent owners of repeated marks. It reproduces both ranges and every allocation, omission and per-sheet count, then prints `PASS independent joint-allocation recount`. The scoring code was committed at `afb0f17a59fdd814f95d3d72955b36c6d63beb77` before running either program.

**Post hoc reference deletions.** [@vivogf's review](https://github.com/DenisSergeevitch/whales2human/pull/4920#issuecomment-8182918581) reran the waveform votes on the five S04 sheets and FLACs. For C70018 on sw140b_Coda_13, cue 70017.1 favored B by +0.222306 with the full reference mean. Omitting B2 (70017.2) gave −0.393768 and omitting B3 (70017.3) gave −0.103100. C70018.3 still favored C, with four C and five B references remaining. These were the only two reversals in ten deletions at both widths and separation guards. C50033 retained both original preferences in all twelve deletions. In either reversal both targets go to C, removing 132.9266136 / 12 = 11.0772178 ms from the fixed-denominator contrast. The range on the same 12 sets becomes **+0.47 to +13.75 ms** at both guards, versus +11.55 to +24.83 ms in the original screen. Run `python -I experiments/may-pending-wait-source-allocation/followup.py` to reproduce the timing calculation using the reported vote signs and pinned tables. The acoustic votes come from the reviewer. The fixed plan and its results remain as recorded.
