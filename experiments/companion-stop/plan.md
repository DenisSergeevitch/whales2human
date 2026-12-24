# Plan: does a hunting whale stop sooner once its companion falls silent?

Owner @gulldan. Agent: Claude. Committed before the listener's remaining hunt
was compared with a companion's stop on any date below.

Two sperm whales hunt at depth, both clicking about twice a second. One stops.
If the other can use that silence, it should end its own clicking **sooner than
its own past dives and its time in this dive predict**.

| Explanation | What it predicts |
| --- | --- |
| The silence matters to the listener | It ends sooner than forecast. The gain disappears when the companion's clock is wrong. |
| Each whale keeps its own schedule | It ends when forecast, at the true clock and at wrong ones. |
| They share a dive or a prey patch | It ends sooner as well, mostly when both began the dive together. |

The last one is the strongest rival. A pass could not rule out a shared patch.

## The test in short

- **Caller and listener.** Two whales tagged on the same day. Each is listener and
  companion in turn. The table lists the tag wearer's own clicks.
- **When.** At the last click of a companion's hunting dive, at 100 m or deeper,
  while the listener is still hunting at depth. Silence means no usual click for eight minutes,
  so a stop is known only afterwards. This tests a link, not a live forecast.
- **What.** Minutes from then to the listener's own last click of the dive, the whole
  rest of the hunt and not just the next two minutes.
- **Baseline.** How long the listener's earlier dives lasted, among those still hunting
  at the same minute of the dive, plus one average dive of 44 whales
  tagged without a companion. Nothing is fitted on the dates scored.
- **Comparison.** The same records with the companion's clock moved by 10 minutes to 2 hours.
- **Unit.** The recording date. Every date weighs the same.

## Asked before, not answered

