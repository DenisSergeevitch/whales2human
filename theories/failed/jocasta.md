# T-305 | Could an adult's hunting buzz predict the calf's depth?

**Retire the 10 m adjustment.** When a marked buzz from Jocasta
was recent, predicting a deeper Jonah one minute later helped on 19
of 33 decisions. The gain came entirely when the calf was already
descending. Projecting the calf's recent speed without sound gave
much smaller errors. A mistaken clock alignment made the buzz rule
look considerably better.

One exploratory pair on 12 May 2016, eight eligible excursions and
one date. [Plan and amendments](../../experiments/jocasta-plan.md) ·
[Replay and error ledger](../../experiments/README.md#jocasta-and-jonah).
No independent confirmation or model fit. I saw the figure, pressure
summaries and coda timing before the plan. The closest movement checks
are [#174](https://github.com/DenisSergeevitch/whales2human/pull/174),
[#300](https://github.com/DenisSergeevitch/whales2human/pull/300)
and [#304](https://github.com/DenisSergeevitch/whales2human/pull/304)
in other waters. [#287](https://github.com/DenisSergeevitch/whales2human/pull/287)
uses codas and tilt, [#297](https://github.com/DenisSergeevitch/whales2human/pull/297)
uses paired travel. These tags overlap that work.
In particular, [@Waland2's #291](https://github.com/DenisSergeevitch/whales2human/pull/291)
already tested a 10 m adjustment over 60 s using loud adult
echolocation **on the calf's tag**, with one eligible case for J.
Here we use the feeding buzzes **on the adult's tag** and two
movement histories. The corrected 33 decisions cannot establish
that the buzzes were loud or detectable on the calf's tag.

## Which seconds?

Tønnesen et al. [S-T18](../../SOURCES.md#s-t18-tag-wearers), Table 1
and Fig. 1a,d, identify the two wearers, presumed first-year calf J
(6255) and adult 5987. The authors assign consistently loud clicks
on an adult tag to its wearer. Use the circles they identify as adult
buzzes. No independent acoustic localization, proof of prey capture,
receipt by Jonah or assumption about maternity. A mark could include
another source or multipath. The two pressure channels are independent
measurements of movement, even when both recorders hear the same sound.

1. Match each plotted pressure path to its own Jacobs et al.
   [S06](../../SOURCES.md#s06-depth-and-posture) file. File 133a
   samples at 10 Hz, 133b at 12.5 Hz. First-half integer fits put
   the panel origins at file seconds **1 and 2342** respectively.
   On 831 and 613 later trace vertices mean absolute errors were
   0.162 and 0.157 m vs 0.451 and 30.726 m at zero. These points
   sample the plotted line unevenly.
2. Check the coda strips by a second route to
   [@antonakulov's clock warning](https://github.com/DenisSergeevitch/whales2human/pull/295).
   All 52 Jocasta starts in Sharma et al.
   [S01](../../SOURCES.md#s01-dominica-dialogues) are 7446.3355 s
   later than their counterparts in Assayag et al.
   [S19A](../../SOURCES.md#s19a-retagged-deployment), paired by
   REC and start rank with gap checks. Within two seconds of the
   plotted coda spans, **0/52 vs 52/52**. On 133b the corresponding
   figures are 158/158 and 157/157. S01 alone has a single click at
   2497.1972 s, excluded from interval comparisons.
3. In S19A nine unique matches of four or more clicks have the same
   count and every gap within 2 ms. Local role 1 on 133a, other
   roles on 133b. The latter lacks focal flags. Use these as clock
   witnesses only. Three offsets near adult second 2858 and six
   near 16366 span 109.2366–109.3769 s. The grid uses adult file
   second = calf file second + 109. Rounding, drift and propagation
   prevent a subsecond claim. The plotted origins differ in real
   time by about **2450 s**. This retrospective link uses both bouts.
4. The centres of 119 circles miss the adult's recorded depth by
   8.277 m on average at rounded seconds. Even the best integer
   displacement (+14 s in ±130 s) leaves a depth bias. Moving the
   centres right and down by the stroke width of 0.229 PDF point
   (+16.175 s and +3.78 m) reduces interpolated pressure MAE
   **8.099 → 0.238 m**, maximum 24.865 → 0.564 m. A search at
   tenths of a second with this vertical adjustment favored +16.1 s.
   Checking against the coarser black line in the paper alone also
   lowers MAE, 7.727 → 1.522 m. This adjustment was explored using
   adult pressure before scoring the calf. Its cause and timing
   relative to buzz onset or end are unknown. It applies to these
   symbols only. Five of 28 originally qualifying decisions would
   put the latest mark **after** issue under this displacement.

## What was predictable?

Every 30 s on the common plotted span (adult 2451–16417.6 s),
require 90 s of prior and 60 s of later coverage. Of 466 grid times,
five failed the edges, none lacked required pressure, 361 had the
calf shallower than 20 m and 14 more lacked an adult at least 100 m
deeper. Depth means use the preceding second. Group issues by
contiguous seconds at 20 m or deeper on the calf. These excursions
differ from the paper's deeper dive definition. Do not equate 86
overlapping forecasts with 86 independent events.

Motion adds the last 30 s calf depth change once to current depth.
Shared adds a fifth of the adult 60 s change capped at ±10 m.
A circle 10–70 s earlier (older than 10, at most 70) adds another
10 m. Clamp the final forecast at the surface. The buffer allows
some travel and plotting error. Unmarked intervals get no update
and may still contain buzzes. Sixty seconds later, compare absolute
depth errors in metres.

| Clock | Marked / eligible | Motion | Shared | Shared + buzz | Shift tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Literal circles | 28/86 | 23.858 | 23.853 | 22.087 | .327 |
| Displaced circles | 33/86 | 25.336 | 26.060 | 24.384 | .284 |
| Displaced, offset 104 s | 34/88 | 26.434 | 27.738 | 25.684 | .176 |
| Displaced, offset 114 s | 34/88 | 25.043 | 25.656 | 23.746 | .265 |
| Displaced, falsely simultaneous panels | 25/73 | 28.728 | 29.411 | 25.185 | .017 |

Errors in this table are on marked decisions. Rotate the whole
mark train around the common span. Of 464 shifts in 30 s steps,
131 matched or exceeded the displaced all-grid gain of 0.643 m.
Include identity in the tail. This preserves spacing while moving
marks across adult dive phases. It is a timing stress test only.
The wrong join gives seven such shifts on a different eligible grid.

The planned 2 m improvement over both movement forecasts failed,
as did the 5% shift threshold. In 25 already descending cases the
displaced update saved 5.058 m on average. In the remaining eight
it cost **8.894 m**. At adult second 11820, the depth miss fell
from 10.51 to 0.51 m. At 15390 the calf was already 82.51 m
shallower than predicted and the update made that 92.51 m.
Seven excursions contributed marked cases. Dropping each excursion
in turn left gains from 0.189 to 2.499 m over Shared.

Across **all 86** the displaced update gave 24.545 m vs Shared
25.188 and Motion 24.388. Adding it to Motion gave 24.170.
After scoring, simply adding 10 m on every descent without sound
gave 22.165 m. Projecting the calf's full speed for the next minute
gave **18.035 m**, worsening to **19.166 m** with the cue. A separate
implementation used original sample slices, S01 pairs and the
circle path vertices to reproduce every marked miss on both clocks.
A decisive follow-up needs a new simultaneous pair, native event
times, an arrival check on the calf's tag and a full-speed baseline.
