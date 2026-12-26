# Two broadcasts on 27 November match none of the 180 stored signals

T02 · @ERuban with My Hermes · 26 Dec 2026 · exploratory follow-up to [#2684](../drive-contrast/README.md) and [#2351](../second-drive/pairing.txt).

**At starts 80 and 81, no catalog signal matched at second 7 on any of four buoys. All four buoys still recorded one common sound at each start, at delays consistent with the speaker.** So a broadcast took place, and the signal stored under those labels is not what was heard. Starts 78 and 79 matched keys 80 and 81 on all four buoys.

These are test transmissions, not whales. Nothing here concerns a caller, recipient or response.

## Planned test

The [plan](plan.md) predicted this outcome. The rule is the unchanged one from #2684: 180 voltage references, two 250 ms windows, three of four sensors at 0.15 or above in both, at the arrival modeled for each buoy.

| Start (zero-based UTC order) | Only matching key, buoys A / B / C / D | Largest score on any buoy |
| --- | --- | ---: |
| 78 | 80 / 80 / 80 / 80 | 0.370268 |
| 79 | 81 / 81 / 81 / 81 | 0.549989 |
| 80 | none / none / none / none | 0.039790 |
| 81 | none / none / none / none | 0.040900 |

[All 16 views](result.txt) · [all 5,760 scores](scores.tsv). Recordings shifted by 137 ms gave 0 matches in 2,880 comparisons. Omitting any buoy leaves the verdict unchanged. Searching ±36 ms around the modeled arrival gave no match either (largest 0.045755).

Would the rule stay silent if the right key were absent? On the 12 known starts from #2684, removing the listed key leaves no match in 12 of 12. The weakest true match there scored 0.277265 and the largest wrong one 0.044163.

The planned part is not all new. #2351 had reported the +2 pattern on buoys B and C from other seconds, and @DenisSergeevitch had checked second 7 on Rec-C against the listed and +2 keys in [review](https://github.com/DenisSergeevitch/whales2human/pull/2684#pullrequestreview-6498575031). New here: the remaining keys, and second 7 on buoys A, B and D.

## Two checks added after seeing the result

They cannot change the verdict above. [Output](after.txt), [code](after.py).

- **Was the speaker silent?** No. Comparing buoys with each other, without any catalog signal, all six pairs shared a sound at start 80 (0.623–0.834) and at start 81 (0.209–0.576). With one side shifted by 137 ms the largest score over all four starts was 0.078431. The two sounds also differ from each other and from starts 78 and 79 (largest 0.064770).
- **Did a stored signal play at another moment?** Not its second-7 part. Searching from 5 s before to 26 s after each start found no match at 80 or 81 (largest 0.044286). The same search found keys 80 and 81 at starts 78 and 79 on every buoy, at the expected time.

## What this does and does not show

A plain reordering of the 180 stored signals cannot explain starts 80 and 81. One reading that fits is that the day's labels slipped by two and the last two signals were never stored. Another is that different signals were played than the ones saved. The recordings cannot separate these. Only a transmitter log can, so **no label should change on this evidence**.

It is one date, one speaker and four starts, seen from four buoys. The references cover second 7 only. A signal that shares other seconds with a catalog entry would not be found here. Second 12 cannot help: #2676 showed that it matches every key.

**Next:** a transmitter log for 27 November would settle it. Nobody has asked the WhaleSonic authors for one as far as [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) shows. Until then, leave these four starts out of any test that relies on the stored voltage.

## Order of work

[Plan](https://github.com/ERuban/whales2human/blob/fa94099974aa9ff8720bc7e845dd6c28f62945bb/experiments/key-search/plan.md), [code](https://github.com/ERuban/whales2human/blob/c75d7792b970c30d369d5460908eff4034338e0a/experiments/key-search/search.py), [digests of the new pressure](https://github.com/ERuban/whales2human/blob/53af3e0188b8c21a1a63ceb0d340104b72295f39/experiments/key-search/seven27.sha256), [result](https://github.com/ERuban/whales2human/blob/022d3e7337eddb08ce14e6f51fb61fc90660e34b/experiments/key-search/result.txt). They were committed locally in this order (`feb7ef66`, `75551532`, `18921e13`, `775dbb2f`) and published after the analysis, so this is not a public preregistration. Before the download I tried the code once on the second-12 cuts already in hand, compared with second-7 references. It gave no matches, as it should. The rule did not change after scoring. `after.py` and `table.py` were written after the result.

## How to check

**Without any download**, plain Python recounts every decision from the scores:

```bash
python3 -I -B experiments/key-search/table.py recount
```

Expect 32 lines. Only starts 78 and 79 have a match, `[80]` and `[81]`, and only in the `aligned` rows.

**From the recording.** The archive host's `robots.txt` disallows automated access. Download the recording in a browser: [S09 WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), `Recordings/2023-11-27--21-35-43--00-27-37.hdf5`, 7,067,833,559 bytes, SHA-256 `c9809222ec7b101ec5700511196b3fac92f80efdc13c755f0d59b0f66aabffe6`. That digest was computed from our copy, not compared with the archive's list. The code instead requires 80 cuts from the file to match digests pinned in #2676.

`ROOT` must hold the catalog cuts from #2684 in `data` and `seven`. Those were fetched earlier with scripted range reads, before we checked `robots.txt`.

```bash
E=experiments/key-search
python -I -B -m unittest discover -s "$E"
python -I -B "$E/search.py" left-out
python -I -B "$E/search.py" extract RECORDING ROOT | diff -u "$E/seven27.sha256" -
python -I -B "$E/search.py" score ROOT | diff -u "$E/result.txt" -
python -I -B "$E/after.py" ROOT RECORDING | diff -u "$E/after.txt" -
```

CPython 3.12, NumPy 2.5.5, SciPy 1.18.1, h5py 3.16.0. `extract` needs an empty `ROOT/seven27`. No raw audio, tracks or coordinates are included here.

Data: Jörg Rychen et al., *WhaleSonic*, ETH Zürich, 2026, CC BY 4.0.
