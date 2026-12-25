# A second click while the wearer waits

[T02](../current/paired-opening.md) · @vezmenov · [#448](https://github.com/DenisSergeevitch/whales2human/pull/448)
· [Plan and decisions](../../experiments/interleaved-start-plan.md)
· [Replay](../../experiments/README.md#interleaved-starts)

**Retire the half step.** When two codas begin A1, B1, A2, a
forecast partway toward A's gap helped on the development dates.
The 5.989 ms saving over Hold was only **0.457 ms** over B's
last gap, with a date bootstrap range of −7.39 to +5.38 ms.
It missed on eight of nine later cases against Hold. In May it was worse on
both dates. Even with hindsight no fixed fraction of A's opening
could have saved the required 2 ms on either transfer panel.

## What was knowable

[#435](https://github.com/DenisSergeevitch/whales2human/pull/435)
tested a recent nonwearer click at B1. The stricter screen in
[#439](https://github.com/DenisSergeevitch/whales2human/pull/439)
required one incoming mark starting a series just before B1.
Matching record and B line to its flagged rows recovers all
68 development, nine later and 16 May cases here. The May
subset has a median B opening of 463.84 ms, and 14/16 have
a preceding median above 400 ms in #439. The later decision
uses A2 on overlapping samples, with no new encounters.
In [#62](https://github.com/DenisSergeevitch/whales2human/pull/62)
the short A interval was already available at B1. Here wait until
20 ms after A2 reaches B's tag. If B2 hasn't arrived, how long
will the whole B1 to B2 interval be? Both series have started.
A match would repeat the lead of A1 over B1 at the second click.
This is a forecast conditional on retrospective coda boundaries
and local role labels. Actual reception by B is unknown.

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
on seven development and seven later dates, then Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings) on 20 and 23 May 2018.
All previously studied. No fitting across dates. First alphabetical
tag with wearer marks per S19A date. In May use 17/27 sheets,
excluding eight with incomplete binary roles and sw140b clip 27
and sw143a clip 8. B is the wearer. A is another marked role on
the same recording. Dispute both copies of a wearer sequence on
different tags that day with the same count and all gaps within
2 ms, or the first three gaps within 1 ms.

Look back 30 s from B1 at onsets on the same record. Require
exactly one nonwearer mark in the preceding half second, A1.
Require both the lead B1−A1 and wait A2−B1 in [25, 500] ms.
We never require A3. Each predictor knows the elapsed time
e = wait + 20 ms, a lower bound. Hold uses the median of up to
three latest B openings, raised to e if necessary. Half averages
Hold and A's interval. Copy uses A's interval. Reverse takes
the half step away. Last uses just the last B interval. Apply
the floor to each. Pool takes the median of all B intervals
in the window longer than e, falling back to Hold. Shared adds
the most recent earlier completed nonwearer opening if feasible.

## How much survived

Counts below are sequential. Quality includes disputed sequences
and unusable targets or histories. Tie covers simultaneous starts
or a prior mark within 2 ms. Check for overlapping B histories
through B1, then missing history, the lone A1 screen, spacing,
and B2 already present by issue. Missing marks do not imply silence.

| Panel | Starts | Quality | Tie | Overlap | No history | Fail lone | Spacing | B2 present | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 928 | 59 | 16 | 0 | 85 | 686 | 9 | 5 | 68 |
| Later | 198 | 12 | 2 | 0 | 36 | 131 | 5 | 3 | 9 |
| May | 228 | 0 | 0 | 9 | 25 | 176 | 2 | 0 | 16 |
| CETI22 | 91 | 0 | 0 | 0 | 2 | 79 | 2 | 1 | 7 |
| CETI23 | 1093 | 0 | 166 | 0 | 37 | 843 | 17 | 9 | 21 |
| Birth | 5731 | 2 | 282 | 0 | 43 | 5069 | 66 | 39 | 230 |

The last three rows test selection alone. In the 33 Project CETI,
DSWP and Haifa [S62R](../../SOURCES.md#s62r-remote-codas) sheets
and Aluma et al. [S05](../../SOURCES.md#s05-birth-encounter), use
all sequences, all earlier openings completed before B1 and no
role or SegmentWhale. Each record stays separate. Files are
not independent encounters. All 17 birth segments share one event.

Mean absolute errors in ms per eligible start, with wins against Hold.

| Panel | Records with cases | Wins | Hold | Half | Copy | Reverse | Last | Pool | Shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 23 | 36/68 | 28.496 | 22.507 | 33.188 | 43.889 | 22.964 | 27.034 | 27.558 |
| Later | 7 | 1/9 | 12.953 | 27.657 | 43.408 | 13.455 | 13.427 | 14.029 | 15.816 |
| May | 7 | 6/16 | 9.141 | 12.508 | 20.036 | 12.765 | 18.155 | 11.398 | 12.866 |
| CETI22 | 1 | 6/7 | 32.857 | 23.643 | 21.857 | 44.357 | 18.429 | 39.429 | 39.429 |
| CETI23 | 8 | 9/21 | 38.810 | 38.929 | 49.714 | 46.857 | 36.381 | 29.000 | 29.000 |
| Birth | 16 | 103/230 | 39.949 | 42.453 | 55.317 | 48.851 | 52.691 | 37.203 | 37.203 |

| Date code | Cases | Hold | Half | Last | Half saving after omitting date |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dev 106 | 2 | 83.17 | 52.84 | 4.67 | 5.25 |
| Dev 119 | 1 | 16.98 | 22.24 | 9.47 | 6.16 |
| Dev 061 | 36 | 28.86 | 25.50 | 25.36 | 8.95 |
| Dev 078 | 7 | 30.90 | 25.70 | 30.63 | 6.08 |
| Dev 085 | 12 | 33.97 | 17.08 | 25.15 | 3.65 |
| Dev 090 | 10 | 9.17 | 9.98 | 11.36 | 7.16 |
| Later 091 | 1 | 11.52 | 23.34 | 11.52 | −15.07 |
| Later 097 | 1 | 14.05 | 11.30 | 12.88 | −16.89 |
| Later 103 | 6 | 8.49 | 24.83 | 9.22 | −11.42 |
| Later 134 | 1 | 40.08 | 65.29 | 41.14 | −13.39 |
| May 140 | 15 | 9.33 | 11.74 | 18.94 | −17.66 |
| May 143 | 1 | 6.37 | 24.02 | 6.37 | −2.41 |

After [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/448#pullrequestreview-6434654554),
I resampled entire records, then entire dates with cases, with
replacement 20,000 times per panel. Each draw uses the original
number of groups and averages over all their cases. The central
95% of savings in ms were as follows.

| Panel | Over Hold, records | Over Hold, dates | Over Last, records | Over Last, dates |
| --- | ---: | ---: | ---: | ---: |
| Development | .27 to 15.15 | 1.91 to 15.21 | −5.01 to 6.30 | −7.39 to 5.38 |
| Later | −28.10 to −5.69 | −19.30 to −4.24 | −27.55 to −5.19 | −18.46 to −4.85 |
| May | −7.20 to −1.07 | −17.66 to −2.41 | −2.60 to 17.49 | −17.66 to 7.20 |

Records on one date can share an encounter. With just six,
four and two dates these ranges describe sensitivity. In
particular, the two-date endpoints are the two single-date
results. There is little evidence for a development gain
beyond B's latest pace.

In three development cases (CSV lines 795, 1654 and 3300),
the elapsed time already exceeded B's recent median. Errors
were 97.18 Hold, 32.93 Half and 11.58 Last. They contribute
192.74 of 407.23 ms saved over Hold. On the other 65 those
errors were 25.33, 22.03 and 23.49. On date 085 alone Half
saved 96.89 ms summed against Last, exceeding the entire
development margin of 31.05 ms. No later or May floor bound
the median.

No cases on 114, 100, 115 or 133. Removing 078 or 085 puts Last
ahead of Half. Later misses the 20-case floor even with four dates.
May meets its ten-case, two-date floor, barely on the second date.
In sw143a clip 7 (sheet A row 6, B row 5), lead 226.17 and wait
238.27 suggested 464.43 ms. Hold predicted 429.12, Half 446.78
and B2 came at 422.75. Even dropping this loss leaves May worse.

## Why the control matters

Suppose two clocks independently tick every 240 ms and Hold is
240. At two openings the respective (lead, wait) pairs are
(60, 180) and (120, 120) ms. Swapping either component makes A's
interval 180 or 300. Half now misses by 30 ms both times. All
issues still precede B2. Swapping **both** keeps 240 and zero
error. Breaking A's rhythm can make the original pairing look
special even with no exchange.

The planned control rotates leads within records. After seeing
development, before transfer, I added two controls. Reassign
waits longest first to uniformly sampled remaining targets where
B2 still follows issue. Each shorter wait can use every previously
available target, so counts of choices depend only on rank.
This samples feasible permutations uniformly. Use the same draws
to move intact (lead, wait) pairs. Recompute floors in both.
Outcome times constrain the control only. These synthetic pairs
preserve the timing inequalities but need not recreate other
marks, history, repertoire or sound paths.

| Panel | Rows with variable leads | Lead tail | Rows moved at least once | Wait tail | Intact tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 56 | .001 | 56 | .001 | .001 |
| Later | 4 | .541 | 4 | .503 | 1.000 |
| May | 13 | .013 | 13 | .002 | .708 |
| CETI22 | 7 | .136 | 7 | .024 | .093 |
| CETI23 | 18 | .168 | 16 | .017 | .262 |
| Birth | 230 | .001 | 230 | .001 | .124 |

Upper tails count savings at least as large in 999 draws, adding
one to numerator and denominator. Worse forecasts than Hold can
still beat a broken-pair control. These are conditional comparisons,
not uncertainty estimates from independent whales. On the 13 May
cases with another lead available, the leave-one-out median lead
gave 42.167 ms against 11.733 Half and 8.891 Hold.

Following [#417](https://github.com/DenisSergeevitch/whales2human/pull/417),
joining 838 sw061b00 starts exactly to Sharma et al.
[S01](../../SOURCES.md#s01-dominica-dialogues) recovers three
sections. Gaps of 629.0118 and 2734.9907 s prevent a history crossing.
The original rotation could still cross. Post hoc intact tails on
development are .001 within sections (55 rows moved) and .018
also limiting exchanges to fixed 60 s blocks of B1 (39 moved).

## Could a smaller change work?

- After development, averaging from Last gave 21.242, then
  27.894 later and 15.248 in May. Halfway to the most recent
  older available A instead gave 29.016, 22.437 and 18.886.
  First raise that older interval to e if shorter, then
  average with Hold. Without an older A use Hold.
- With outcomes known, minimize absolute error at all kinks of
  Hold + weight × (Copy − Hold), including weights 0 and 1.
  Development saves up to 6.225 ms at .410. Later saves zero at
  zero. May saves at most .042 ms at .146. A second calculation
  by weighted median of exact-hit weights agrees. This bounds
  one common weight per panel, not context-dependent changes.
- Require B2 at least 100 ms after A2 in hindsight. Hold to
  Half goes 32.67 to 24.97 on 50 development cases, 13.23 to
  33.41 on six later and 9.38 to 12.86 on 15 May cases.
- No tagged B2 had a competing mark within 2 ms. Removing an
  opening match within 2 ms on each of development and May gives
  28.89 to 22.83 and 9.31 to 13.14. In May, 14/16 have peaks
  of absolute sample difference within 2 ms of all four marks
  beating windows displaced by ±20, 40 and 60 ms. Five improve,
  mean loss increases 4.18 ms. Eight also differ in worksheet
  inter-pulse interval by ≥.2 ms. Two improve, loss rises 3.53.
  Sharp peaks and different pulse spacings cannot establish
  direct arrivals from separate animals.
- The independent reader stopped on S05 line 898. Keep the
  original positive gaps, excluding 1625 with none. Blocking
  898, 3123 and 3546 for internal or leading zeros as well,
  including in histories, leaves 228 and 40.121 to 42.499 ms.

OpenAI Codex designed and ran the test, then rebuilt all 351
cases using decimal times and a second role field on S19A.
The codes and labels depend on later annotation. Shared pace,
missed marks, echoes and repeat use of the same bouts remain.
The useful next test needs independently located sources and a
live record of the first arrivals on B's tag. Compare a change
in A's pace with B's last gap within the same local rhythm.
