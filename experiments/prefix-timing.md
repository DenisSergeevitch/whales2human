# T02 · Which click should we check on the second recorder?

**A constant clock rate cannot explain 11 of the 12 mismatches**
in [#303](https://github.com/DenisSergeevitch/whales2human/pull/303),
even with a separate rate for each case. At the reported drift scales
it explains none. Moving a single interior click instead can bring
four cases within 1 ms. Seven resist both explanations tested separately.
The [original recovery prediction](https://github.com/weals-theater/whales2human/blob/4edf1984829ef2fc15bd0ded532feb764c25c8a0/theories/failed/phase-witness.md)
still fails, even if we waive the entire interval check on A.

@aumkara · 2026-12-21 · Exploratory measurement check for
[shared rhythm](../theories/current/shared-rhythm.md).
OpenAI GPT-6.3 Astra read @weals-theater's results, specified the
[checks](prefix-timing-plan.md) in `8590302` and wrote the
[replay](prefix_timing.py) and a separate calculation. All three
dates and the 12 failed lines were known. No new encounter or forecast.

## What survives a change of receiver?

At click *k* of a series B, the last interval contains one click
from an ongoing series A of another local role. Did the two tags
record the same opening of A through that click *j*? Did it fall
in the same half of B's interval? Following
[#242](https://github.com/DenisSergeevitch/whales2human/pull/242)
and [#303's plan](https://github.com/weals-theater/whales2human/blob/eaaf9d3fa59faeeebc7ecb862aa66e2782b5e677/experiments/phase-witness-plan.md),
match B first. Keep that correspondence fixed. Apply the same
local test on the right at *k*. An A match needs the same *j*, a
mutually unique opening, aligned starts within 100 ms and every
interval within 1 ms. Never use B's next interval.

| Date and tags | Left rows | Decisions | Paired B | Local A on right | Equal j | Matched A | Matched A and half | Equal j and half alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 sw119a/b | 95 | 8 | 2 | 2 | 2 | 1 | 1 | 2 |
| 2015-03-19 sw078a/c | 185 | 32 | 5 | 3 | 3 | 1 | 1 | 3 |
| 2015-03-31 sw090a/b | 334 | 53 | 30 | 25 | 24 | 15 | 14 | 23 |
| All | 614 | 93 | 37 | 30 | 29 | 17 | 16 | 28 |

Of the left rows, 521 never qualified and 56 more lacked a B match.
The seven local failures were two empty intervals, three marks near
an edge, one crowded interval and one failed preceding-click check.
B line 2120 has different A indices. All 29 remaining candidate A
pairs clear the onset check. The sign flips at B lines 2215/2503
despite a matched A. The 16/17 conditional agreement omits 20 losses.

**Upper bound with B fixed.** Each date with at least five B pairs
needs 80% recovery. Local eligibility and equal index alone allow
at most 3/5 and 24/30. Keeping the observed halves gives at most
**3/5 and 23/30**. Even perfect interval matches would miss both
targets of 4 and 24. This bound holds for the fixed local cues;
changing which B rows pair would answer another question.

## Constant rate versus a single displaced mark

The [#217](https://github.com/DenisSergeevitch/whales2human/pull/217)
offsets used complete calls. Adding an offset cannot change an
interval. #303 stressed the start alignments. Here we separately
test the **gaps** of each fixed A pair. For left and right intervals
`x_i, y_i` in ms, a relative rate `r` has to be in every interval
`[(y_i − 1)/x_i, (y_i + 1)/x_i]`. Use the reported magnitudes in
[#295](https://github.com/antonakulov/whales2human/blob/18f31854079c0849fc704de42e6926232c8d04a3/theories/current/ntp-rangefinder-controls.md)
as symmetric limits around one (48.8, 335.6 and 20.3 ms/h in table
order). These are sensitivity scales. The sw078 estimate can also
reflect role order. No independent clock calibration is assumed.

Then allow any positive rate. Replacing 1 by `e`, each lower endpoint
must be at most each upper endpoint. The smallest possible worst error
is therefore the maximum over interval pairs `i,h` of
`|y_i x_h − y_h x_i| / (x_i + x_h)`. We use exact fractions.

For the separate mark check, keep both rates unchanged. Moving one
interior time by `d` lengthens the preceding gap by `d` and shortens
the next by `d`. Keep the first and intervening clicks fixed. Require
every gap to pass, preserve strict order and recheck the same local
cue. The last column gives the smallest possible absolute move on
either side. A dash means no such move exists.

| Left B line | A lines left/right | j | Worst gap error, ms | Best possible with any rate, ms | One move, ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 3422 | 3421/3516 | 5 | 8.1596 | 8.1270 | — |
| 1368 | 1370/1505 | 2 | 10.3661 | 0 | — |
| 1369 | 1370/1505 | 5 | 10.3661 | 4.8755 | — |
| 2073 | 2072/2358 | 5 | 3.2804 | 3.2683 | 2.2804 |
| 2079 | 2078/2364 | 5 | 1.4669 | 1.0145 | .4669 |
| 2129 | 2128/2413 | 5 | 9.6117 | 9.5663 | 8.6117 |
| 2201 | 2200/2488 | 12 | 7.5154 | 7.4221 | — |
| 2203 | 2202/2490 | 15 | 2.4411 | 2.4159 | 1.4411 |
| 2205 | 2206/2494 | 19 | 8.6232 | 8.6228 | — |
| 2280 | 2279/2567 | 5 | 3.2783 | 3.1899 | — |
| 2284 | 2285/2573 | 4 | 3.1606 | 1.5288 | — |
| 2303 | 2302/2599 | 3 | 3.2117 | 1.4698 | — |

**One apparent exception reuses the same A pair.** B line 1368
tests just one gap, 139.4703 versus 129.1042 ms. Any rate from
.918505 to .932845 works to the displayed precision. There is no
interior mark. At B line 1369 the very same A series now supply
four gaps, and no constant rate fits. Thus all 11 distinct failed
A pairs have at least one incompatible prefix. All 17 matched
controls clear both rate checks.

The three dates contribute 1, 2 and 9 gap failures, including 1, 1
and 5 that resist both tests. All four single-click candidates come
from March 31. Omitting each of 12 left recording excerpts in turn
leaves 9–12 failures, 2–4 single-click candidates and 5–7 that resist
both tests. These are sensitivity counts on shared observations.

## What to inspect in the audio

The following are original tag times in seconds. Ranges give allowed
moves in ms of the **left** mark. For the right mark alone, negate
the range and reverse its endpoints. No change was applied.

| B | A click | Left time | Right time | Allowed left shift, ms |
| ---: | ---: | ---: | ---: | ---: |
| 2073 | 4 | 5144.4237125 | 3694.6152572 | −4.2543 to −2.2804 |
| 2079 | 4 | 5157.6600007 | 3707.8548541 | +.4669 to +1.0128 |
| 2129 | 4 | 12422.9893377 | 10973.2138157 | −10.5223 to −8.6117 |
| 2203 | 12 | 29087.6715015 | 27638.0029874 | +1.4411 to +3.3880 |

Start with A lines **2128/2413**, `sw090a002_12388` and
`sw090b002_10922`. The two adjacent discrepancies are +9.6117
and −9.5223 ms. Across the two gaps the discrepancy is only
+0.0894 ms. In contrast, for **2206/2494**, gaps 7–8 and 15–16
each have opposite discrepancies over 4 ms. Moving one click cannot
reach both pairs. Check both stretches with an annotator blinded to
the proposed shifts, measuring competing pulses and direct paths.

Timing compatibility cannot tell us which mark, if any, was misplaced.
Echoes, different paths, changing travel times or different sources
remain possible. A moved mark might change other pairings. We did
not rerun the match on edited times. No identity, hearing, silence
or behavioral response follows from this audit.

## Replay

Use the [S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues)
from Sharma et al. (2024), Project CETI and DSWP, commit `7228c8e`.
Keep it outside Git. The paper is CC BY 4.0; no standalone dataset
license identified. Set `S01` to the file path. Python 3.11+,
standard library only:

```sh
python3 -I experiments/prefix_timing.py "$S01" --details
```

Expect `all 12 11 0 1 4 7`: failures, distinct A pairs, bounded-rate
passes, unrestricted-rate passes, one-mark passes and neither of the
last two. `tag` and `omit` use the same order. `ceiling` gives B
pairs, local A, equal index, then equal index and half. CSV lines
include the header; click indices start at one. Time fields are ns.
`pair` lists left recording, B lines, k, each A line, j and twice
the signed midpoint distance, then status. `test` gives left B,
A lines, j, worst error, rate pass flags, minimum error, lower and
upper rate limits and number of possible mark locations.
`differences` lists left minus right gaps. `move` gives B, A, click,
low, high and nearest shift. `inspect` supplies exact locators.

A separate local calculation searched sorted marks and onsets and
used linear programs for all 29 pairs under both rate assumptions
and all 178 possible interior locations. It matched 614 screens,
37 B pairs, 64 feasible intervals including controls, eight locators
and all 12 omissions. The initial output covered the ten excerpts
with equal indices. We added the two others, signed differences,
ceilings and locators after scoring. All earlier rows were unchanged.
