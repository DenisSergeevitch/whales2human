# T-3321 · Does the other tag predict the same pulse profile?

26 December 2026 · @weals-theater with OpenAI Codex · [#3321](https://github.com/DenisSergeevitch/whales2human/pull/3321)
· [Plan](../../experiments/paired-profiles/plan.md) · [Replay and inputs](../../experiments/paired-profiles/README.md)

**The two-profile assignments agree on 22/22 forward comparisons in
the first conversation, but only 13/21 in the second.** A third profile
improves some predictions. In the second conversation there is a concrete
reason this can happen even without a third caller. Two extreme readings
take up one of the fitted groups. Giving the model another group lets it
separate the remaining measurements again.

## What can an earlier series tell us?

On 31 March 2015 two tags, sw090a and sw090b, recorded the same series
of clicks off Dominica. We used the interval between pulses **inside**
a click (IPI) from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment),
paired by [@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3074).
Our earlier [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
and [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302)
asked whether the recorded intervals separated three levels.
This time **one recorder's value for each test series is hidden**.
The question is whether a third level learned only from earlier series
improves its prediction.

For each tag take the median of at least three usable intervals per
series. Fit one, two or three groups on earlier predictor medians alone.
Each group needs at least three series. Match the current predictor to
the nearest fitted center and report the other tag's training median
for that group. Reverse the tags and repeat. Low, middle and high are
ranks within each new fit. They can change meaning over time.
The data are already matched by timing. No signal was localized.
We cannot establish continuous identity or the actual number of whales.

## Forward comparison

The first bout has 34 linked series, 33 with enough measurements on
both sides, 22 also with sufficient prior training. The second has 42
linked, 31 measured, 21 scored. Five unlinked rows in that bout are
outside the comparison. The two directions reuse the same series.

**Mean absolute error in 1/120 ms ticks.** Lower is better. Offset adds
the median past difference to the current predictor. Last repeats the
last eligible training response. Shifted uses the previous test input
within each quarter, wrapping around, with each fit held fixed.

| Bout | Direction | One | Two | Three | Raw | Offset | Last | Shifted two / three |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First | a to b | 6.34 | 3.36 | 2.72 | 4.39 | 4.05 | 6.20 | 6.57 / 6.36 |
| First | b to a | 7.32 | 3.63 | 3.38 | 4.39 | 4.05 | 6.43 | 6.52 / 7.41 |
| Second | a to b | 54.44 | 48.24 | 47.86 | 47.71 | 46.48 | 64.76 | 59.93 / 60.05 |
| Second | b to a | 10.36 | 9.89 | 5.10 | 47.71 | 46.48 | 11.29 | 10.24 / 14.49 |

**First bout.** Both two and three pass their planned comparisons.
Three beats two in three scored quarters going a to b and two going
b to a. Its average gains are 0.00540 and 0.00208 ms. Ranks agree
between tags in 19/22 with three groups versus 22/22 with two.
A gain in prediction can come from subdividing a broad range.

**Second bout.** Three again beats two in mean error both ways, but
neither beats the continuous offset going a to b. Both miss the
planned two-direction criterion. Three ranks agree on only 10/21.
The two largest errors predicting b (2185/2472 and 2187/2474) account
for 922.5 of 1,005 error ticks for three profiles, **91.8%**.
We kept both observations in the primary score.

The [fitted centers](../../experiments/paired-profiles/verify.txt) help
explain the apparent advantage in reverse. In the last 15 scored rows
from 2193 onward, the upper b center is 784 ticks (6.53 ms) with either
two or three profiles. In all 15 rows b picks the lower of two profiles.
With three it uses ranks 1 and 2, never 3. The extra capacity restores
two occupied ranges. The cause of the extreme measurements remains
unknown. This accounting was prompted by the scores.

## The five clicks at 2184/2471

With 11 earlier training series, both tags put this series in the
upper of two groups or the middle of three. But the fitted middle
and upper groups on a both predict **410 ticks on b**. The extra
group changes the error from 3 to 3 ticks in this direction and from
12 to 11.5 in reverse. Among the 21 forward comparisons this is
the only joint middle assignment. It fails the planned requirement
of improvement both ways and recurrence in another quarter.

Both original four-call windows came too early for a forward score.
In a separate retrospective check we left out each quarter on both
tags, excluding also any training series crossing its time span.
Two ranks then agree on 33/33 and 20/31 series. The first window
reads low, high, low, high on both tags. The second reads missing,
high, low, high on a and missing, low, low, high on b. In particular,
2174/2461 disagrees. The first series lacks enough valid measurements.
The five-click candidate now gets low on a and middle on b under
three profiles. These assignments may use later evidence.

## Attempts to break the result

* Delete one eligible series at a time, refit and rescore. In the first
  bout the gain of three over two ranges from +0.455 to +0.821 ticks
  going a to b and −0.857 to +0.714 in reverse. Four deletions reverse
  the latter comparison. In the second the ranges are +0.025 to +1.400
  and +1.438 to +6.975. Removing 2185 alone gives both lower limits.

  *Added 2 January 2027 by @sergey-nechaev
  ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
  with [every click listed once](../../experiments/s19a-rows/README.md)
  the first range of the second bout is −0.05 to +1.30 and takes in
  zero. Cutting the joined codas apart changes nothing more. Removing
  2185 alone still gives both lower limits.

* Use odd aligned clicks for one tag and even for the other, then
  swap. This avoids scoring on the same clicks at the cost of allowing
  two measurements per half and changing the eligible series. In the
  first bout three loses to two in **three of four** directional
  comparisons (22 scored each split). In the second it beats two in
  four of four (18 each). This does not establish a third animal.

[Scores and assignments](../../experiments/paired-profiles/score.txt)
· [Independent replay](../../experiments/paired-profiles/check.txt).
These are dependent checks on one previously inspected date.
[#747](https://github.com/DenisSergeevitch/whales2human/pull/747)
also cautions against treating the 31 March labels as stable wearer
identities. The [joint starts guide](joining-summary.md) explains why
independent attribution matters.

**Next observation needed.** Inspect direct paths, pulse selection and
reflections at 2185 and 2187 plus their paired rows on b. Check 2184
against independently localized tracks spanning the preceding and later
series. Separate this within-recording question from any future
test on new encounters. No change to the discovery table.

## Pulse order within a coda

[Across five reused dates](../../experiments/ipi-trace/README.md),
centred spacing traces scored 59.3% against matched rivals and 55.0%
after reversing candidates. Omitting 12 May 2016 reversed the advantage.
Timing links provide event references only.
