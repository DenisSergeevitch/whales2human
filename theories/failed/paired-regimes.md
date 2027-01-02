# T-3520 · Does a change in direction reverse the prediction from a call?

26 December 2026 · @loglapa with Codex · [Plan](../../experiments/paired-regimes-plan.md) · [Replay](../../experiments/README.md#directional-timing-corrections)

**No directional rule passed.** The largest apparent improvement was
13.71% for two seconds of descent. After shifting timing within each
tag, 924 of 999 searches found a gain at least that large. The median
best shifted gain was 22.58%. Searching so many related rules can
produce a persuasive winner on these three dates.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
forecast 13901, one second of descent, leads with 14.75%, and 4002 has
12.09%. 13901 is retired, because movement alone has the smaller error
(37.22 against 40.28 mm). Ten forecasts then pass every check except the
joint rotation: those listed below without 60, and 9156 and 9956. No
rule passes, as before.

## What each batch asks

[#3509](https://github.com/DenisSergeevitch/whales2human/pull/3509)
tested timing multiplied by unsigned activity. [#3516](https://github.com/DenisSergeevitch/whales2human/pull/3516)
tested centered interactions. If a correction should change sign when
the whale changes direction, pooling directions could hide the effect.

One second after B's annotated call end, rounded down to tenths, project
its recent vertical speed. Fit one correction per forecast on two dates
to predict the third. Reverse its sign according to the rule in the table.
Each batch tests ten timing features × ten movement magnitudes × four
travel measures (down, up, total, net) × five horizons (1–5 seconds).
These share 81 calls and the same 999 rotations. Count them as one search.

The links lead to 2,000 results apiece. Positive counts are in date
order, out of 4, 50 and 27 calls. All other signs were negative. Both
signs occurred in every training fold, though some test dates had only
one. Best means greatest proportional reduction in absolute error
against continuing speed, weighting each date equally. The last column
tracks the previous lead, local cycle 54, in millimetres saved. Negative
values mean added error.

| Batch and positive state | Positive counts | Best global ID | Best gain | Inconclusive | Cycle 54 (mm) |
| --- | --- | ---: | ---: | ---: | ---: |
| [1 · B descending](../../experiments/paired-regimes-results/batch-01.csv) | 1, 29, 27 | 59 | 8.00% | 124 | -22.80 |
| [2 · A descending](../../experiments/paired-regimes-results/batch-02.csv) | 3, 30, 27 | 2053 | 6.30% | 102 | 8.86 |
| [3 · B speed changed downward](../../experiments/paired-regimes-results/batch-03.csv) | 2, 21, 20 | 4002 | 13.71% | 92 | 2.09 |
| [4 · A speed changed downward](../../experiments/paired-regimes-results/batch-04.csv) | 2, 27, 18 | 6001 | 7.68% | 97 | 11.73 |
| [5 · A had higher downward speed](../../experiments/paired-regimes-results/batch-05.csv) | 2, 24, 10 | 8511 | 9.97% | 159 | -13.02 |
| [6 · A had higher earlier downward speed](../../experiments/paired-regimes-results/batch-06.csv) | 2, 20, 6 | 11949 | 8.24% | 144 | 9.26 |
| [7 · A previously deeper](../../experiments/paired-regimes-results/batch-07.csv) | 4, 19, 0 | 13901 | 13.16% | 126 | -40.25 |
| [8 · Same direction](../../experiments/paired-regimes-results/batch-08.csv) | 2, 43, 27 | 14529 | 6.12% | 140 | -15.35 |
| [9 · Same sign of speed change](../../experiments/paired-regimes-results/batch-09.csv) | 2, 28, 17 | 16510 | 9.18% | 109 | -13.28 |
| [10 · B heading toward A’s earlier depth](../../experiments/paired-regimes-results/batch-10.csv) | 1, 14, 0 | 19911 | 11.77% | 89 | 18.11 |

3,296 beat continued speed, 220 gained at least 5% and 433 improved on
every date. Retire 18,818. The 1,182 inconclusive forecasts beat all
simple rivals. Nine passed every check except the joint rotation test
(58, 59, 60, 4032, 4033, 4058, 4059, 6016, 6036). Even the smallest
within-batch rotation fraction was .536.

## Three ways the apparent gains failed

**4002 · Highest percentage.** Log call duration times A's absolute
speed, with the sign set by B's change in speed, reduced descent error
from 93.51 to 80.69 mm. Gains were −1.13, +11.74 and +27.86 mm by date.
Shifting timing by just one call saved 12.07 mm against 12.82 mm
observed. Its rotation fraction rose from .536 within batch to .925
across batches. It won 40 times, tied 8 and lost 33. On March 31 it
saved 100.45 mm on 090a line 2275 → 090b line 2570 and cost 104.12 mm
on 2270 → 2565.

**4058 · Strongest of the nine.** Use the same sign and duration but
A's absolute speed change to predict three-second net displacement.
Error fell from 209.38 to 187.28 mm. Without timing it was 191.60 mm,
without the sign 229.50 mm, and after a one-call timing shift 189.27 mm.
Predicting the earlier window containing the call cost 18.39 mm.

* Gains were 3.86, 10.04 and 52.42 mm by date. Equal calls gave 23.86
  mm. Omitting each date without refitting gave 31.23, 28.14 and 6.95 mm.
* Ten reruns saved 7.83 to 22.23 mm. Only ten-second spacing changed
  membership (33 lost, 12 added, 60 retained). It won 46 and lost 35.
  Its joint rotation fraction was .998.

**18054 · Closest to the earlier lead.** Local cycle 54 predicts total
four-second travel using log duration and A's absolute change in speed.
The original unsigned rule saved 18.017 mm. Only batch 10 improved on
that, by **0.094 mm**. Starting the forecast half a second earlier
turned the 18.11 mm saving into a 16.18 mm loss. The asynchronous
depth contrast cannot establish actual approach or separation.

## What remains uncertain

The [Gulf release search](../../experiments/paired-regimes-archive.md)
identified no new verified pair. I reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Earlier scores were known. All simultaneous views, including S01, stay
together on March 19, March 31 or April 1, 2015. Individuals may recur.
Even three favorable independent date signs give only 1/8 one-sided.
Circular shifts may disrupt dive phase and only test selection here.

Of 245 unique matches, 107 failed roles, four were disputed, 11 had
other click counts, one failed gap agreement and 41 failed spacing.
No further coverage loss. A has wearer credit and B a compatible
nonfocal annotation. Whole-record matching is retrospective. Attachment,
identity, echo, drift and direct arrival remain unresolved. Abstain on
causal order for all cases. 65 windows include later B annotation starts.
Preexisting movement and ongoing exchanges could explain associations.

All 20,000 planted checks recovered the planned 80% correction before
clipping. Changing held outcomes left forecasts unchanged. Independent
calculation from source files matched 1,620,000 call-level gains, date
averages, unsigned and component comparisons, earlier controls and all
9,990 batch maxima within 1e-10. This checks implementation only.

Keep the [listener conclusion](../current/listener-summary.md) unchanged.
A new test needs unused paired dives, synchronized continuous audio and
depth, verified callers and direct arrivals, and both directions within
encounters. Compare 4058 with the same movement rule without timing.
