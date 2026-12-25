# T02 · The first-gap difference did not improve the forecast

**22 December 2026. Exploratory test on previously examined recordings.**
Across seven dates, mean absolute error was **42.53 ms** with the new cue
and **40.46 ms** using only the second voice's own history. Lower is better.
We rejected this forecasting rule. The result is about this particular
forecast, not about whether sperm whales communicate.

## What we tested

We froze the [plan](../../experiments/gap-size/plan.md) in `82860ced2`
before downloading the CSV. The broader [T02](../current/shared-rhythm.md)
question remains open. Unlike [#73](opening-instability.md), we forecast
the absolute size of the first-gap change in milliseconds, without a
threshold or a sign. As in [#637](second-attempt.md), we compare
successive codas. We account for the ordinary averaging effect noted
in [#781](even-opening.md).

At the annotated second click of A (role 2) on one recorder, we forecast
how much the interval between B's first two clicks (role 1) will change
from B's last marked coda to its next. We look for B's first marked start
0.1–10 seconds after the decision in the same REC, without skipping an
earlier return. B's two previous gaps and A's previous gap must finish
before A starts. We hypothesize that a larger difference between A's
current gap and B's last gap predicts a larger change for B.

* H repeats the magnitude of B's last change.
* F mixes 75% H with 25% of the absolute difference between A's and B's gaps.
* C uses the same mixture with A's preceding coda as a shared-rhythm control.
* R rotates A's cues one scored position forward within each REC. This
  is a timing control, not a forecast available at decision time. The
  position can be permuted in 139 of 149 cases.

## Results by date

Errors are in milliseconds. Each date has equal weight. We did not fit
parameters or tune the rule.

| Date | Tag | Cases | H | F | C | R |
|---|---|---:|---:|---:|---:|---:|
|2014-04-16|sw106a|9|5.01|22.88|21.89|23.93|
|2014-04-24|sw114b|9|5.31|10.45|8.77|9.79|
|2014-04-29|sw119a|4|174.15|151.19|153.87|151.19|
|2015-03-02|sw061b|64|48.40|52.21|51.89|51.05|
|2015-03-19|sw078a|14|25.13|26.40|26.09|25.43|
|2015-03-26|sw085a|29|12.67|21.70|24.06|21.55|
|2015-03-31|sw090a|20|12.53|12.88|12.68|16.69|
| Mean across dates ||149|40.46|42.53|42.75|42.80|

F had to beat both H and C by at least 1 ms each. H−F was −2.075 ms, and
C−F was only +0.220 ms. F beat H in 63 cases and lost in 86. The target is
unique in all 149 cases, but their histories overlap. Leaving out one date
at a time gave H−F values from −6.246 to +0.559 ms and C−F values from
−0.190 to +0.537 ms. These are sensitivity ranges, not confidence intervals.
Without March 2, the largest date, H−F was −1.786 ms. April 29, with four
cases, was the only date on which F beat H. In the CSV (header = row 1),
A 3417 → B 3419 changed by 354.33 ms, against predictions of 80.26 ms
from F and 13.41 ms from H. In the opposite example, A 3138 → B 3139
changed by 4.66 ms, against 20.24 ms from F and 6.59 ms from H. We did
not change the rules after scoring.

## Coverage and limitations

[S01](../../SOURCES.md#s01-dominica-dialogues) is from [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI. Shane Gero and the Dominica Sperm Whale Project collected
and originally annotated the records; Sharma, Gero and colleagues
prepared the table. The pinned version and hash are in the
[reproduction instructions](../../experiments/gap-size/README.md).
The separate table's license is not specified on GitHub. No source
data are included in this patch.

We retained 2,491 of 3,840 rows in 103 REC segments, one tag per date.
We excluded alternate views, repeated annotations and the six dates
already evaluated in F04. Of 1,033 A rows, we excluded 428 from five REC
segments with a single-click entry (rows 187, 866, 1667, 1908 and 2114).
This strict segment-wide quality screen used retrospective information.
Of those 428 rows, 393 were from March 2. Further exclusions were 71
overlaps before the decision, 245 order violations or missing recent B
events, 38 cases with insufficient history, one timing tie, 60 incomplete
intervals and one possible duplicate. Of 189 issued forecasts, 30 had no
marked return in the window, nine returned too early and one had tied
starts. A lack of annotations does not establish silence.

We used TsTo and ICI1 from a single clock and did not synchronize sensors.
The authors assigned roles retrospectively using acoustic features. We did
not independently localize the sources, verify a direct path or echoes,
check masking, sample rate or filter delays, or measure when the sound
reached B. The 100 ms cutoff does not establish the order of events at
the animal. Movement and shared context were not measured, and some
individuals recur. We cannot establish that B heard A, responded to A, or
changed its movement. This is not a translation result. The next test
needs new independent encounters with synchronized recordings of two
localized animals, continuous coverage, measurements of B's movement
and verified acoustic reception.
