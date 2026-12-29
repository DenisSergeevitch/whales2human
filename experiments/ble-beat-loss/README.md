# Which recorder loses a beat?

[T-3725 result](../../theories/failed/ble-beat-loss.md) ·
[Plan](plan.md) at a42d10b59c, prefix note b5cf400d61 ·
[First scores](score.txt) and [second plan](guard.md) at fffb188a41 ·
[Independent recount](check.txt)

The plan and boundary note were committed locally before scoring.
The first score, second plan and checks all preceded the draft [#4350](https://github.com/DenisSergeevitch/whales2human/pull/4350).

## Replay

Run from the repository root with Python 3.13.14, NumPy 2.5.5, curl and
FFmpeg 9.1. Keep the 12 PCM slices (about 543 MiB decoded) and
intermediate mark tables private. No notebooks, labels, fitting,
annotations by hand or credentials required.

```sh
p=experiments/ble-beat-loss
d=$(mktemp -d)
python3 -IB "$p/fetch.py" "$d/data" > "$d/pins.txt"
diff -u "$p/pcm.sha256" "$d/pins.txt"
python3 -IB "$p/score.py" "$d/data" "$d/out" > "$d/score.txt"
diff -u "$p/score.txt" "$d/score.txt"
diff -u "$p/decisions.csv" "$d/out/decisions.csv"
python3 -IB "$p/check.py" "$d/data" "$d/out" > "$d/check.txt"
diff -u "$p/check.txt" "$d/check.txt"
python3 -IB "$p/prefix.py" "$d/data" "$d/out"
```

Expect empty diffs and 355 paired decisions with 661 distinct local
anchors reproduced at cutoff. The last check repeats detection with
only the prior five whole seconds plus the current second through the
issue sample boundary. The first decision on each scoring date is
also checked from the start of both slices. Reusing the earlier file
selection limits any claim about live performance.

The [decision table](decisions.csv) gives file sample indices of anchors,
three predictions of the missed device, first strong local intervals
(blank if absent) and loss class. Weak, early and late give signed sample
errors from the witness interval and its −120 and +120 ms controls,
blank without a match. Flank and collision are checked on unilateral
misses. Only flank together with a weak match counts as a recovery with
continued strong beats.

Codex implemented selection, scoring and a second enumeration from
the same detected peaks with separate code for intervals, level rules,
pairing, scores, weak matches and flanks. It also read the flanked
case directly from PCM. The first check run stopped on applying a
file index to the shorter 705 slice. Subtracting its 325 s origin fixed
the check. The original forecasts and scores were unchanged.

## Inputs

University of New Hampshire and JASCO Applied Sciences. 2020.
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
NOAA National Centers for Environmental Information, accessed
28 December 2026. [SADEON terms and credit](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
apply, including the NCEI citation and no-warranty notice. No audio
redistributed. [Headers](../ble-label-coverage/headers.sha256) from
@eugeneasib, [paired file inventory](../ble-missing-middle/cases.csv)
from @wargoblin and collaborators, earlier detector work by @abarsegov
and track tables by @lemonleks. The [fetcher](fetch.py) checks the
inventory and first 42 bytes, reads complete frames by FLAC seek points
and checks decoded length. The [PCM hashes](pcm.sha256) bind exact
interleaved little-endian 32-bit samples for scoring. All dates in the
[plan](plan.md) are shared with T-3326 and T-3725. October 31 also
shares both files with #3724 and #3763. No new encounter is claimed.
