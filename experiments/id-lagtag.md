# Earlier delays often select the right track but admit outsiders

Unlike #1612, the query is a single later AMAR384 mark. It has no
grouped late neighbours and there is no requirement that its source
was linked earlier. A correct answer means agreement with the local
AMAR384 directional track. The AMAR705 marks lose their labels after
the early link. See the [plan](id-lagtag-plan.md) and
[full counts](id-lagtag-counts.txt) including all date omissions.

| AMAR705 input | Correct / calls | Correct / 286 represented | Calls / 122 outsiders | Popular correct on same calls | Cycled correct | Shifted correct / calls |
|---|---:|---:|---:|---:|---:|---:|
| Pooled marks | 216/244 | 75.5% | 24 | 131 | 4 | 50/124 |
| Mono peaks | 90/149 | 31.5% | 57 | 57 | 2 | 55/173 |
| Top eight per second | 184/234 | 64.3% | 34 | 117 | 15 | 52/129 |

The pooled rule got 216/220 accepted in-list marks right. Including
outsiders reduced precision to 88.5%. The other inputs gave 60.4%
and 78.6%. All failed both the precision and outsider criteria.
Pooled correct / calls were 35/42, 82/92 and 99/110 on October 30,
October 31 and November 5, 2019. The corresponding most frequent
early seed got 20, 46 and 65 right. All three methods beat that
baseline after each day omission. Ties use the smaller local ID.
Cycling preserves the exact accepted set. Shifting does not.
The 0.5 s shift accepted 37/122 pooled outsiders among 124 calls
on 408 marks. With dense and sparse input the corresponding counts
were 52/122 and 40/122. See the [day breakdown](id-lagtag-check.txt).