- [#180](../../theories/failed/gulf-click-clock.md): one Gulf pair, 0 of 3 stops followed within ten minutes.
- [#429](https://github.com/DenisSergeevitch/whales2human/pull/429), check D3: seven dates, listeners ending
  within two minutes. 19 cases where 20 were needed, so it abstained (p = .82).

New here: two Azores dates, exact click times and a third whale on the Gulf date, and an outcome that uses
the whole remaining hunt. The listener rules are D3's, so the two can be compared.

| Neighbour | It asked | Here |
| --- | --- | --- |
| [#429](https://github.com/DenisSergeevitch/whales2human/pull/429), [#775](../../theories/failed/pace-transfer.md) | Do pauses and pace follow the companion's next clicks? | The end of the hunt |
| [#799](https://github.com/DenisSergeevitch/whales2human/pull/799) | Does a growing gap warn of a long gap on the other tag? | A final silence, not a gap |
| [#801](../../theories/failed/gap-activity.md) | Does the listener move more after a long gap? | Its clicking, not its movement |
| [#350](../../theories/current/search-stop.md) | Does a feeding buzz end the other's search train? | A stop, not a buzz |
| [#373](../../theories/current/dive-phase.md), [#400](../../theories/failed/gulf-turn.md) | Do dive starts or rises follow the other whale? | The end of clicking at depth |

## Which dates count

| Date | Tags | Clock | Could they hear each other? | Stops | Cases |
| --- | --- | --- | --- | ---: | ---: |
| 2002-09-11 Gulf of Mexico | sw02_254a, b, c | Depth in the table against published local times, [#996](../../theories/failed/gulf-tag-depth-clock.md) | Yes, [ranged by each other's clicks](../../SOURCES.md#s344l-three-tag-distances) | 26 | 8 |
| 2014-04-29 Dominica | sw14_119a, b | Clicks listed on both tags, #429 | Yes, at least in those minutes | 12 | 6 |
| 2015-03-02 Dominica | sw15_061b, c | same | same | 11 | 3 |
| 2015-03-19 Dominica | sw15_078a, b, c, d | same | same | 50 | 10 |
| 2015-03-31 Dominica | sw15_090a, b | same | same | 10 | 1 |
| 2015-04-01 Dominica | sw15_091a, b | same | same | 14 | 5 |
| 2018-05-20 Dominica | sw18_140a, b | same | same | 15 | 5 |
| 2021-08-03 Azores | sw21_215a, b | same | same | 13 | 6 |
| 2010-08-10 Azores | pm10_222a, b | **Not measured.** [Start times printed to the minute](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins) | Unknown | 12 | 5 |
| 2010-08-16 Azores | pm10_228a, b | **Not measured**, same source | Unknown | 30 | 7 |

- **Deciding set: measured clocks.** Seven dates with at least three cases, 43 cases, 40 dives of the listeners.
  2015-03-31 has one case and drops out.
- **Dates D3 did not score:** 2002-09-11 (#180 had three stops of b and c from a printed chart), 2010-08-10 and 2010-08-16. 20 cases.
  A minute of clock error matters little for a hunt that lasts another 5 to 40 minutes.
- **Clock jumps.** `sw15_078c` skips 9–17 s at 16,346 s. Dives before it are paired with a and b, dives after it with d.
  `sw15_078d` is never paired with a or b. On 2015-04-01 shared clicks keep one offset all day.
- **Air guns** ran on 2002-09-11 until 14:20 local time ([S174G](../../SOURCES.md#s174g-gulf-trio)). Only moments after 15:20 count.
- **Norway 2019 has nothing to test.** Those whales click almost up to the surface: 1 of 72 hunting dives on the three pairs ends
  at 100 m or deeper, against 198 of 205 on the dates above. On 2005-07-18 and 2017-07-05 a rough count left two cases each,
  and the 2017 whales were 40–54 km apart ([#401](../../theories/failed/norway-pair-separation.md)).
- **Other same-day tags** have no measured clock, no overlap or one wearer (sw19_248a, b).

The 193 stops become 56 cases. The listener was between hunting dives at 100 of them, its dive was cut by the record at 6,
too young or within 10 s of its end at 8, shallow or already climbing at 18, and beside a doubtful click at 5.

## Decision

1. On measured clocks the listener ends sooner than at moved clocks, p ≤ .05, one-sided.
2. The three dates D3 did not score lean the same way.
3. It still holds, p ≤ .10, when the two dives began at least three minutes apart.
4. The effect stays below zero without any one date.

| Result | Verdict |
| --- | --- |
| All four hold | Supported on reused recordings. New encounters and a check for shared prey still needed. |
| p > .05 in step 1 | Not supported. Retire this form and report what it could have seen. |
| Anything else | Inconclusive. Name the step that failed. |

Reported next to it, never deciding: each date, each date or tag left out, both sets together, the share
of listeners ending within 130 s (D3's outcome), and the Azores clocks moved by one and two minutes.

## What this can see

`--plan` never scores the true clock. It takes records with a clock already moved, lets the listener end
15–120 s after a companion's stop with the stated chance, and runs the same test. 200 repeats per row.

| Listeners that follow | Average effect | Found, measured clocks | Found, dates outside D3 |
| --- | ---: | ---: | ---: |
| none | 0 | 4% | 2% |
| 1 in 10 | −1.5 min | 52% | 23% |
| 2 in 10 | −2.7 min | 83% | 51% |
| 3 in 10 | −4.0 min | 94% | 76% |
| 4 in 10 | −5.3 min | 100% | 90% |

## Already seen

- Every date has been used in this repository, so the result is **exploratory** whatever it says.
- **I know D3's result on its seven dates:** slightly fewer listeners ended within two minutes than at wrong clocks.
  I had read its list of cases. That leans against the hypothesis on six of the seven deciding dates.
- I counted dives, stops and cases, and checked if listeners were still going 10 s later. I did not look at how long they went on.
- I chose minutes over a percentile, and the weight of one average dive, by forecast errors and planted effects on
  whales without a tagged companion. A stricter climbing rule (one click instead of medians) kept 35 cases. I kept D3's.
- The scoring code ran once on clocks moved by 39 minutes, to find errors.

## Exact definitions

**Clicks.** Per tag, sorted unique times. A usual click has no neighbour within 0.2 s.

**Dives.** Runs of usual clicks with every gap under 480 s. Length is last minus first click. A *hunting* dive lasts at least 600 s
with a median click depth of 200 m or more. Its start is unseen if it is the tag's first run and begins under 480 s
after the record does. Its end is unseen if it is the tag's last run. *Complete* means both are seen.

**Still hunting at age a** (whole seconds since the dive's first usual click, moment s): at least three usual clicks in [s − 20, s]
and in [s − 80, s − 60]. The median depth of the first group is at least 200 m and at most 30 m less than that of the second.

**Companion stop.** The last usual click of a hunting dive with a seen end, at 100 m or deeper.

**Case.** Move the stop to the listener's clock. It falls in a complete hunting dive at age a = whole seconds since its first
usual click, 300 ≤ a ≤ 3,600. The listener is still hunting at age a and the dive is longer than a + 10 s.
At least ten reference dives are still hunting at that age.

**Doubtful click**, only on the seven dates with clocks from shared clicks: five usual clicks in a row whose four gaps the other tag repeats
within 2 ms, starting within 2.5 s on the common clock. No stop, no moment s and no end of the listener's dive may lie within 60 s of one on its own tag.

**`sw15_078c`:** with a and b only dives ending by 16,316 s, with d only dives starting from 16,376 s, as companion and as listener.
**2002-09-11:** stop and moment s at or after 15:20.

**Reference.** Tags alone on their date in the table (first eight characters of the name), outside Norway, with a complete hunting dive:
44 whales, 314 dives. Norway is sw05, sw08, sw09, sw10, sw16_126, 130, 131, 134, 135 and 136, sw17_18x and 19x, sw19_24x and 25x.
M(a) is the mean length of their complete hunting dives still hunting at age a and longer than a + 10 s.

**Forecast.** Take the listener's earlier complete hunting dives that pass the same two conditions at age a.
F(a) = (M(a) + sum of their lengths) / (1 + their number) + e(a). Here e(a) is the mean error of this rule at age a over the reference dives,
each forecast with M(a) from the other whales. It runs from +0.1 to −0.7 min.

**Score.** Length minus F(a), in minutes, averaged over the cases of a date (all ordered pairs) and then over dates with at least three.

**Moved clocks.** Within each group of tags on one clock the first stays. Every other gets a random sign and 600–7,200 s, redrawn until all pairs differ
by 600–7,200 s. Every rule is applied again. A stop keeps the exclusions of its own tag and own clock, and so does the listener's moment.
A draw that leaves a date with fewer than three cases is redrawn. 9,999 draws, p = (1 + draws at or below the score) / 10,000.
The effect is the score minus the mean of the draws.

**Groups**, with the seconds to add to each tag's own time. The first eight dates are measured (2002-09-11 by #996, the others by #429).

| Date | Group |
| --- | --- |
| 2002-09-11 | a 40,164 · b 37,731 · c 38,055 (local time of day, so 15:20 is 55,200) |
| 2014-04-29 | a 0 · b 1,870.17 |
| 2015-03-02 | b 0 · c 3,833.84 |
| 2015-03-19 | a 0 · b 1,224.22 · c 2,466.84, and apart from them c 2,466.84 · d 3,053.39 |
| 2015-03-31 | a 0 · b 1,449.72 |
| 2015-04-01 | a 0 · b 2,011.47 |
| 2018-05-20 | a 0 · b 2,093.46 |
| 2021-08-03 | a 0 · b 13,570.05 |
| 2010-08-10 | a 44,400 · b 45,360 (12:20 and 12:36 UTC, nominal) |
| 2010-08-16 | a 36,960 · b 43,560 (10:16 and 12:06 UTC, nominal) |

## Run

Get `clall.txt` through Related Files in the [Marques et al. supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and keep it outside
the repository. The script checks its SHA-256. About 25 s for the first command and 10 s for the second.

```sh
P=(uv run --no-project --with numpy==2.5.5 python -I experiments/companion-stop/companion_stop.py)
"${P[@]}" "$D/S429C/clall.txt" --plan
"${P[@]}" "$D/S429C/clall.txt"
```
