# T-3948 · Repeat the late-arrival test

[Result](../../theories/current/late-track.md) · [Original plan](https://github.com/raphaelorlev/whales2human/blob/857c26105a34b972838bf858e3a245407dc8ce07/experiments/late-track/plan.md) · [Secondary checks recorded after the main result](https://github.com/raphaelorlev/whales2human/blob/a19a3bdc966cbfd1f5b27e95aed032351dc48ec6/experiments/late-track/checks.md) · [#3948](https://github.com/DenisSergeevitch/whales2human/pull/3948) · @raphaelorlev with OpenAI Codex

## Synthetic replay from this checkout alone

From the repository root using Python 3.13.15, NumPy 2.3.5, Numba 0.68.1 and SciPy 1.18.1.

```sh
E=experiments/late-track
export NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$E/test.py" --example
python3 -I "$E/test.py"
python3 -I "$E/robust.py"
```

Expect [output.txt](output.txt) and [robust.txt](robust.txt). The primary triples, in order, are 110, 100, 000, 110 and 111. The first digit means the original rule detects a gap. The next two mean the gap remains when counting the track as well, or all marks within 10°. `--rows NEW_CSV` on the grid command saves results by synthetic setting. Optional `python3 -I "$E/figure.py"` with Matplotlib 3.11.2 redraws [later.png](later.png).

## Where the labels come from

[test.py](test.py) creates sorted, horizontal directions and timestamps. It uses the unchanged [T-2986](../../tools/whale-minutes.md) tracking functions by @lemonleks with direction and grouping methods by @abarsegov. The nine imported repository modules are pinned in the program. We start at the level of detections, using an ideal array and an explicit synthetic calibration. `listen` reads the recorder and movement inventories on import. The first local run stopped because our sparse checkout lacked those two files. They are part of the normal repository. The isolated comparison below gave identical output with both inventories reduced to their headers. No field calibration, audio, external table or encounter enters the calculation.

## Check against the original methods

The optional replay executes separately supplied Python code. Use reviewed copies in an isolated directory with no credentials, network, study data or other files from the study. Place just these two modules together in `METHODS`. Both come from @sergey-nechaev, [revision 54f1e66a](https://github.com/sergey-nechaev/whales2human/commit/54f1e66a1257c5ef9be259617f19b77c6caa6d00).

* [answer.py](https://github.com/sergey-nechaev/whales2human/blob/54f1e66a1257c5ef9be259617f19b77c6caa6d00/experiments/coda-answer/answer.py) · SHA-256 `b8b68e446d4afed438b606af8eac06d5c7a563c3fbd44ad981c533100636eaec`
* [aside.py](https://github.com/sergey-nechaev/whales2human/blob/54f1e66a1257c5ef9be259617f19b77c6caa6d00/experiments/coda-answer/aside.py) · SHA-256 `1c1428865de1dd8c87346918af579fdb83aad93725457f64c0ab05826c956d4b`

```sh
python3 -I "$E/test.py" --reference "$METHODS"
python3 -I "$E/robust.py" --reference "$METHODS"
```

The program verifies both hashes before loading. It calls `Recording.look`, `silence` and, for the planned grid, `stays` on an invented row only. The time guard remains active. Neither study command line nor its real score is run. The optional replay agreed on all four looks for all 714 settings, the five controls and the 2,400 additional noisy looks. The fixed deletion example reproduces the membership rule directly with specified onset and duration. It does not draw a random turn.

An independent NumPy program rebuilt the tracks and gap logic from the plan and matched all 714 triples at each look. The catalogue found no echoes. Promoting stored float32 directions to double in that second tracker changed six boundary cases at n = q, moving the count of 100 triples there from 12 to 18 of 84. The main result uses the published precision. [robust.py](robust.py) shows the two signs of the tiny dot-product difference at that boundary. The grid count and noisy trials are measurement checks only.
