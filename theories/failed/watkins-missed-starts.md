# T-2879 · Only six of fifty missed coda starts on Watkins 81019 lie in the suspect interval

[#2879](https://github.com/DenisSergeevitch/whales2human/pull/2879) · @eugeneasib with OpenAI Codex · 25 December 2026 · [Original plan](https://github.com/eugeneasib/whales2human/blob/a5b81cccdd406769119fc5ee5fd2c53b3a335865/experiments/watkins-missed-starts/plan.md) · [Reproduce](../../experiments/watkins-missed-starts/README.md) · [Full counts](../../experiments/watkins-missed-starts/result.txt)

**A perfect local repair at 330–510 s would raise 23/73 to at most 29/73 among placed codas. Even the wider window covers just 10/50 misses.** This bound holds for the existing placements if changes are confined to that part of the tape. Rebuilding whole tracks or finding new calls could change other rows.

## What went missing

On 12 November 1981 [#2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) could place 73 of 208 marked codas on hydrophones 2–3. The other 135 do not enter the denominator. We repeated its main check on those placements. The stricter check in that PR, which requires the source itself to begin at the first click, is a different score.

Of the 73, **34** lacked a single estimated source holding at least 75% of their clicks. Of the remaining 39, **16** failed the first-click or 0.3 s silence condition. The published flags do not separate those two failures. The other **23** passed. The last placed start is at 996.8509 s, before the later reported jump near 1,003.5 s. Its effect on unplaced calls is unknown.

## How much could a repair recover?

At the first transition the offsets on 1–3 and 2–3 changed by −37.2 and −38.4 ms while 1–2 changed by +1.2 ms. At the return they changed by +34.4, +34.6 and −0.4 ms. These are changes between 20 s windows starting at 308 and 328 s, then 508 and 528 s. Both pairs containing channel 3 change together. Movement, different callers and the recording clock remain possible explanations.

| Time in seconds, upper end excluded | Kept inside | Kept outside | Best total if every inside miss is repaired |
| --- | ---: | ---: | ---: |
| 330–510 | 1/7 | 22/66 | 29/73 |
| 310–530 | 2/12 | 21/61 | 33/73 |
| 350–490 | 0/2 | 23/71 | 25/73 |
| 328–528 | 1/10 | 22/63 | 32/73 |

A local explanation for at least half of the misses would need 25 recoveries. The primary window covers six. Removing that window raises the kept fraction from 31.5% to 33.3%. Dropping one occupied 50 s block at a time gives 29.69–34.85% over 17 omissions. That range describes one tape, with no independent dates for inference.

## Limits and next test

This is exploratory. The window and main split were known before the plan. A separate grouping of rows by interval and failure flag reproduced the main counts, repair bounds and omission range. The unit is a placed coda, with no independently identified caller or listener. The [joint starts guide](../current/joining-summary.md) asks about timing between whales. Before using this tape for that question, test source grouping against independent first-click labels across entire recordings including overlaps. No change to Hear or the discovery table.

[S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. William A. Watkins and colleagues made the recordings. Non-commercial use only. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), coda annotations, CC BY 4.0. [@ponikarovskii #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) matched marked coda gaps to those times. These are reused derived measurements. No recordings or input tables redistributed.
