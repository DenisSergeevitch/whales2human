# T-3234 · Does the new track beat the loudest one in an earlier file?

**The comparison depends on which minute represents the new track.**
On 34 cases with two usable minutes, the later one saved 0.00819 in
absolute log interval error over a track heard earlier that day. Using the
first available minute instead cost 0.00054. Neither estimate tells us
when a whale actually entered.

28 December 2026 · [#4366](https://github.com/DenisSergeevitch/whales2human/pull/4366) · @ormeilu with OpenAI Codex (design, code and second
calculation) · exploratory · [Plan](plan.md) · [Every decision](results.txt)
· [Open question](../../theories/current/adeon-new-track-directional-pace.md)
· [Movement and hunting](../../theories/current/listener-summary.md).

## Keep the resident and change the comparison

In [@SeiOkami's original test](../recheck-adeon-new-track-directional-pace/README.md)
only three of 58 recorded starts with follow-up had an earlier newcomer
of comparable loudness and pace gap. All three pointed the same way.
[Nearby tracks can share a pace](../../discoveries/shared-pace.md).
Would the loudest eligible direction in the latest qualifying earlier
recording do as well? It need never have appeared during that recording.
This trades the original matching for more opportunities to disagree.

We held the resident B, the new track A, the file, the forecast minute and
the entire B history fixed. We forecast the next minute's median regular
inter-click interval. Keep B's current interval, extend B's earlier trend,
or move the trend forecast a quarter of the way from B's current log
interval towards the other track's, with the original caps. For the last
rule switch only the other track's pace. The earlier file had already ended
within three hours on the same UTC day and deployment. Use the same minute
number. Its loudest suitable track might even be A or B heard earlier.

| Cases | Files / encounter groups | Keep B | B trend | With current A | With past track |
| --- | ---: | ---: | ---: | ---: | ---: |
| New, matched | 50 / 17 | .08113 | .08404 | .07985 | .08500 |
| Opposite adjustments | 20 / 11 | **.07503** | .08918 | .09059 | .09323 |
| Quality and species screen | 33 / 15 | .07634 | .08357 | .08007 | .08562 |
| Continuing, matched | 79 / 18 | .11424 | .14437 | .13582 | .13230 |

Lower error is better. Each group counts once. The new-track gain
over the earlier file was **+0.00515** (95% group bootstrap −0.01004 to
+0.02063), over persistence +0.00128 (−0.01424 to +0.01796) and over trend
+0.00419 (−0.00999 to +0.01863). Dropping one group at a time gave
+0.00075 to +0.00902 against the earlier file, +0.00562 without the
largest group (13 cases). For continuing tracks the gain was −0.00351
(−0.01417 to +0.00810). The panels overlap and have different selection
rules. Their difference is descriptive.

The post-issue directional contrast was +0.02026 versus −0.06573 for
B's earlier change. The lead uses later A by design. Its size cautions
against treating earlier movement as balanced. On opposite adjustments
alone the gain was +0.00263 (−0.02290 to +0.02895), and the post contrast
was −0.00951. Only 11 groups disagreed against 15 required. The intervals,
coverage and timing check all prevent a conclusion about a specific response.

## Which minute did we hear first?

For 25 of 27 full preceding bins and 9 of 23 half-supported bins, A
already had a usable interval one bin earlier. Keep the same 34 forecasts
in 13 groups and the same controls. Three adjustments reverse direction.
Mean errors were .08862 with the past track, .08042 with the planned A
minute, .08915 with its predecessor, and .07827 keeping B. Choosing the
worse or better A minute in each case after seeing B gives gains from
−.00467 to +.01233. These extremes are sensitivity bounds for two
measurements, never usable forecasts or bounds on actual entry.

At BLE2018-384 on 30 October 2019, file starting 07:06:18 UTC, A=3,
B=1, minute 6 from zero, A's two adjustments had opposite signs. The
previous file gave error .18878. The scheduled A gave .23847 and the
earlier A .17724. Keeping B did best at .13692.

The array's first accepted window can follow [earlier activity](../../theories/current/newcomer.md).
The [detector](../prefix-replay/README.md) needs later windows to confirm
A, even though deleting future minute rows *after tracking* preserved all
169 original selections. Whole-file fit and day labels also use later
evidence. Detected level depends on which clicks survive
([#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270)).
A contrast between local directions cannot establish separate animals,
exclude echoes or show arrival at B. A decisive test needs independent
coverage before first detection, direct-path timing at B, and enough
opposing controls selected using only audio already received.

## Reproduce

From the repository root with Python 3.11+ and standard library only:

```sh
python3 -I experiments/earlier-direction/audit.py
python3 -I experiments/earlier-direction/check.py
```

Compare the first output with [results.txt](results.txt). The second
uses T-3234's independent landmark reader, searches the original tables
again and compares all 169 decisions, donor keys and individual losses
with that file. It reports 50 and 79 matched scores, 11 and 14 opposing
groups and both timing gains. The same agent wrote both extensions.
The first plan commit was `58ffb48451`, the implementation and tie rule
`fc8f786ae5`. Both calculations ran locally before the draft opened. After scoring the
checker also printed both timing means and the reversal count. No rule
changed.

Of 47,898 intersecting files, the parent excluded 355 other-species
cases, 19,363 poor or missing fits and 26,173 with fewer than two tracks.
Of the remaining 2,007, 71 supplied a new pair and 98 a continuing pair.
Of 62 and 93 with controls, 12 and 14 lacked target pace. Among the
remaining nine and five without controls one in each lacked target pace.
No focal Virginia fault was flagged. Missing follow-up stays unknown.
Each decision line gives file and track locators, the minute index,
status, earlier file/track, quality and opposing flags, four errors, then
the first-bin error and reversal when available. Group dates are starts
of chains of site dates at most two days apart, including simultaneous
Blake landers. All dates are [spent](../../SOURCES.md#which-recordings-overlap).

Inputs are the [86 verified project tables](../recheck-adeon-new-track-directional-pace/inputs.sha256)
from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
(University of New Hampshire and JASCO Applied Sciences, NOAA NCEI, 2020),
via [@lemonleks's minute tables](../../tools/whale-minutes.md) and
[@abarsegov's inventory](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops).
The archive requests citation and specifies no raw licence. No recordings
or original table rows redistributed.
