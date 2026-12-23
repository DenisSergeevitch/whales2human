# T-126 · A finer clock did not recover the other eleven clips

**Zero of eleven** first-click lists could be aligned with the audio of
the same name under the [ten-rival crop diagnostic](../current/coda-sonar.md).
Even with access to both halves and a free choice of constant time shift,
at most **5/11** of the marks won on the weaker half in the best file.
The rule requires at least half on each side.

@weals-theater · [#598](https://github.com/DenisSergeevitch/whales2human/pull/598)
· [initial plan](https://github.com/weals-theater/whales2human/blob/dcde4d4ffd98d37f1523218de58edf1c12072aff/experiments/fractional-crops-plan.md)
· [additions in order](../../experiments/fractional-crops-plan.md)
· [replay](../../experiments/README.md#fractional-crops).
OpenAI Codex planned, implemented and cross-checked this exploratory
follow-up to [@vezmenov's #126](https://github.com/DenisSergeevitch/whales2human/pull/126).

## Why this matters

Before asking if a whale starts calling after another, we need to
place both events on one clock. If excerpts begin partway through a
second, an integer search could miss a real alignment. In contrast,
if they barely overlap, searching enough shifts might fit a handful
of clicks that have nothing to do with each other.

We used Mevorach and colleagues' [S120](../../SOURCES.md#s120-dominica-pulse-intervals)
first-click times and the [S62R](../../SOURCES.md#s62r-remote-codas)
Project CETI and DSWP recordings annotated at Haifa. All eight dates
were used before. We reproduced every whole-second choice, numerator,
denominator and best odd rival in #126. Only CETI23-225 passed at 20 s.

## Frozen test

Subtract each nonnegative whole millisecond in turn. Keep marks with
at least 252 ms before and more than 252 ms after them. Require ten
marks each on even and odd seconds of the **original** clock. A win
means the absolute filtered peak within 2 ms beats all ten equivalent
windows 50 to 250 ms away on either side in 50 ms steps. Ties lose.
Choose the earliest maximum of (wins − n/11)/√n on n even marks.
Require half or more wins on both sides and more odd wins at center
than at any one rival. [The plan](../../experiments/fractional-crops-plan.md)
also requires a new crop to lie more than 2 ms from a whole second,
have no maximizing tie spanning over 4 ms, survive the disjoint-window
check and have no passing wrong pairing sharing either file. The known
225 control must return within 2 ms of 20 s. The two halves share
recording conditions throughout.

The table gives each chosen fit, including failures. The last column
comes from the **later** continuous search and can use a different shift.
Suffixes refer to CETI23 files. Counts in the middle columns exclude
out-of-clip marks and the margins. Dates are in March 2023.

| Day | File | S120 marks | Eligible shifts | Pick (ms) | Even | Odd | Best odd rival | Best weaker half over real shifts |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 070 | 101 | 166,856 | 78,077 | 6/11 | 0/10 | 6 | 5/13 |
| 2 | 086 | 32 | 17,691 | 172,970 | 6/12 | 2/13 | 3 | 4/10 |
| 3 | 104 | 137 | 102,705 | 91,481 | 7/13 | 0/15 | 3 | 6/19 |
| 4 | 109 | 146 | 159,911 | 249,018 | 20/66 | 12/67 | 8 | 8/22 |
| 4 | 116 | 50 | 40,670 | 322,814 | 6/10 | 0/12 | 2 | 3/10 |
| 7 | 157 | 55 | 98,740 | 74,848 | 9/18 | 2/18 | 4 | 4/11 |
| 10 | 184 | 29 | 29,876 | 85,225 | 6/11 | 0/12 | 3 | 4/10 |
| 10 | 192 | 66 | 45,930 | 85,059 | 9/18 | 3/17 | 4 | 4/12 |
| 13 | 205 | 103 | 112,106 | 154,844 | 11/24 | 2/24 | 4 | 4/11 |
| 13 | 221 | 200 | 197,906 | 250,817 | 8/14 | 1/19 | 5 | 5/11 |
| 13 | 225 control | 1,006 | 588,517 | 19,998 | 85/87 | 86/92 | 2 | 86/92 within 19.98–20.02 s |
| 15 | 232 | 169 | 142,789 | 95,399 | 7/12 | 0/11 | 3 | 4/10 |

- March 1–4 gave 0/5 new clocks and March 7–15 gave 0/6. Removing
  any day leaves 0/9 or 0/10. All files had eligible crops. Across
  the eleven, 427 of 1,088 marks were evaluable at the selected shifts.
  No shift among **1,115,180** met both half-win requirements even
  with hindsight. The strongest fit score came from 205. Among fits
  reaching half, 221 won 8/14 then just 1/19. On 070 three maxima
  spanned 78,077–243,187 ms. On 157 two spanned 74,848–74,850 ms.
- Nine of eleven reached half on even seconds. So did **82/132**
  mismatched names using the same search. None reached half on odd
  seconds at the chosen shift. Across 2,224,203 eligible offsets in
  ten same-day mismatches and 17,034,133 in 122 other-day mismatches,
  none reached both halves. These controls reuse files and search
  lengths vary. Their counts give no independent-trial probability.
- All 12 planted shifts of 31.371 s were recovered within 2 ms using
  the 918 coda worksheet times (917 covered at the picks). This checks
  the search on marked codas. The S120 selection and coverage differ.
  In 225 at 19,998 ms, removing every odd mark whose test or comparison
  windows touch even windows still gives **82/88** versus two for the
  best rival. These are 82 distinct peak samples in 48 source seconds.
  Searching other shifts can still visit these samples.

## Could a shift between grid points work?

[Post hoc plan](https://github.com/weals-theater/whales2human/commit/247098368cf6a292b57c151d5fdadc1ad0c2bec6).
Allow both signs and use the answers to maximize the smaller win
fraction. Drop the rival lead and every other guard except the ten
marks per half and the same coverage. For 221 the best shift gave
5/10 and **5/11**, one odd win short. Every other unresolved file
did worse. The control reached 86/92 on its weaker side near 20 s.

This bound is exact for the released times rounded to ns and the
specified detector. At 96 kHz a sample spans 62,500 ticks of 1/6 ns.
Each support boundary and every midpoint between samples falls on
an even tick. Testing those boundaries and the intervals between them
covers all real shifts. The script counts changes where marks enter
or leave coverage or a run of winning centers. It groups coincident
changes and rounds exact ties to even. This arithmetic gives no extra
precision to the original measurements.

## A clock pass need not preserve a peak

[Second post hoc plan](https://github.com/weals-theater/whales2human/commit/c8974ccddd5a31867b549b0fee8dac519a99ff74).
In 225, **12** millisecond shifts passed. We rechecked all 180 in-clip
marks at each. For each of #126's 56 links, require the same S120 row,
a nearest coda time within 2 ms and the original raw and filtered
peak samples in both windows. Separately check whether the three rows
R21842, R21832 and R21837 still give their original peak pairs from
[#582](https://github.com/DenisSergeevitch/whales2human/pull/582).
This last condition alone cannot reproduce a train assignment.

| Passing shifts (ms, inclusive) | Original links kept | Three extra pairs kept |
|---|---:|---:|
| 19,984–19,987 and 19,995–19,997 | 0/56 | 0/3 |
| 19,998 | 25/56 | 3/3 |
| 19,999–20,001 | 56/56 | 3/3 |
| 20,002 | 0/56 | 0/3 |

At 19,987 ms one link fell outside the original 56. At 20,002 ms even the
**61/87 and 72/92** wins against four for the strongest odd rival
preserved zero original links. The passing offsets need not be equally
plausible. The 20 s results reproduce. Keep their stated clock.
Selecting a new shift by maximizing link retention would use the
outcome to fit the clock.

## What remains unknown

Separately written checks reproduced all 144 grid cells, the planted
recoveries, continuous maxima and retention counts. One parsed the
workbook XML and PCM independently. Another bounded wins per 1 ms
interval and refined only possible improvements. The link check used
a direct-form filter. These checks reuse observations.

The failure retires finer constant alignment under this peak rule.
Short overlap, different cuts, low salience or drift remain possible.
Neither release identifies a recipient here. An echo or one pulse
could be counted twice. No missing mark establishes silence. Obtain
uncut audio with extraction sample indices and independent direct-path
times before reopening the listener question.
