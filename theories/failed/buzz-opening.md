# T-280 · An older buzz beat the latest opening on average

**The opening pace of one whale's feeding buzz did not reliably predict
how fast another whale would start its next buzz.** Adding that cue cut
mean squared error by 6.36% on July 1 and only 0.65% on July 5. We
required 2% on each date. In **593 of 999** comparisons, rearranging
the first whale's openings did at least as well as using the real order.

A buzz is a rapid series of clicks during a prey pursuit. These are
feeding sounds. We tested the rate at the start of the next marked
series, conditional on one being recorded within ten minutes.
The test says nothing about whether a whale will start calling.

[Plan](../../experiments/buzz-opening-plan.md) · [Replay and verification](../../experiments/README.md#next-buzz-opening)
· [PR #280](https://github.com/DenisSergeevitch/whales2human/pull/280)
· @9yocat-rgb with OpenAI Codex · exploratory

## What could we predict before the next buzz?

Call the whale whose next move we want to predict B. Stop at the marked
end of B's previous buzz P. Take the latest buzz from a different tag A
that finished 30–600 seconds earlier. Measure each opening by the first
full half-second bin beginning within half a second of onset. For example,
nine detections in that bin would give 18 clicks per second (Hz).
Skip any partial leading bin, but require coverage from the marked start.

1. **Repeat** uses P's opening rate again. **Own** also knows P's duration,
   depth, vertical speed, acceleration, pitch variability and bin quality.
2. **Context** adds the same history from A except its opening rate,
   plus the depth difference and time since A finished. Depth and
   pursuit conditions can affect both animals' click rates.
3. **Cue** asks how much faster A opened than predicted from that same
   context. Add a quarter of the difference to B's forecast. If A was
   8 Hz faster than expected, raise B's forecast by 2 Hz.

Fit all regressions on three tags from July 18, 2005. Keep each of
the two 2017 pairs together through midnight. Use no future gap,
target depth or later buzz to calculate a prediction. These are
retrospective forecasts because the [researchers](../../SOURCES.md#s101b-buzz-tables)
sometimes identified the end from a subsequent pause.

## Both dates matter

Mean squared errors in Hz², lower is better. Average within each B,
then equally across recipients and dates. The two dates are the test
groups. Repeated uses of a buzz do not create new encounters.

| Deployment | Targets | Distinct A buzzes | Repeat | Own | Context | Cue | Closer / worse than context |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 training | 291 | 116 | 59.51 | 41.15 | 38.87 | 39.32 | 138 / 153 |
| July 1, 2017 | 78 | 36 | 276.03 | 237.93 | 253.65 | 237.52 | 39 / 39 |
| July 5, 2017 | 133 | 49 | 139.15 | 88.08 | 84.90 | 84.34 | 61 / 72 |
| Equal test dates | 211 | 85 | 207.59 | 163.01 | 169.27 | 160.93 | 100 / 111 |

The 4.93% average saving against context hides the difference between
days. Against B's own history it was 1.27%. On July 1 the cue helped
both 182a (338.90 → 326.05 on 44 targets) and 182b (168.40 → 148.99
on 34) against context. On July 5 the cue helped
when B was 186a (140.53 → 134.12 on 41 targets) and hurt for 186b
(29.27 → 34.57 on 92). Even knowing all outcomes, the best nonnegative
weight on the same deviation was 0.139 on July 5, saving only **1.85%**.
This bound applies to this adjustment on these cases. To check it,
divide the weighted mean of (observed − context) times A's deviation
by the weighted mean squared deviation and floor the result at zero.

**One cue, two opposite results.** For `sw17_186a_69` (bin row 84511),
the forecast for `sw17_186b_106` went from 15.45 to 20.99 Hz against
20 observed. For the very next opening, `sw17_186b_107`, that same
cue pushed 15.09 to 20.55 Hz against just 6 observed (rows 89870 and
89881 including the header). B had already started fast on the previous
pursuit. Repeating that high rate failed too.

## Was there anything special about the latest opening?

Cycle A's rates within the same tag and 250 m depth band, keeping all
uses of one buzz together and all other information fixed. All 85 cues
could change. The observed saving of 8.34 Hz² lies inside the central
95% of rotated savings (0.12 to 17.80, median 9.58, add-one tail .594).
These rotations can use later values and disrupt trends. They test
alignment, with no population uncertainty estimate from two dates.
Dropping any single A and all its uses left a saving of 5.30–11.07 Hz².
One A supplied 14 targets.

[After seeing that result](../../experiments/buzz-opening-checks.md),
we calculated the exact mean error across offsets, averaging each
target's loss over every eligible opening in its band. We also tried
the **immediately preceding** opening on A's tag, requiring it to have
finished within ten minutes before A started. Only A's rate changes.
The older observation would also have been available in time.

| Comparison | Targets | Context | Latest | Substitute |
| --- | ---: | ---: | ---: | ---: |
| All offsets, July 1 | 78 | 253.65 | 237.52 | 233.97 |
| All offsets, July 5 | 133 | 84.90 | 84.34 | 86.12 |
| All offsets, equal dates | 211 | 169.27 | 160.93 | 160.05 |
| Older opening, July 1 | 54 | 264.15 | 245.71 | 236.96 |
| Older opening, July 5 | 99 | 84.37 | 85.30 | 88.89 |
| Older opening, equal dates | 153 | 174.26 | 165.51 | 162.93 |

The older rate beat the latest overall, with the reverse on July 5.
Persistent differences between tags or prey layers could help even
when the particular opening is irrelevant.

## What changes the result?

Each cell gives targets and context → cue error. Fits are unchanged.

| Check | July 1 | July 5 |
| --- | --- | --- |
| First target per A | 36 · 183.39 → 162.90 | 49 · 67.70 → 66.20 |
| All three opening bins pass the source filter | 28 · 252.27 → 249.39 | 5 · 39.52 → 57.99 |
| A finished before P began | 78 · 253.65 → 237.52 | 132 · 85.32 → 84.14 |
| At least 30 s until B's next marked start | 49 · 199.94 → 172.57 | 91 · 60.47 → 62.53 |
| A clock −15 s, reselect | 79 · 249.87 → 232.49 | 130 · 86.31 → 86.96 |
| A clock +15 s, reselect | 75 · 262.96 → 250.01 | 133 · 85.92 → 85.10 |
| Positive counts in all three bins, post hoc | 70 · 218.43 → 197.10 | 130 · 79.89 → 79.98 |

Keeping just the first target per A **does** clear the 2% threshold
against context on both days. That subset favors the rule, but changes
the question and sample. The quality check has very little coverage on
July 5. Five target bins had zero detections, four on July 1. That is
a measured count, with possible detection errors. We never fill missing
bins with zeros. Excluding windows touching the listed experimental
runs left all 211. The delay and run checks were added after training
and before testing.

## Coverage, timing and verification

Sequential counts start at every possible P. When the latest eligible A
or immediate next B has a bad bin, an older or later one cannot replace it.

| Deployment | Marks | Past cutoff | No A in window | Missing P or A bin | Prior bin unfinished | Last mark | Outside horizon | Missing B bin | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 586 | 0 | 224 | 38 | 0 | 0 | 33 | 0 | 291 |
| 182 | 230 | 63 | 66 | 5 | 0 | 0 | 17 | 1 | 78 |
| 186 | 466 | 29 | 236 | 51 | 1 | 1 | 13 | 2 | 133 |

Of 1,282 marks, 1,107 had usable openings. The bin for
`sw17_186b_138` ended 0.010 s beyond its marked duration. It could
not supply P at that instant. It did qualify once as an outcome and
once as an older cue under the rounding allowance. Removing both
after inspection leaves 131 on July 5 and 84.90 → 84.23 Hz².

[Isojunno and Miller (2018)](../../SOURCES.md#s101b-buzz-tables)
and their field teams supplied tag records, audited boundaries and
detected clicks. We reused [recording origins](../../SOURCES.md#s148m-norwegian-minute-records)
and [deployment cutoffs and runs](../../SOURCES.md#s101t-paired-tag-times)
via [T-119](buzz-peaks.md). See the [clock checks](pursuit-rate.md#correction-after-the-clock-audit-in-148).
These are the same deployments used in [T-101](pursuit-rate.md),
[#150](https://github.com/DenisSergeevitch/whales2human/pull/150),
[#234](https://github.com/DenisSergeevitch/whales2human/pull/234) and
[#236](https://github.com/DenisSergeevitch/whales2human/pull/236).
A separate decimal-time join and augmented least-squares fit recovered
all 502 training and test triples and bin rows exactly. Predictions
and errors agreed within 10⁻⁸. This verifies the calculation on reused data.

Separate tags identify the wearers independently of matching rhythms.
The source audit cannot rule out echoes or competing clicks in these
tables. We lack continuous coverage between marks, distance, direct
arrivals and evidence that B heard A. Retire this update. For a new
test, measure the sound reaching B on fresh synchronized tag pairs,
mark openings blind to the ending and compare the latest and previous
A openings at similar depth with B's movement known before arrival.
