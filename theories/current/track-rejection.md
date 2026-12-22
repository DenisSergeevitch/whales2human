# T-717 · Rejecting two recent tracks

**Among 134 matched marks outside both tracks, rhythm ranked them above
resumptions 86.6% of the time and shape 78.4%, averaging within each outside
mark first.** Inconclusive across dates.

[Plan](../../experiments/track-rejection-plan.md) ·
[Replay](../../experiments/README.md#rejecting-two-recent-tracks) ·
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) ·
[#717](https://github.com/DenisSergeevitch/whales2human/pull/717)

## Test

In [#636](https://github.com/DenisSergeevitch/whales2human/pull/636) and [#652](https://github.com/DenisSergeevitch/whales2human/pull/652) a third row meant a forced-choice error. Can we instead
flag marks belonging to neither of two recent rows? The outcome is row
membership, distinct from focal status in [#589](https://github.com/DenisSergeevitch/whales2human/pull/589). At each target take the two
rows seen most recently among rows with two past marks and a mark in the
past three seconds. Use their last two marks. At target +3 ms, compute
mismatch to the better-fitting row by each of three rules. Hide row endings
and target label.

Shape uses one minus mean peak absolute correlation with the two pulses,
level the mean absolute dB distance, rhythm the absolute log ratio of time
since last mark to the row's preceding gap. Also test age since the latest
reference. Within file and 100 ms age band, compare every outside mark to
every resumption. Greater mismatch for the outside mark wins, ties count
half. Average per outside mark, then equally across outside marks. Require
at least 20 matched outside marks on each date, over 65% wins for shape and
a lead over every rival per date and after deleting each recorder.

## Matched events

Of 4,421 marks, 2,496 lacked history and 51 failed quality checks, including
a competing mark within 6 ms. There were 1,560 resumptions and 314 outside
marks, of which 180 had no comparable resumption. All matched cases were
under 500 ms old.

| Date | Matched / outside | Comparisons | Shape | Level | Rhythm | Age |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 May | 128/298 | 8,735 | .794 | .697 | .869 | .664 |
| 23 May | 6/16 | 173 | .582 | .565 | .801 | .580 |

The second date missed coverage. Even on the first date rhythm led. At
sw140a clip 2 row 15 click 2, shape lost all ten contests and rhythm won all
ten. On 63 matched row openings alone the rates were .782 vs .890. Removing
comparisons sharing any of the five marks gave .779 vs .862 over 8,629
comparisons. Removing sw140b left only 12 matched events with .500 vs .838.
Its clips 25 and 36 contributed 78 of 134 events.

Reusing histories means 8,908 comparisons supply far fewer independent
observations. A changed path can raise shape mismatch, while a new row may
break rhythm even for a continuing whale. These are conditional rankings.
They give no operational false-alarm rate.

## Limits and check

Both dates were already studied. Keep each day together and exclude
alternate views as in the launch inventory. No training or independent
replication. First-sheet rows can reflect annotation practice or multiple
paths from one source. No reliable caller identities, assigned listeners or
behavioral outcome. Test rejection on fresh dates with documented third
sources.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile reconstructed both
histories separately by binary search, then reproduced the 134 matched
targets, stratum counts and all four event-level rates to five decimals. The
public script uses ffmpeg and gave byte-identical output on rerun.
