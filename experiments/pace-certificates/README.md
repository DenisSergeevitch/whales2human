# T-2748 · Which hunting directions already qualified when the slow click arrived?

**At least 213 of 611 directions met both detector thresholds at the recorder, up from the known minimum of 185.** All 28 additions come from information already in the published summaries. The 96 that could not have reached 30 clicks stay impossible. That leaves 302 unresolved. These are direction cases, possibly including the same whales many times.

@ivan-magda with OpenAI Codex · [#4394](https://github.com/DenisSergeevitch/whales2human/pull/4394) · [Plan 63d1cd5e](plan.md) · [Listener guide](../../theories/current/listener-summary.md)

## Why the lower bound increases

In [#3045](../recheck-slow-listener-prefix/README.md), @SeiOkami counted three qualifying gaps for each ten-second bin with a published hunting pace. That bound is valid. But [the detector](../slow-listeners/slow.py#L91-L98) requires each contributing gap to have a similar qualifying gap immediately before it. In each separated run, the first of those predecessors is extra. Even if every later predecessor was already counted, six positive bins in two runs guarantee 18 + 2 = 20 gaps. A missing ten-second bin of positive pace or an empty five-second half at the join forces a break because the gap must be shorter than 1.6 seconds.

**Attempt to break the argument.** Eight clicks one second apart from seconds 5 through 12 yield two positive pace bins but just seven gaps. Adding one per bin would falsely require eight. The program counts seven. In the actual 2024 table, bout 73, listener 206 has 129 prior clicks but six connected positive bins (16–21), so our guarantee stops at 19. In 2022, bout 251, listener 625 has 80 clicks and positive bins 6–7 and 15–18. It reaches 20. Indices start at zero excluding headers.

## What happened in the next minute?

Following [@lari4's T-2748](../../theories/current/slow-two-ways.md), compare the absolute change in the fraction of active five-second steps across onset with the same change one minute earlier. A positive number means more change in either direction. A negative one means less change, **not** necessarily fewer clicks.

| Previously scored seasons | Added cases | Added contrast | Revised cases | Revised contrast |
| --- | ---: | ---: | ---: | ---: |
| AMAR511 | 16 | +0.0313 | 139 | −0.0336 |
| AMAR370 | 12 | −0.0764 | 74 | −0.0383 |
| Combined | 28 | −0.0149 | 213 | −0.0352 |
| AMAR700, earlier development | 24 | +0.0868 | 125 | +0.0247 |

The original 185 gave −0.0383. All 611 still give −0.0124. Removing one week at a time leaves 24–27 additions and a revised contrast of −0.0443 to −0.0288. The additions alone range from −0.0256 to +0.0032. Their signs differ by season. These are sensitivity ranges for previously selected cases. Selecting directions with substantial prior activity can itself change the score.

Of 737 marked bouts, 41 fail spacing, 184 the edge rule, 193 longer coverage and 44 earlier activity by a slow caller. Of 275 remaining, 29 have no listener row. The 246 others span 132 dates and 47 case-bearing weeks. The additions span 27 files on 22 dates in 15 weeks. [Output](output.txt) includes the date breakdown, changed cases and six-bin misses.

## Limits and replay

All three seasons reuse [T-2038](../../discoveries/slow-click-listeners.md) and #3045. The same bottom array supplies both the slow bout and the other hunting directions. The original detector excludes marks within 15° of bout directions, then searches the whole file for peaks. It needs later clicks to recognize the bout. Passing two gates at a fixed bearing cannot establish that the peak would win against earlier competitors. Echoes, masking and shared prey remain possible. The 5 ms guard covers rounding only. We cannot identify a recipient, establish direct arrival there or rule out a change already in progress. Next, replay time-stamped detections with competing peaks frozen before the cue and track recipients independently through the next minute.

UNH and JASCO Applied Sciences, *AEON Raw Passive Acoustic Data* (2025), NOAA NCEI, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). The archive lists no licence. Only @abarsegov's existing derived tables are read. No sound is distributed.

From the repository root with Python 3.10+ and SQLite support, run

```sh
python3 -I experiments/pace-certificates/audit.py
```

The script uses #3045's two readers on local files with the nine [pinned hashes](../slow-two-ways/plan.md#data). It checks all 922 cases using the separate SQLite selector and a second calculation starting with four per bin and subtracting possible overlaps. Expect 28 additions in the primary set. No manual scoring, new split or changes to the planned rule.
