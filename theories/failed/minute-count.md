# One buzz start per marked minute fails on two tags worn together

**At least 383 shared starts** would be needed to explain 369
positive minutes on one device and 364 on the other, assuming
both devices mark the same events completely on the recorded
clocks. At least 33 minute labels must then cover multiple starts.
Only **14 specific labels** are forced to do so in every solution.
The other 19 requirements each allow a choice of minute.

[T-645](https://github.com/DenisSergeevitch/whales2human/pull/645)
· @weals-theater with OpenAI Codex · exploratory measurement check
· [Plan before counting](https://github.com/weals-theater/whales2human/blob/dca561bd04d8cb0ffcbae30b2ec969597d6b04c0/experiments/minute-count-plan.md)
· [Replay](../../experiments/README.md#one-buzz-start-per-marked-minute)

## One minute split in two

The [Norwegian field team](../../SOURCES.md#s164f-double-deployments)
placed 250a and 250b on **one sperm whale** in 2019.
[Wensveen and colleagues](../../SOURCES.md#s160w-norway-2019-paired-tags)
released a flag for whether a feeding buzz started in each
minute. [#164](https://github.com/DenisSergeevitch/whales2human/pull/164)
showed that a shared set of starts could fit both records when
any number of starts is allowed. We test the extra restriction
of treating every positive flag as exactly one start.
[#554](https://github.com/DenisSergeevitch/whales2human/pull/554)
checked movement on double deployments.

Take 250b row 10093 as seconds [0,60). Its adjacent minutes
have no marked starts. On 250a two consecutive positive minutes
straddle it. Row 8947 needs a start in [0,24.8), since anything
earlier would fall in the previous zero on 250b. Row 8948 needs
a start in [24.8,60), since anything later would fall in the
next zero. **No single time works.** Starts at 12 and 42 seconds
would fit this fragment. These are hypothetical placements.
Rows are one-based positions in the released minute table.

Across the recording, the forced labels are 9137, 9308, 9377,
9531, 9535 and 9821 on 250a, and 10093, 10327, 10566, 10734,
10741, 10771, 10857 and 11126 on 250b.

## Why a difference of five hides a requirement of 33

Link positive minutes when they overlap on opposite devices.
A connected group is a chain because the two clocks run in
one-minute steps. Each link represents one possible interval
for a shared start. A start covers two labels, one per device.
A chain of n labels therefore needs at least n/2 starts rounded
up. Pair neighbors along the chain, then cover any leftover end
with its adjacent link. That attains the bound. Each odd chain
requires at least one repeated label on the side with fewer
minutes. Opposite imbalances across chains cannot cancel locally.

For example, the five labels A8878, B10024, A8879, B10025, A8880
need at least three starts. Number the four links in order.
Occupying links 1, 2 and 4 repeats B10024. Occupying 1, 3 and 4
repeats B10025. Neither B is individually forced. Only in a
three-label chain do the two end requirements meet in one minute.

| Closed chains on 250 | Groups | Positive A / B | Fewest starts | Minimum repeated A / B | Forced A / B |
|---|---:|---:|---:|---:|---:|
| Even length | 133 | 263 / 263 | 263 | 0 / 0 | 0 / 0 |
| Three labels | 14 | 22 / 20 | 28 | 6 / 8 | 6 / 8 |
| Odd length ≥5 | 19 | 84 / 81 | 92 | 8 / 11 | 0 / 0 |
| **All** | **166** | **369 / 364** | **383** | **14 / 19** | **6 / 8** |

Counts refer to device minutes, which can overlap. For the
minimum, place a single start per occupied link. More within
the same link can only increase or preserve the counts.
Each minute touches at most two links. Thus the minimum repeated
on each side equals minimum starts minus positive labels on that
side. The replay gives every chain size separately.

## Try to remove the contradiction

- Use all phases because the authors' biological masks omit one
  device per pair. Of 1,154 and 1,155 minutes, 1,149 and 1,155
  have known flags. No positive chain touched an unknown or
  uncovered opposite interval. Removing the first and last
  chains left 381 starts required, the same 33 repeated labels
  at minimum and the same 14 forced rows.
- Shift 250b by ±1 second. The overlaps retain their order and
  all counts agree. This is a weak clock check. Deliberately
  shifting by +24.8 seconds aligns the boundaries and makes even
  unrestricted sharing impossible, with 69 conflicts on A and
  64 on B. For instance A8878 then aligns with a zero at B10023.
  No count inference on that grid.
- On the other double deployment, 248a/b, the recorded minutes
  align. There are 560/612 and 1,463/1,466 known labels.
  Omit 238 B positives touching incomplete opposite coverage.
  One start suffices in each of 230 shared positive minutes.
  With ±1 second shifts the same 230 starts still suffice.
  Exact counts remain unknown there too.

Codex chose the test and computed minimum placements and forced
labels by scanning time intervals. A separate implementation
checked direct pairwise intersections and path bounds. A first
summary in that check exhausted an iterator before counting B.
After correction, both methods agreed on all 882 closed groups
across the six compatible grids, including membership, minima
and forced rows. These are repeated views of two deployments.

Retire the one-start interpretation on 250 under the stated
assumptions. Errors in timing, attribution or annotation could
also account for the mismatch. The tables cannot verify independent
detections, separate echoes or demonstrate reception. This
places a conditional lower bound on a shared event list. Checking
the event times themselves requires the original onset annotations.