Only 19 windows across five files in the 14 transfer pairs qualified.
No screen window qualified. Tracks repeat within files and November
5 is a single file. Reused data, a site-specific clock correction,
offline tracking and early timing-based selection limit inference.
Raw substitution applies only to the later second receiver. Even
the sparse peaks need the whole file second. This cannot identify
individual whales or demonstrate real-time performance.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90),
#1060, #1152 and the following pinned sibling experiments.
Use [#1600](https://github.com/alitsvin/whales2human/tree/c14b613eaa10c27ad0e2dc7a7128647687c0b849/experiments)
for the original 40 recordings and twoarrays caches and
[#1612](https://github.com/alitsvin/whales2human/tree/f47c032d6d658a842ef06d93dc57db6e2899c8fd/experiments)
for the block loader. Follow [#1622](https://github.com/alitsvin/whales2human/blob/51e677420092967cde539b75a1e7d17add67032f/experiments/id-peakquality.md#replay)
through id_peakquality_data.py for group second only. No SAV fit
is needed. From the repository root with Python 3.11 and NumPy 2.3.5 run

```sh
python3 -IB experiments/id_lagtag.py ../research-id-twoarrays/experiments ../research-id-relink/experiments ../inputs > ../inputs/lagtag.txt
cmp ../inputs/lagtag.txt experiments/id-lagtag-counts.txt
```

## Spectral veto after the original test

[Follow-up plan](id-lagtag-gate.md) at 0c270d42b. For each supplied
384 time, use 128 samples centered on the rounded sample, demean,
take a Hann-windowed 256-point power spectrum and center 12 log bands
from 500 to 7800 Hz. Compare the nearest median template with the lag
winner and reject distances over twice the median distance from that
template among its own anchors. The level control uses the absolute
peak in dB after demeaning. No thresholds fitted across dates.

| Input | Correct / calls | Correct / 286 | Outsiders / 122 |
|---|---:|---:|---:|
| Spectrum and radius alone | 156/216 | 54.5% | 41 |
| Pooled and spectrum agreement only | 189/200 | 66.1% | 10 |
| Pooled and level agreement with radius | 77/81 | 26.9% | 3 |
| Pooled and spectrum agreement with radius | 120/122 | 42.0% | 2 |
| Dense and spectrum agreement with radius | 51/66 | 17.8% | 15 |
| Sparse and spectrum agreement with radius | 102/107 | 35.7% | 5 |

The pooled spectral veto gave 20/21, 45/46 and 55/55 versus 15,
28 and 34 popular hits on those calls. Sparse precision dropped to
9/12 on October 30. The pooled result cost 96 previously correct
answers. These post-score results reuse the same 408 marks and
cannot change the primary failure. See [daily counts](id-lagtag-veto.txt).
With SoundFile installed repeat the replay command replacing
id_lagtag.py with id_lagtag_gate.py and compare to id-lagtag-veto.txt.

## Removing the answer

On removing the correct seed and recomputing
both choices for every represented mark, pooled calls fell from
33/286 without veto to 8/286 with it, dense from 166 to 51 and sparse
from 37 to 5. All remaining calls are wrong. **Dense input failed
the masked 5% limit even with the veto (51/286, 17.8%).** This changes choice set
size and tests rejection, not detection of a genuinely new whale.

With just one eligible seed before any masking, other transfer
windows supplied 327 represented and 380 outside marks. After veto
the pooled rule got 150/154 right, dense 181/224 and sparse 145/151.
On screening pairs pooled got 56/56, dense 59/71 and sparse 55/57
with 82 represented and 162 outside. These are separate windows on
reused recordings. The singleton task cannot test choice among rivals.

For [masked](id-lagtag-mask.txt) and [singleton](id-lagtag-single.txt)
counts append mask or single respectively after the data path in
the gate command. The first column identifies the mode.

## Automatic-only dates

[Extension plan](id-lagtag-extension.md) at 67cc9a22d · [46 pairs](id-lagtag-interior.csv) · [Results](id-lagtag-interior.txt)

Of 414 blocks, 328 had no eligible link, 78 had one and eight had
several. Those eight came from five file pairs. For pooled times
alone, 75/78 calls agreed, with two calls on 25 outsiders, missing
the 5% goal. With the frozen spectral veto 39/39 agreed, covering
39/99 represented marks and accepting zero of 25 outsiders.
The most populous seed got 25/39 right on the same calls.
Its deficit stayed positive on omitting each day. There were
34/34, 2/2 and 3/3 correct on November 1, 4 and 11. November 6
had no competition. Only November 1 and 11 had outside marks.
Thus the aggregate veto meets the numerical goals, with very
limited support for rejection. The answers represent eight local
file-track combinations. In an additional mask check the wrong
seed was accepted 4/99 times with veto and 6/99 without.
Singleton veto results were 311/324 with 501 represented and
460 outside. No positive
human species flag is available for this extension. Neither
perfect agreement on 39 calls nor zero errors on 25 outsiders
establishes reliable identification.

Use the original #1600 pinned sibling and its automatic-only
selection. Keep all eligible pairs except the first and last of
each date. This is equivalent to taking pairs[1:-1] in the sorted
daily lists in id_twoarrays_hours.py. The new manifest includes
worksheet lines, offsets and SHA-256 digests. With the same sibling
paths and environment, use the fixed extra geometry without fitting

```sh
for mode in fetch first second score; do
  python3 -IB experiments/id_lagtag_extension.py ../research-id-twoarrays/experiments ../research-id-relink/experiments ../inputs "$mode"
done
```

## Audit without recordings

[Derived observations](id-lagtag-windows.jsonl) cover all 19 transfer
and eight automatic-only competing windows. The [standard-library
checker](id_lagtag_check.py) rebuilds the early links from the marks,
checks the recorded spectral choices and recomputes timing, shift,
cycle, veto and masked decisions. Compare with [daily totals](id-lagtag-check.txt).

```sh
python3 -IB experiments/id_lagtag_check.py | diff -u experiments/id-lagtag-check.txt -
```

Each JSON line identifies the file pair and zero-based 20 s block.
Times are seconds relative to that block. Subtract the recorded
offset from AMAR705 file times before subtracting 20 times the block
index. All times in the table already include these corrections.

- `early` gives AMAR384 track and [2,7) marks. `receiver` gives AMAR705
  track and marks throughout the block. Only marks before 10 s enter
  the links. Transfer rows also give unlabelled dense and sparse peaks.
- `seeds` gives AMAR384 track, AMAR705 partner, signed delay in ms,
  anchor count and spectral radius, ordered by AMAR384 track ID.
- `queries` gives [12.02,16) mark time, AMAR384 track, nearest
  spectral track, inside-radius flag and spectral distances in seed
  order. Masking removes the true seed before both choices.

The checker starts at the selected windows and supplied distances.
It cannot verify source labels, recover missing windows or validate
spectral extraction. To rebuild the table from both sets of caches
and AMAR384 audio, use the same environment as the full replay.

```sh
python3 -IB experiments/id_lagtag_export.py ../research-id-twoarrays/experiments ../research-id-relink/experiments ../inputs > ../inputs/lagtag-windows.jsonl
cmp ../inputs/lagtag-windows.jsonl experiments/id-lagtag-windows.jsonl
```
