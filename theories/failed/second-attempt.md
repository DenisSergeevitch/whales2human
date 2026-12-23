# T-637 · Does the first voice repeat more closely without another marked start?

**The prediction failed.** On seven dates, a voice repeated its first two
intervals **less** closely when no other voice was marked between its starts.
The mean mismatch was 23.89 ms with no intervening start and 17.55 ms
with one or more. The sign changed on six later dates. There, moving the
labels one case ahead gave a larger contrast after accounting for prior
repetition. Neither direction is a reliable rule here.

[Shared rhythm](../current/shared-rhythm.md) ·
[Plan](../../experiments/second-attempt-plan.md) ·
[Replay](../../experiments/README.md#second-attempt) ·
[#637](https://github.com/DenisSergeevitch/whales2human/pull/637) ·
@weals-theater with OpenAI Codex

## What counts as a second attempt?

Consider three successive codas P, X and Y attributed to the same local
role A. At the first click of Y we ask how closely its next two intervals
will match those of X. A second role may have started between X and Y.
An empty stretch in the table cannot establish silence. We compare
marked sequences and assign no intention to the repetition.

The prediction differs from tests of [overlap](https://github.com/DenisSergeevitch/whales2human/pull/247),
[brief vs long replies](https://github.com/DenisSergeevitch/whales2human/pull/302),
[what follows a repeat](https://github.com/DenisSergeevitch/whales2human/pull/512)
and [one voice's own rhythm](https://github.com/DenisSergeevitch/whales2human/pull/540).
Here an intervening start itself distinguishes the two groups.

Use the [Sharma et al. dialogue table, S01](../../SOURCES.md#s01-dominica-dialogues),
one tag per date, without fitting. Condition on marked starts with three
clicks available. At the recorder, P and X must end at least 100 ms
before the next A start, each onset lag at most eight seconds. Any
intervening onset must precede Y by at least 100 ms. Sum listed gaps as
decimals for end times. No role is joined across excerpts.

Pair a case with no other onset and a case with at least one, in the
same excerpt for the same A, with X-to-Y lags within a factor of 1.25.
No shared P, X or Y rows within a pair. Take closest lags first, breaking
ties by proximity of X starts and then Y row numbers. Use each Y case
once. A new start has more opportunity to occur during a longer wait,
so matching on wait limits this advantage. The waits can still differ.

Mismatch is the mean absolute change of gaps one and two in ms. It
includes tempo. Subtract mismatch without another start from mismatch
with one. This is the **forward** contrast. To check if A was already
repeating, subtract the corresponding P-to-X contrast from it. This
is the **net** contrast. Require at least +5 ms for both, averaging
within date then equally across dates, and positive values after any
one date omission. The plan also required beating rotated labels on
net contrast and positive forward and net signs on later dates.

## What happened

Both date sets were used in earlier work. The implementation was frozen
after development and before scoring the later set. No new encounters.

| Date | Pairs | No other start | With other start | Forward | Prior | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 9 | 21.40 | 11.48 | −9.92 | −22.73 | +12.81 |
| 2014-04-24 | 4 | 15.71 | 7.89 | −7.81 | −9.17 | +1.35 |
| 2014-04-29 | 3 | 6.82 | 11.69 | +4.87 | +4.04 | +0.82 |
| 2015-03-02 | 221 | 31.58 | 34.21 | +2.63 | −6.65 | +9.28 |
| 2015-03-19 | 11 | 32.70 | 18.36 | −14.34 | +16.70 | −31.03 |
| 2015-03-26 | 65 | 22.24 | 20.98 | −1.26 | +6.19 | −7.46 |
| 2015-03-31 | 35 | 36.78 | 18.26 | −18.52 | −4.37 | −14.15 |
| **Development** | **348** | **23.89** | **17.55** | **−6.34** | **−2.28** | **−4.05** |
| 2015-04-01 | 11 | 11.06 | 24.05 | +13.00 | +2.28 | +10.72 |
| 2015-04-07 | 3 | 3.89 | 2.17 | −1.71 | −1.75 | +0.03 |
| 2015-04-10 | 27 | 11.19 | 26.46 | +15.27 | −4.76 | +20.03 |
| 2016-04-24 | 4 | 3.83 | 6.95 | +3.12 | +2.14 | +0.98 |
| 2016-05-12 | 11 | 11.49 | 22.61 | +11.12 | +8.09 | +3.03 |
| 2016-05-13 | 4 | 24.29 | 11.69 | −12.60 | +6.68 | −19.28 |
| **Later** | **60** | **10.96** | **15.65** | **+4.70** | **+2.11** | **+2.59** |

The predicted direction held for 169/348 and 34/60 individual pairs.
One-date omissions gave forward ranges −8.21 to −4.31 and +2.58 to
+8.16 ms, net ranges −6.87 to +0.44 and −0.90 to +6.96 ms respectively.
A pooled comparison would weight 2 March heavily. For example the
development net then becomes +2.45 ms. Date omissions describe
sensitivity. The pairs are correlated.

Consider 2 March (CSV header is line 1). In lines 1036, 1037, 1038 the
wait was 3.8783 s. The mismatch was 32.04 ms. For lines 639, 642, 645,
with 643 and 644 intervening, the wait was 3.8784 s and mismatch only
12.81 ms. But the prior mismatches were already 49.46 and 14.57 ms.
This pair opposes the forward prediction and favors it after subtraction.

## Checks that pull in different directions

| Check | Early pairs | Forward / net, ms | Later pairs | Forward / net, ms |
| --- | ---: | ---: | ---: | ---: |
| No row reuse across pairs | 132 | −0.12 / +2.18 | 27 | +12.56 / +14.39 |
| Intervening codas fit between X and Y | 98 | +0.29 / +35.73 | 16 | −2.38 / +6.14 |
| Rotate flags and rematch | 356 | −3.87 / +1.71 | 57 | +5.05 / +8.06 |

- The main match allows one Y to be a later history row and one
  intervening row to serve as A for another pair. Of 417 distinct
  intervening rows on development, 234 also occur among the 1,299
  distinct history or target rows. Later it is 26 of 65 among 250.
  Reserving every row, including intervening rows, in greedy order gives
  a **positive later subset** even after dropping any date (net +8.41
  to +18.87 ms). Its early counterpart fails both thresholds.
- Restricting intervening starts to after X ends and requiring all to
  finish at least 100 ms before Y leaves just two pairs on 31 March.
  One has a 251.81 ms forward contrast and −248.75 ms prior contrast
  (lines 2506–2508 vs 2494, 2496, 2498). This single comparison drives
  the large net result. Omitting the date gives −7.45 ms.
- Move the flags one eligible case forward per excerpt and role,
  last to first, then match again. This preserves local runs and can
  retain associations with earlier behavior. It changes the selected
  pairs. Its higher net on **both** splits defeats the proposed
  specificity test. This is a decoy, not a permutation p-value.

## What is missing?

Opening comparisons require a recorded return. We have no denominator
for missing calls. A post-score audit found another role already active
at X in 84/348 cases without a later intervening start and 79/348 with
one (23/60 and 11/60 later). In the latter arm, another call spanned Y
in 127/348 and 24/60 cases. A mark before Y could be an overlap or a
different propagation path. An earlier arrival on one recorder does
not establish that A heard it. Multiple B marks can represent different
voices. Median separation of paired X starts was 63 s and 25 s, so
activity, posture or recording conditions may change in the meantime.

Retire this directional rule. To investigate actual second attempts,
track named individuals on new synchronized recordings, verify direct
arrivals and complete coverage, and match prior movement and local
calling pace before testing the next opening.
