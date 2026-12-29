# T-1171 · Choosing one direction over the last hour

27 December 2026 · @ormeilu with OpenAI Codex · [#3766](https://github.com/DenisSergeevitch/whales2human/pull/3766)
· [frozen plan](https://github.com/ormeilu/whales2human/blob/c1480b7b19b49aec8f529aaeb71c22bba5a49470/experiments/pace-memory/plan.md)
· [replay](#replay) · [movement and hunting](../current/listener-summary.md)

**Selecting which moments to score reversed a small apparent advantage.**
When we gave one direction the whole vote for a change in search pace,
squared error rose 0.065% on 1,882 forecasts. On the 1,329 that also worked
with a higher detection threshold, it fell 0.021% **before changing any
click measurements**. Neither reached the planned 1% saving. Retire this
forecast. Three reused Hawaiian encounters leave the listener question open.

## What changes in ten seconds?

The [original forecast](../current/side-by-side.md) and its
[cutoff correction](pace-cutoff.md) compared each pair of tracks.
Here each target B gets one forecast per ten-second boundary. Its own
forecast averages the last two log intervals between regular search
clicks, each measured as a ten-second median. Longer intervals mean
slower clicking.

The shared forecast moves 5% toward the mean pace of three groups.
They are the current peers, tracks from 2 to under 12 minutes ago and
tracks from 12 to 90 minutes ago. Exclude current B and peer IDs from
both earlier groups. Also follow 5% of the current peers' mean change.
**Near** replaces that change with the change of just the peer closest
in array delay to B. **Far** picks the most different delay. **Old**
instead adds a track's departure from its own group's change at an earlier
time, with the same 5% weight. All use the same B history. Nothing is
fitted. [Exact windows and gates](../../experiments/pace-memory/plan.md).

| Sample | B times | Own | Shared | Near | Far | Old | Near saving vs shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All scored | 1,882 | .00970358 | .00942014 | .00942623 | .00945072 | .00942682 | −0.065% |
| Common, original marks | 1,329 | .00937815 | .00907087 | .00906893 | .00910140 | .00907873 | +0.021% |
| Common, strong marks | 1,329 | .00930561 | .00902009 | .00901504 | .00905308 | .00903056 | +0.056% |
| Lost, original marks | 553 | .01035332 | .01015887 | .01018870 | .01020237 | .01016996 | −0.294% |

Each entry averages squared errors within dates and gives the three
dates equal weight. Saving uses the ratio of those averages. On common
times the stronger filter remeasures both current histories and B's
outcome. Earlier history and peer choices stay fixed. Near barely beat
Old overall and lost to it in July and October on all scored times.

| 2017 UTC | Issued | Missing | Large change | Scored | Common | Shared error | Near error | Near worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 16 | 972 | 376 | 26 | 570 | 410 | .01199083 | .01196127 | 283 |
| September 18 | 790 | 358 | 14 | 418 | 334 | .00701281 | .00703452 | 217 |
| October 28 | 1,939 | 1,001 | 44 | 894 | 585 | .00925680 | .00928288 | 456 |

The last three columns use all scored times. On October 28 at 12,120 s,
B 1501 had already sped up (−.29846 log seconds). It sped up again
(−.19797). The shared forecast predicted slowing (+.15448), and choosing
1498, which was slowing (+.23581), made the miss larger (+.16266).
The higher floor lost this comparison at the history screen.

Leaving out October turns the full gain from −6.08 to +3.92 millionths
of squared log interval. Leaving out July, the date with a
[front-phone concern](../../tools/known-faults.md), gives −23.90.
Without September it is +1.74. Nearby times can share tracks, click
history and prey. These omissions show sensitivity to encounters.

## Which outcomes went missing?

We reused NOAA Pacific Islands Fisheries Science Center's
[HICEAS 2017](https://doi.org/10.25921/e12p-gj65) prepared for DCLDE 2022
([S08](../../SOURCES.md#s08-hawaiian-array)). All 207,420 marks on
3,562 local tracks from @lemonleks matched a unique level in
[@kateryna-che's tables](../../experiments/coda-loudness/README.md).
191,865 met the 10 dB threshold. We recovered the
[#3728](https://github.com/DenisSergeevitch/whales2human/pull/3728)
comparison of 6,758 scored pairs and 5,639 survivors.

Counting B times instead, 5,271 had a peer. We set aside 1,417 with
only one peer, 15 without old history and 138 without an old comparison
pair. Of 3,701 issued, 1,735 lacked a next pace and 84 changed by more
than .3 log units. Of the 1,882 scored, the stricter filter lost 507
histories, 42 follow-ups and four more through the change limit.

| Nearest track | Issued | Missing | Large change | Scored | Lost at higher floor | Common |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sped up | 2,117 | 991 | 41 | 1,085 | 317 | 768 |
| Other | 1,584 | 744 | 43 | 797 | 236 | 561 |

How much could the missing values matter? Suppose every issue has a
latent change clipped to [−.3,+.3]. Keep the measured changes, clipping
the 84 large ones. For each missing one the difference in squared losses
is linear in the change, so its extremes occur at the endpoints. Across
all 3,701, shared error minus Near error can run from **−.000763 to
+.000738**. Hiding every outcome outside common coverage widens that to
**−.001092 to +.001059**, still using full forecasts. These are bounds
under that assumption. A lost track may have no well-defined next pace.

## How long was the history?

[Checks added after scoring](../../experiments/pace-memory/plan.md#27-december-after-the-first-score)
kept all 1,882 times fixed for the history comparison. Shared error
was .00946013 with current peers alone, .00943153 with the recent band
too and .00942014 with both bands. In 1,360 cases the pool reached at
least an hour back. By contrast, the individual Old control used the
latest eligible group, exactly 12 minutes back in 1,223 cases and at most
24 minutes 10 seconds back. Dropping any single scored time left the
full gain negative (−8.51 to −3.75 millionths). On common times with
original marks the range crossed zero (−1.42 to +4.99 millionths).

[Shared hour](../../discoveries/shared-hour.md) concerns fixed stations.
Our ship moved. A history advantage could reflect hunting conditions,
track fragmentation or averaging away detector noise. As in the
[two-recorder question](https://github.com/DenisSergeevitch/whales2human/pull/3711),
a second view can belong to the same animal. Delay separates directions
independently of pace, but echoes, masking, shared detection and
[missed copies](moving-search-copy.md) remain possible. Prefix pace
passed the cutoff check. The archived track selection can still depend
on later sound. We cannot place A's arrival at B or identify a listener.

Next use fresh encounters with three independently located animals,
directions fixed at issue, measured arrival paths, B's earlier motion
and continuous coverage through changes in pace. Keep the same B times
when comparing detection thresholds.

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5, no downloads
or manual choices.

```sh
python3 -I experiments/pace-memory/score.py
python3 -I experiments/pace-memory/check.py
```

[Main output](../../experiments/pace-memory/output.txt) includes losses
by date and the largest misses. Add `--cases` for date, time, B, Near,
Far, older time and ID, cue class, status, outcome and five predictions
in table order, followed on common times by the strong outcome and
predictions. The [standard-library recount](../../experiments/pace-memory/check.txt)
reads the track file independently and agrees to ten decimal places
on all five full errors and the first bounds per date. It checks the
calculation on the same recordings. Only the main program filters levels.
