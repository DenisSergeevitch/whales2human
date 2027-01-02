# T-3791 · echo-forensics: program, checks and tables

Result: [What one recorder can say about a whale from its echoes](../../theories/current/echo-forensics.md). [Plan](plan.md). [How to use the program](how-to.md).

```sh
python3 -I experiments/echo-forensics/check.py                       # recount the tables, standard library, 2 s
cd experiments/echo-forensics/tool && cargo test --release && cargo build --release && cd ../../..   # Rust 1.80 or later
python3 -I experiments/echo-forensics/replay.py experiments/echo-forensics/tool/target/release/echo-forensics   # every score, 1 min
```

| File | What it is |
| --- | --- |
| [tool/](tool/README.md) | the program in Rust, with `water.py` and `seabed_map.py`, which ask NOAA for the speed of sound and the seabed of a place. Version 0.4 is that of the [echo toolbox](../../theories/current/echo-toolbox.md) |
| [replay.py](replay.py), [inputs/](inputs/) | the scores of the checks, and the tables they are made from |
| [calls-with-echo.csv](calls-with-echo.csv) | the hits. `standing` says by which rule. `delay_as_recorder_depth_m` is the depth of the **recorder** that the delay would mean, not of the caller |
| [collections.csv](collections.csv) | every collection: calls, controls, both rules |
| [tests/](tests/) | the programs that made the tables from sound, to be read. They need recordings and local tables, so they cannot be run from here |

## How the inputs were made

| Table | From | Steps |
| --- | --- | --- |
| `bahamas.csv`, 213 pieces | SMONACO, 25 March 2002, minutes 35 to 55; places by the tracker of @abarsegov | places fitted again from arrival differences alone with bent rays; per minute, whale and hydrophone, the clicks that also reach two others within 12 ms, 8 or more; `call` with 40 to 1,500 ms, 3 to 15 kHz, 200 draws ([real1.py](tests/real1.py)). Scored are pieces with p < .01. The range is widened by 5 m and 25 m. Hydrophone 3M is 1.4987 s late |
| `landers.csv`, 45 tracks | SADEON, recorders AMAR705 and AMAR679, file names inside | echo tracks and mast angles as in [T-2800](../../theories/current/echo-direction.md); recorder at 700 m or deeper, 15 or more good pairs; medians of 10 s; files and recorder dates held by T-1545 left out |
| `depth-meter.csv`, 89 calls | S07 clips joined to calls of `sw061b` with the depth of S06 at the call | `call` with 10 to 1,600 ms; controls 1.5 and 3 s away ([real3.py](tests/real3.py)). The limits differ from the search over all calls (40 to 1,500 ms, 4 s) |
| `recorder-depth.csv`, 24 clips | the clips with an echo, S19A for time and caller | gaps within 2 ms, next best call 3 ms or more away, or alone by 50 ms; `meter_m` is the depth between the wearer's calls by a cubic step ([recorder_depth.py](tests/recorder_depth.py)). `record_m` is read directly from the pressure record of S06 at `clock_s` ([record_depth.py](tests/record_depth.py)), and the result uses this one |
| `water-*.txt` | [World Ocean Atlas 2023](../../SOURCES.md#swoa23-world-ocean-atlas-2023), decav91C0, 1 degree | `water.py`, speed by [Mackenzie (1981)](https://doi.org/10.1121/1.386920) |

The neighbour count in `check.py` takes clips with an echo in order of number and compares each with the next one, if at most 3 numbers apart (14 pairs). All pairs up to 3 apart would be more.

## Changed after the plan

- The program took the median level around a delay, and now the mean, 100 times faster. Scores of the median version are withdrawn.
- `steady=1` was added in check 1 before its score.
- Hits at 40 to 45 ms were dropped after the last reading, the second rule was made after the first reading.
- 19 boat files are read from the originals: our copies had 1 to 148 s of silence in front.
- 27 December: 258 more calls from 96 public NOAA recordings, rules unchanged, no echo. The check for the call's own next click was made after a false hit there.
- 27 December, after review: tracks on dates held by T-1545 removed, the caller's depth withdrawn, the skill turned into this folder's how-to, inputs and replay added. The figures for one Bahamas whale of 30 March (distance and water) are gone, because they cannot be replayed here.
- 27 December, second review: the eight clips in the gap of the call table checked against the pressure record. Six are really shallower than the tag. "8 of 8" and "a trend is the tag moving, whoever calls" are withdrawn.
