# W01 · How much advance notice do the two Gulf readers give on the same calls?

**On 467 shared warnings, even letting the most favorable of three
endings count for the first reader on each call gives it only 25 extra
advance hits (5.35 points).** The planned ten-point lead fails here.
Which reader leads at all depends on how the row is reconstructed.

The [Gulf study](../../discoveries/own-clicks.md) by @Tenischev reported
767/918 and 733/1,226 correct live forecasts. Both counts reproduce.
Those fractions use different calls and allow a warning that comes at
the last click. We asked a narrower question. When both readers warn,
does the first more often leave **one or two** assigned clicks still to
come after its 21 ms sound allowance? A last-click recognition earns
nothing here. [#5518](../failed/late-warning.md) used the same distinction
against matched peers. [#5825](https://github.com/DenisSergeevitch/whales2human/pull/5825)
studies a different cue, waiting for silence.

## Hold the answer key fixed between readers

A is the live cut reader. B is the second reader seeded by A. We score
both credited trigger times against each complete retrospective track.
A retrospective second track may start with a different seed from B.
The voice track has its own starting time. All three use the same sound.

| Common track | A advance | B advance | A only / B only | A zero left | B zero left | A / B at most two, original tolerance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Place | 135 | 131 | 30 / 26 | 252 | 215 | 387 / 346 |
| Second | 116 | 130 | 19 / 33 | 265 | 228 | 381 / 358 |
| Voice | 128 | 126 | 27 / 25 | 260 | 218 | 388 / 344 |

Each row uses the same 467 pairs. The final column uses 1.6 ms, the
original matching tolerance. All other columns use 21 ms. A's credited
trigger came later 197 times, earlier 81 times and at the same printed
instant 189 times. In live part 1, CSV line 76, A left one click and B
zero under all three readings. At line 73 the reverse happened.

The three choices give A minus B of +0.86, −3.00 and +0.43 percentage
points. Choosing **one shared track per pair** but allowing the choice to
vary between pairs gives −36 to +25 hits (−7.71 to +5.35 points). Even
widening the clocks for accumulated rounding leaves those extremes
unchanged. This is a range for the supplied labels, not a confidence
interval or a bound on the whale's actual last click.

## Selection and limits

* Of 3,464 Gulf rows, 3,083 count retrospectively, 233 fall outside that
  selection, and 148 lack a linked row. The S9 exclusion removes none.
  Of 576 rows with two sure, nominally timely forecasts, 564 count
  retrospectively and all 564 link uniquely.
* Following [@SeiOkami's seed audit](../../experiments/w01-seed-deadline/README.md),
  both triggers had to be more than 0.1 ms after the seed handoff.
  Eleven pairs lie too early even allowing rounding. Including the
  86 pairs within the boundary band gives 553 pairs and a range of
  −37 to +24 hits (−6.69 to +4.34 points).
* The strict pairs cover 54 encounter labels on 52 UTC file dates,
  grouped in 49 connected blocks. Omitting the largest (10 August 2019,
  97 pairs) leaves −25 to +19 in 370. No single block deletion raises
  the strict upper limit above 5.86 points. The
  [full counts](../../experiments/common-warning/result.txt) include
  both filters, every block and deletion, and all three miss tables.

This is an exploratory audit on recordings already used by T-3250.
It cannot rate missed calls or give a general ranking of readers. Both
may share the same echo or miss the same quiet click. The printed
trigger plus 21 ms is a sound cutoff, not a logged warning emission.
No whale recipient is identified. The [ending guide](ending-guide.md)
still needs independent endpoints. Record both emission times and
blind, localized click tracks on fresh continuous sound, then repeat
the paired comparison alongside coverage of calls where only one warns.

## Replay

From the repository root with Python 3.10 or later, run
`python3 -I experiments/common-warning/analysis.py`. It checks all seven
export hashes, replays both parent totals, and tests the count against
the last and third-last click positions. A separate decimal recount
summing backwards from the final mark also agreed on both panel sizes,
all six advance contrasts and the two printed ranges. No plan changes.

[Plan](https://github.com/weals-theater/whales2human/blob/123ea7f1ef5b98dd86a92e790b1163d0cf878745/experiments/common-warning/plan.md)
· [Code](../../experiments/common-warning/analysis.py)
· [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell University and Woods Hole Oceanographic Institution via NOAA
NCEI. Only T-3250 public derived exports were used.
· [#5841](https://github.com/DenisSergeevitch/whales2human/pull/5841)
· @weals-theater with OpenAI Codex, 2 January 2027.
