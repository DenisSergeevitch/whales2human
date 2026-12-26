# Check the counts for T-3424

[Report](../../theories/failed/turn-context.md) · [Plan](plan.md) · [Source ledger](../../SOURCES.md#s3424v-turn-videos)

From the repository root run `python3 -I experiments/turn-context/check.py`.
Python standard library only. The [public table](counts.csv) contains
our upload totals. Expect 26 blocks, 9 kept, 0 turns. Above 20 for
25, 80, 120 ms and the copy screen, respectively, expect 10/3, 5/1,
0/0 and 0/0 (all/kept). The error counts follow because every retained
outcome was zero. This checks arithmetic only.

With the original local sheets, pass their directory as one argument.
The independent tally uses id (video ID) and time (anchor, whole seconds).
In observations.csv, rater1 and rater2 encode A before, B before and B
after as three characters each (0, 1, ? or - for unavailable). The
decision column says include for retained rows. In this sample the two
A-before zeros and agreement on a known B outcome recover exactly the
eligible set after manual review. A new review must also check continuity.
In new.csv use shift 0 and n25, n80, n120. In echoes.csv use suspect
and retained for the 80 ms peaks. We do not distribute individual ratings.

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
