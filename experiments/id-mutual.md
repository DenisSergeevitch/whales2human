# Reciprocal matching still accepts a missing path

[Plan](id-mutual-plan.md) · [Counts per query and date](id-mutual-counts.txt) · [Distance matrices](id-mutual-distances.jsonl)

**Failed on both panels.** Even after requiring that the best
spectral match prefer the query in return, removing the linked
candidate left 11/54 and 4/20 false assignments. The second panel
is particularly thin. Nov 1 supplied 19 of its 20 supported queries
and every suggestion. The first panel replicated #1608's forced
37/60 when the correct path was present.

| Panel | Queries | Windows | File-local links | Hits / issued | Issued after removal |
|---|---:|---:|---:|---:|---:|
| Original, all |60|42|17|16/20|11|
| Original, supported |54|36|16|16/20|11|
| Original, guarded supported |52|36|15|16/19|10|
| Interior, all |62|52|24|8/12|4|
| Interior, supported |20|13|9|1/4|4|
| Interior, guarded supported |18|13|8|1/3|3|

Three original and 42 interior queries had only two late options.
Deleting one forces abstention because the ratio needs a runner-up.
Require at least three late tracks and two early tracks for the
primary comparison. Correct recovery was 29.63% and 5%, both
below 30%. Agreement among suggestions was 80% and 25%, below 90%.
Both masked rates exceeded 5%. Counting repeated links once per
file gives the support column, not independent animals.

| Supported only | Original hits / issued | Masked | Interior hits / issued | Masked |
|---|---:|---:|---:|---:|
| One-way ratio |23/30|26|4/9|14|
| Reciprocal without ratio |30/40|21|4/11|9|
| Peak level with both gates |13/25|19|5/7|4|
| Earlier spectrum with both gates |3/6|6|1/1|3|

## Method

Use the #1600 transfer split and its coarse −51 s correction, then
the #1631 interior files with the same correction. In 15 s windows
of the first 150 s use #1608 links from seconds [2,7) as references.
The guarded subset has a further timing agreement using first-array
times in [11.02,13). Consider every first-array track with at least
five early marks, including unlinked competitors, and every second-array
track with at least three marks in [10,15). The two summaries use
different clicks under the assumed clock bound. Take channel one's
median centered log spectrum in twelve bands at 0.5–7.8 kHz. Require
each root mean square distance to be at most .8 times the next best
in both directions with a unique winner. Repeat after hiding the
linked late candidate. Background uses 50 ms earlier. Timing assigns
the evaluation labels only. The arrays share acoustic conditions and
the automatic tracks can split a source or include echoes.

## Could a different cutoff suffice?

[Post-score plan](id-mutual-bound-plan.md) 9a29ccfcb · [Bounds](id-mutual-bounds.txt).
Hold neighbors fixed, use all finite forward and reverse ratios on
intact and masked lists as possible cutoffs, including zero and one.
Between those values decisions cannot change. Require 90% precision
and at most 5% masked calls. Even selecting on the answers, a common
cutoff retained at most two correct original matches and zero interior.
Separate directional cutoffs gave at most seven and zero, below the
required 17 and six. This bound applies only to these rules and samples.

## Replay

Python 3.11 and NumPy 2.3.5 suffice for the scoring audit. Each
JSON line lists a window, local track IDs, timing links with guard
flags and three early-by-late matrices for spectrum, level and earlier
spectrum. This does not verify extraction.

```sh
python3 -IB experiments/id_mutual.py --cached > ../mutual.txt
python3 -IB experiments/id_mutual.py --cached --bounds > ../bounds.txt
cmp ../mutual.txt experiments/id-mutual-counts.txt
cmp ../bounds.txt experiments/id-mutual-bounds.txt
```

Credit UNH, JASCO and NOAA [ADEON](https://doi.org/10.25921/0ysj-0c90),
#1060, #1152 and #1435. Raw replay depends on the open upstream
studies. Use their pinned checkouts for the original audio, manifests,
tracking and environment. Follow [#1600](https://github.com/alitsvin/whales2human/blob/c14b613eaa10c27ad0e2dc7a7128647687c0b849/experiments/id-twoarrays-replay.md)
for the original 40 recordings and [#1631](https://github.com/alitsvin/whales2human/blob/d5f0bd10167a504e05db3e42fb3eec90f8ce1c2f/experiments/id-lagtag.md#automatic-only-dates)
through the interior fetch, first and second extraction. Use
[#1608](https://github.com/alitsvin/whales2human/tree/fbc014a2d4a0460ca618ce7e8c464b483a9e1276/experiments)
for the original summary functions.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_mutual.py \
  ../research-id-twoarrays/experiments ../research-id-crossvoice/experiments \
  ../research-id-lagtag/experiments ../inputs --export > ../raw-mutual.txt
cmp ../raw-mutual.txt experiments/id-mutual-counts.txt
```
