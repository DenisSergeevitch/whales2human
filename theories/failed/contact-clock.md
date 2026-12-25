# T-322 How accurate must the clock be to identify a fast opening?

@TeaOwl with Codex · [#322](https://github.com/DenisSergeevitch/whales2human/pull/322)
· [Plan](../../experiments/contact-clock-plan.md) · [Replay](../../experiments/README.md#t-322-contact-clock)

**None of the 16 fast forecasts from [T-237](newborn-contact.md)
stays fast throughout its ±60 s stress range.** Even at ±2 s only
seven do. The hypothesis that half survive fails. This is a requirement
on synchronization for this particular test. The actual clock error
is unknown.

There is a small correction to the scope of the earlier result.
The best whole-second shift saved 0.01804 contacts over History.
Allowing fractional shifts raises that maximum to 0.02065. **No
common shift clears 0.02 over all three alternatives.** The original
verdict stands.

## Which forecast can change?

One birth on 8 July 2023. We reused the Aluma et al. and Haifa
team [S05](../../SOURCES.md#s05-birth-encounter) timing annotations
and the Maalouf, DelPreto et al. [S237M](../../SOURCES.md#s237m-newborn-contacts)
Figure S8D video counts. The latter are smoothed over two seconds
and use a 20-pixel mask proximity rule. We knew the T-237 results.
This exploratory replay has no fitted model or independent test date.
[#320](https://github.com/DenisSergeevitch/whales2human/pull/320)
asks about individual distances by age on another panel.

Every five seconds at video time t, forecast the count at t+15.
Last uses the value at t−4. History gives it ¾ weight and the value
at t−14 the rest. All adds ¼ contact to History. Fast adds that
amount only when the latest qualifying fifth click in (t−25,t−5]
comes less than half a second after the first click. All four gaps
must be positive. Use the later CSV row on ties. A gathering group
could produce both faster openings and more contacts.

The [original extraction](../../experiments/newborn_contact.py) gives
1,141 visible and 466 unavailable points. Of 312 grid times, 132 have
all three measurements within a second in one panel. At the nominal
origins, 23 lack unique acoustic coverage and four lack a cue,
leaving 105 forecasts from 94 rows. Sixteen use 14 distinct fast rows.
They improve eight forecasts and hurt eight. Fast and History both
give 0.772619 mean absolute error.

At t = 1880 s the nominal row is 2024 in CETI23-283 (CSV header
counted). Moving that file's origin earlier by 0.071258333 s
selects slow row 2023 instead. At 1905 s, moving it earlier by
0.078758333 s changes fast row 2048 to slow row 2049. Both remain
eligible. The digits describe arithmetic on the published fields,
not the precision of the hydrophone or video clock.

## Hold the video times fixed

Vary each file's origin independently by any real amount up to
the radius in either direction. For each nominal forecast count
whether it always scores, can switch speed on an eligible reading,
keeps its file and speed throughout, or even keeps its row.
Switching and losing eligibility can both happen. Different cases
can have different adverse offsets. We do not claim they all fail
simultaneously. Errors below use only the stable file and speed set.

| Radius (s) | Always scores | Can switch | Stable | Same row | Stable fast | Same fast row | History | Fast |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.1 | 105 | 2 | 103 | 96 | 14 | 14 | .760113 | .764968 |
| 0.5 | 103 | 7 | 96 | 59 | 14 | 13 | .738715 | .743924 |
| 1 | 103 | 17 | 86 | 37 | 10 | 8 | .757752 | .763566 |
| 2 | 103 | 24 | 79 | 18 | 7 | 4 | .776371 | .779536 |
| 5 | 101 | 44 | 57 | 6 | 2 | 1 | .727339 | .736111 |
| 10 | 98 | 69 | 30 | 0 | 0 | 0 | .756944 | .756944 |
| 15 | 93 | 74 | 25 | 0 | 0 | 0 | .605 | .605 |
| 30 | 80 | 92 | 8 | 0 | 0 | 0 | .65625 | .65625 |
| 60 | 56 | 104 | 0 | 0 | 0 | 0 | — | — |

At ±1 s, testing only integer shifts leaves 88 apparently stable
forecasts instead of 86. The ten stable fast cases come from eight
rows. The seventh nominal fast case to lose stability is t = 1580,
row 1867, at 1.031720833 s. Thus the planned ten-case minimum
requires a smaller radius. Eight survive through 1.94002 s. Both
survivors at ±5 s use row 2097. The last fails at 9.37142 s.

| File at ±1 s | Stable | Fast | Last | History | Fast update | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 279 | 20 | 1 | .96667 | .96875 | .95625 | .87292 |
| 280 | 4 | 1 | .41667 | .25000 | .31250 | .20833 |
| 282 | 22 | 1 | .66667 | .65530 | .64394 | .72349 |
| 283 | 38 | 7 | .89035 | .79496 | .81469 | .80373 |
| 292 | 2 | 0 | .16667 | .08333 | .08333 | .16667 |

Seven of ten changes come from file 283. Excluding it leaves two
wins and one loss. These are dependent observations from one event.

## One offset shared by all files

Recompute eligibility on all 132 visible triples. History minus
Fast ranges from −.019174 to +.018041 over the original 121 integer
offsets. Across the full continuous range it runs from −.023237
at −3.61454 s (104 cases) to +.020649 at +59.75092 s (113 cases).
After observing the crossing we [specified a further check](https://github.com/TeaOwl/whales2human/commit/1156abd1c125a81dc913c8608c78aef3e384ddde).

Only (−47.90446, −47.8563] and (59.695241667, 59.75092] seconds
reach .02 against History. Together they span .103838333 s.
At the reported maximum Last, History, Fast and All score .825959,
.794248, .773599 and .791298. The margin over All is only .017699.
These ranges are sensitivity calculations. Neither the outcome nor
the width of a favorable region can identify the true clock.

### Why the sweep covers fractional shifts

For each file the bracket test changes only when a window edge
reaches the first or last marked start. A fifth click can enter or
leave only at one of the two edges. Test every such offset and one
interior point per adjacent pair using doubled integer nanoseconds
after the original rounding. Check the endpoints separately for the
open left and closed right edges. Two files capable of covering a
time can jointly invalidate it even if one has no qualifying call.
For a valid assignment to one file all others must be able to miss
the window. Independent offsets make these checks sufficient per case.

A separate local calculation reused the visual grid, parsed S05
again, and evaluated the full array of shifted windows without the
incremental sweep. It matched all 945 case-radius checks, 16 margins,
17,353 common probes and the joint threshold failure.

One hydrophone cannot reliably attribute all calls or separate
echoes. The caller might be counted, and visibility or movement of
the newborn alone could change the count. No inference of hearing
or support behavior follows. Next use an external synchronization
event and a continuously tracked noncaller before scoring contact
onsets on new encounters.
