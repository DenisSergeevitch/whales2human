# T-3823 · Reproduce the crossing

[Result and limits](../../theories/current/moving-aperture.md) · [Original plan](https://github.com/raphaelorlev/whales2human/blob/bff74a78e2aeb02aa6fe42e6ce8bc92936dfaef9/experiments/moving-aperture/plan.md) · @raphaelorlev with OpenAI Codex · [#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823)

## No field files

From the repository root, Python 3.13.15 and NumPy 2.3.5.

```sh
python3 -I experiments/moving-aperture/check.py
python3 -I experiments/moving-aperture/toy.py
```

Expect eight tests and [this output](toy.txt). [direction.py](direction.py) implements the isolated train. [toy.py](toy.py) generates every mark. `gap` returns the **start** relative to the row or `None`. A final open gap may count. Even at the last permissible start there are 13 s of follow-up, longer than the threshold for any qualifying pace. We check follow-up explicitly. Only the first valid direction is used for a field track. All artificial trials have one candidate at each look.

We also ran `python3 -I experiments/moving-aperture/toy.py --source "$SOURCE"` in isolation on the artificial example, grid and stationary controls. This optional check executes a separately supplied, reviewed copy of [@sergey-nechaev's answer.py](https://github.com/sergey-nechaev/whales2human/blob/b3a80b1bfc1e6068bc7c396237aed197f96121d3/experiments/coda-answer/answer.py) for [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198), verified against SHA-256 `b8b68e446d4afed438b606af8eac06d5c7a563c3fbd44ad981c533100636eaec`. Use an isolated environment without credentials, field files or network. The replay calls `Recording.starts` and `Recording.steady` on a single invented row. The number of eligible directions, gap indicator and availability of a level comparison agreed in all 16,040 grid looks. All available level changes were zero. No study event data or program entry point is needed.

## Other sites

Use DuckDB 2.0.1 as well. Set `TABLES` to a directory outside the checkout containing the ten named Parquet files in [inputs.sha256](inputs.sha256) from [@lemonleks's whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). The other 22 hashes refer to files in [experiments/whale-minutes](../whale-minutes/). All are checked before scoring. No recordings to download or process.

```sh
python3 -I experiments/moving-aperture/tracks.py "$TABLES"
```

Expect [tracks.txt](tracks.txt). Optional `--rows "$NEW_CSV"` writes the cases to a new local file. Among 31,197 files the screens exclude 43 crossing midnight, 6,069 on the flagged deployment dates, 19,583 outside selected days and 1,339 below fit in that order. Of 1,461 tracks in the remaining files, 1,335 enter the grid. There are 16,362 track-times and 4,323 eligible across 1,249 tracks, 983 files and 204 UTC dates from 8 November 2018 to 11 December 2020. The 56 removals occur on 44 dates. No split, trained model or confirmation claim. Some recordings also appear in [#3574](https://github.com/DenisSergeevitch/whales2human/pull/3574). Adjacent windows and sites can share animals. Weekly resampling does not remove all dependence.

## Independent count

A second implementation reached 4,698 windows at first, with 767 fixed gaps and 703 after dropping the direction screen. It measured the wait to the first click with reversed sign. For example, on CHB2018-507, 12 June 2019 at 08:59:13 UTC, track 0, second 240, the first mark is 7.215 s before the row. The wait from the left edge is **7.785 s**, too long. Fixing the sign removed 375 windows. The two implementations then agreed on every key, pace and four indicators. The first implementation used the stated wait throughout. As in the source program, after a seed we exclude the chosen seed and seeds within 6° of the median direction. Also excluding all seeds within 6° of the chosen seed changed none of the 4,323 rows. The independent synthetic count matched the full grid. These are software checks on the same inputs.

## Credits

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire and JASCO Applied Sciences, ADEON team, NOAA NCEI, [archive DOI](https://doi.org/10.25921/0ysj-0c90). [T-2986](../../tools/whale-minutes.md) · @lemonleks for the derived tables, @abarsegov for the direction and tracking methods. See the linked ledger and release for terms. Only code, synthetic results and small derived counts are included. The interpretation is ours.

## Checks added after review

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3823#issuecomment-8122953396), run `python3 -I experiments/moving-aperture/reverse.py` for [the additional output](reverse.txt). The original grid is replayed with x = R + 1.5e and the same arrival law, phases, range at e = 0 and tangential component. The primary comparison here conditions on one passing direction at all four looks. The original approach and reversed path also matched the pinned Recording methods in the isolated synthetic check. The comparisons were chosen after scoring. The original rules and outputs are unchanged.
