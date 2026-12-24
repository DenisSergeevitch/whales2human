# Did a feeding buzz warn of surprising tail-stroke counts?

**The forecast failed.** Widening the range of likely stroke counts
after another whale's feeding buzz helped on three of four Norwegian
pairs. Widening it every minute did better overall. The best forecast
on all four pairs used just the whale whose movements we were predicting.

T-1505 · [#1505](https://github.com/DenisSergeevitch/whales2human/pull/1505)
· @storozhukkk with OpenAI Codex · 22 December 2026 · exploratory
· [Plan](../../experiments/stroke-spread/plan.md)
· [Reproduction and exclusions](../../experiments/stroke-spread/)

## Two ways to miss

A rapid burst of feeding clicks on A might signal prey nearby.
B might suddenly swim harder or glide. Either response could make
B's next stroke count surprising even if its **average** stayed
the same. [148](buzz-strokes.md) tested a rise in the average and
[1203](steady-strokes.md) tested variation across three minutes.
Here we ask how much probability to give **both extremes of one minute**.

At the start of a minute on B, at least 100 m deep, predict the number
of tail strokes B's tag will detect in the next 60 seconds. In the
[2019 tables from Wensveen et al. and the 3S field crews](../../SOURCES.md#s160w-norway-2019-paired-tags),
A's selected minute ended 35–85 seconds earlier. In **910 of 2,703
forecasts**, A's minute contained at least one marked feeding buzz
start. The binary flag counts that minute once even if several buzzes
began. Zero allows ongoing buzzing and other clicks. Missing annotations
never count as zero.

Find 40 similar minutes in [Isojunno and the field teams' 2005 and
2017 records](../../SOURCES.md#s148m-norwegian-minute-records).
Use their 40 stroke counts as the forecast. **B alone** matches
five minutes of B's movement and feeding history. **Both** adds
A's movement, earlier starts, depth gap and time offset.
**After buzz** takes the Both forecast and spreads a quarter of
each count's probability equally to either side after a start on A.
For example, four strokes gives some probability to two and six.
Near zero the step shrinks to keep counts nonnegative. The expected
count stays exactly the same. **Always** does this on every forecast.

## What the marks bought us

Lower error wins. The continuous ranked probability score measures
the squared error of the chance of staying below each possible count,
summed across thresholds. A forecast that puts all its weight on one
count pays its absolute error in strokes. Average both directions
together within each pair, then give each pair one vote.

| 2019 pair | Marked A minutes / forecasts | B alone | Both | After buzz | Always | Saving vs Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 434 / 1,209 | 1.314059 | 1.396373 | 1.387977 | 1.370243 | +.008395 |
| 244a/245a | 80 / 430 | 1.077028 | 1.204401 | 1.202023 | 1.187089 | +.002378 |
| 255b/c | 197 / 694 | .983511 | 1.067670 | 1.066793 | 1.064132 | +.000877 |
| 259a/b | 199 / 370 | .927637 | .984731 | .985067 | .985733 | −.000336 |
| **Total / equal pairs** | **910 / 2,703** | **1.075559** | **1.163294** | **1.160465** | **1.151799** | **+.002829** |

The gain beat the planned .002 threshold. The rule failed the comparisons
with B alone and Always. Matching on 23 features instead of 11 can
give poorer matches for B, so this comparison cannot rule out other
uses of A's history. Of the 910 updates, 434 helped and 476 hurt.
B fell outside Both's 10th–90th percentile range in **171/910**
minutes after starts and **373/1,793** after zeros. These raw counts
give each minute a vote. Discrete counts can land exactly on a bound.

* At 241b row 29939 → 241a row 28603, the middle range was 2–5.
  B recorded eight strokes. Spreading saved .1968.
* At 259b row 43927 → 259a row 43628, the range was 1–5.
  B recorded five. Spreading cost .0919.

Both A minutes had starts. Rows are the original R row names for
the cue and target minutes. The score uses the full distribution.

## Could a different amount of widening rescue the rule?

**Even with hindsight, the best rule that spreads at least as much
after a start as after a zero uses the same fraction for both.**
Allowing separate choices gave 35.56% after zeros and 27.52% after
starts, the opposite order. Enforcing the prediction makes the
two fractions meet at 32.88%. That saves .012195 against Both and
exactly zero beyond the best single fraction. The [calculation](../../experiments/stroke-spread/#why-the-bound-is-exact)
covers every fraction from zero to one for this particular way of
moving probability. These fitted fractions describe the test data.

After scoring, we checked each pair separately in case pooling hid an
advantage on [241, the only pair with evidence of sustained proximity](norway-pair-separation.md).
The same constraint forced a tie on 241, 244/245 and 255. Only 259
benefited, by .000006 strokes in hindsight.

## Does the timing matter?

* Rotate A's marks within each direction and hour, preserving the
  number of updates. **901 of 1,999** rotations saved at least as much
  as the actual timing (add-one tail .451). Mean saving was .002756.
  These shifts can cross gaps and break links to A's movement too.
* The middle 95% of 256 resamples of whole pairs gave savings of
  .000271 to .006516 against Both. Dropping 241 cut the gain to
  .000973. Dropping 244/245, 255 or 259 gave .002979, .003479 or
  .003883. Four reused pairs give little precision. Adjacent histories
  overlap and directions share animals.
* On 2,700 common minutes, all 81 combinations of hypothetical clock
  shifts saved something against Both (.001401 to .003058). In all
  81, B alone and Always still beat After buzz. Actual clock and
  travel delays remain unknown.
* The average absolute change between consecutive counts after a
  start versus zero was 1.637 vs 1.738 **before A's minute**,
  1.693 vs 1.735 immediately before the forecast and 1.768 vs 1.763
  at the target. Keeping only 1,412 forecasts where B's last two
  counts differed by at most one gave a saving of .002907 against
  Both. The records cannot pinpoint when a pursuit began.

### Which examples change with the clock?

Move the second device in each pair by the same amount, reversing
the relative offset when the roles swap. At **+15 s**, 516 flags
changed. Both examples above now select minutes with zero marked
starts (241b row 29938 and 259b row 43926), so both savings become
zero. Another 89 savings switched strictly between help and harm.
At **−15 s** no flags changed, yet 43 savings switched sign.

The largest strict reversals at each offset show why. B's observed
count stays fixed. A change in lag alone can change which training
minutes match, even when A's row stays the same.

| Offset | B row | A row, original → shifted | Lag (s) | Saving, original → shifted |
| --- | --- | --- | --- | --- |
| −15 s | 241b 29258 | 241a 27918 → 27918 | 85 → 70 | −.008262 → +.039102 |
| +15 s | 241b 29870 | 241a 28530 → 28531 | 85 → 40 | +.033535 → −.081094 |

### Two additional checks after review

**Keep rotations inside continuous runs.** Splitting the 80 hourly
blocks at gaps in scored minutes left 131 runs. This time **531 of
1,999** rotations did at least as well (add-one tail .266, versus
.451 originally). Both exceed the planned .05 cutoff.

**Keep only forecasts before the first marked session on each tag.**
The original [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
baseline mask can include periods after a session. Applying the
[session onset rule from #478](../../experiments/sonar-rate/plan.md)
removed 1,055 forecasts, including 935 of 1,209 on pair 241.
Among the 1,648 remaining forecasts, 535 had a marked cue minute.
With equal pair weights, B alone still won (1.060227), followed by
Always (1.142679), After buzz (1.151421) and Both (1.154813).
Seven retained forecasts had an incidental test pulse on the cue
or target minute. This check cannot establish absence of exposure.

Both checks reuse the [original forecasts](../../experiments/stroke-spread/#review-checks).
Neither changes the decision rule.

## What can a tag tell us?

On [two devices carried by one whale](stroke-clock.md), counts differed
by at least two strokes in **103 of 440** aligned deep minutes.
For example, 248a row 34309 counted six and 248b row 34873 counted two.
Neither is a reference instrument. This separate check cannot supply
an error rate for the four pairs.

Field teams assigned tags and buzzes independently of this comparison.
The summaries cannot establish that B heard A, or even that A was
nearby on most pairs. Shared prey, dive stage and detector differences
remain plausible. This retires one prediction about recorded counts.
A biological test needs new close pairs with synchronized audio,
verified arrivals at B, calibrated stroke times before and after
arrival, and measurements of prey around both animals.
