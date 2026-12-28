# Check the counts for T-3424

[Report](../../theories/failed/turn-context.md) · [Plan](plan.md) · [Source ledger](../../SOURCES.md#s3424v-turn-videos)

From the repository root run `python3 -I experiments/turn-context/check.py`.
Only the standard library is needed. The input is [blocks.csv](blocks.csv).
The script reconstructs the eight-second grid, checks both ratings against
each decision, recounts the flags and compares each upload with [counts.csv](counts.csv).
It prints all five primary warnings including the four excluded ones.

* id and time are the upload ID and anchor in seconds. Preserve leading zeros in both ratings and the copy mask.
* Each rating gives A before, B before and B after, in that order. 1 means a turn, 0 no turn, ? uncertain and - unavailable. Both A-before ratings must be zero with an agreed definite B outcome. B-before disagreement alone did not exclude a block.
* decision records the manual review. include retains the block. cut marks an edit, single a missing pair, partial an incomplete view, identity a disputed neighbour, continuation ongoing movement, movingA a prior turn by A, unclearA uncertain prior motion and unclearTurn an unresolved outcome. These recorded reasons require visual review to reassess. In these data the rating rule reproduces all 17 exclusions.
* n25, n80 and n120 are peak counts by minimum spacing in milliseconds. copy_mask is in chronological n80 order. Each 1 flags a possible copy and each 0 retains a peak. The two totals are suspect and retained. The screen does not identify physical echoes.

Expect 26 blocks, 9 kept, 0 agreed turns among them. Above 20 peaks for
25, 80, 120 ms and the copy screen respectively expect 10/3, 5/1,
0/0 and 0/0 (all/kept). The sole retained warning is xMW8qHca56c
at 132 s. Both observers scored no new turn. Of 21 peaks, 8 were
flagged, leaving 13. The two prior B ratings differ here.

Passing a directory of original observations.csv, new.csv and echoes.csv
also checks the corresponding local columns at zero shift. We regenerated
the peak-level flags from fresh WebM downloads on 27 December 2026.
The container hashes differed from the originals. All 75 peak-count rows
including time shifts and all 26 original copy summaries matched exactly.
The original sheets did not store the positions of individual flags.

## Manual and signal checks

Use full nonoverlapping blocks from the beginning of each upload with
anchors 4, 12, 20 s and so on. Two separate Codex observers saw silent
frames at 1, 2.5, 3.98, 4.5, 5, 6, 7 and 7.94 s within each block.
Order the largest two bodies by visible centre at 3.98 s. Judge changes
in projected axis of roughly 20 degrees before and after the anchor.
Exclude cuts, uncertain A motion, ongoing or disputed turns and lost
identities. The 17 exclusions were 5 unclear A, 3 unclear outcomes,
3 cuts, 2 single bodies and one each for continuation, partial view,
prior A motion and disputed identity. Camera motion was judged visually.
The observers share a model. This is not a calibrated three-dimensional angle.

Use FFmpeg signed 16-bit mono at 44.1 kHz and the
[pinned detector](https://github.com/mussolene/whales2human/blob/12440e8fc172e4f2767ea7f9d6f9e175fc329d7c/experiments/turn-window/refit.py)
on the three seconds ending immediately before the anchor. Reset the
3-15.5 kHz filter each time. For the copy sensitivity check compare
each retained peak with equal or stronger candidates 3-120 ms earlier
in the same window before spacing. Flag an absolute cosine similarity
of at least 0.8 on 88 filtered samples centred at the peak, allowing
the earlier centre to shift up to five samples either way. Require
complete windows and do not replace discarded peaks. This does not
separate echoes physically. Longer spacing alone limits the possible count.

The original six examples, screening of crossings and literature review
are context. They are not additional rows in the public recount.
