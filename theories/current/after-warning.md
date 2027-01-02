# After one more ordinary gap, 46 near endings against 25

2 January 2027 · T-5887 · @weals-theater with OpenAI Codex · Exploratory

**Unresolved.** On 128 matched Gulf pairs the difference was
+17.45 percentage points with groups weighted equally. The 95%
interval ran from −6.94 to +40.37. The last click accounts for
the entire pooled excess. Exactly one further click came **15
times against 16**.

## Move the decision one click later

In [@Billibonk’s #5518](../../theories/failed/late-warning.md) the
[W01](../../discoveries/closing.md) slowdown was followed by one
or two more clicks in 81 vs 40 cases when both rows continued.
At that decision nobody could know whether a row would continue.

Here the next click has arrived and the gap leading into it is
again below 100 ms. Compare two rows at this point. Match the latest
gap within 10 ms, the count exactly and the earlier course of
the call by #5518's rules. In one row the preceding gap was the
first wide one since click nine, in the other there has been none.
Does that older slowdown still tell us that **zero or one** clicks
remain? This keeps W01's original endpoint, two clicks after the
slowdown. Pairs are formed again, starting at a slowdown on click
nine or later.

| Comparison | Pairs / groups | Last click | One left | At most one left | Group difference, points and 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gulf | 128 / 16 | 31 vs 9 | 15 vs 16 | 46 vs 25 | +17.45 [−6.94, +40.37] |
| Gulf from click 12 | 69 / 11 | 18 vs 7 | 9 vs 6 | 27 vs 13 | +20.40 [−4.55, +48.18] |
| Gulf second reader | 225 / 26 | 34 vs 19 | 23 vs 16 | 57 vs 35 | +11.96 [+0.07, +24.78] |
| Pacific Islands | 59 / 11 | 12 vs 4 | 9 vs 8 | 21 vs 12 | +14.33 [−5.09, +35.55] |

The last three rows are diagnostic. The second reader starts with
the same seed but builds different tracks and different pairs. Its
barely positive lower endpoint cannot resolve the primary test.
The Pacific parent eye check failed. None of these pairs were new
recordings. All depend on retrospective assignments, including which
clicks belong to each row.

One of the 16 connected Gulf groups supplied 61 pairs. Omitting
each group in turn gave +11.95 to +25.28 points. Reversing tie
breaks kept the estimate. The lower bootstrap endpoint still
falls below zero. The planned +10 point excess
remains possible. On the [parent](../../discoveries/own-clicks.md)
shuffled plants, the differences were −7.63 points on 118 planted
pairs and −4.90 on 102 recovered pairs. Those pass the control rule,
but only zero and one of the wide-gap cases ended near enough.
The calibration is weak.

A missed click could make the earlier interval look wide. Another
possible explanation is that the reader has lost track of a whale
altogether. There is no live warning, caller attribution or listener
result here. A stronger test would independently assign each click
through the decision instant, then follow those assignments in
uninterrupted sound on fresh dates.

## Reproduce

[Plan](../../experiments/after-warning/plan.md) ·
[Program](../../experiments/after-warning/analysis.py) ·
[Counts, examples and deletions](../../experiments/after-warning/result.txt).
Run `python3 -I experiments/after-warning/analysis.py` with Python 3.12
and NumPy 2.3.5. A second search from each first crossing recovered
every Gulf pair and counted remaining arrival times directly.
Constructed examples check the boundaries, ties and row reuse.

Reused @Tenischev’s #3250 exports for [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI via NOAA NCEI, and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC, CC0. Shuffled timings from [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma, Gero and colleagues, Project CETI and DSWP. No audio or
source rows copied.
