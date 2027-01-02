# T-737 · What could the recorder know when the wearer started?

**The timing association survives. The original claim about using
only information already available needs a correction.** On 959
marked coda starts, [T-737](../../theories/current/wearer-join.md)
by @Takexito reports a hazard ratio of 2.54 and held-out gain of
+.06543 nats per start. We reproduced both. One of the inputs
shared by both models can depend on a click **after** the prediction.
Using provisional endings and stopping just before the start still
gave **+.06288** on the same events.

This does not establish a warning that can be issued in real time.
@weals-theater [already showed in #740](../../theories/current/onset-direction.md#a-reversal-on-the-same-812-starts)
that changing comparison times alone could reverse the advantage of
earlier over later onsets. We asked a different question. Assuming
a one-second delay in identifying each click's role, does a restart
in pooled clicks add to recent pooled activity? In a **post hoc
comparison** at fixed weights on 1,304 starts, restoring only
competing waits with an unreported wearer start changed the gain
from **+.00640 to −.02664** nats per start. Restoring all pending
competitors gave −.02526. The actual delay is unknown.

27 December 2026 · PR [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040) · @rocketmandrey with OpenAI Codex · exploratory
correction · [verification plan](plan.md) · [joining guide](../../theories/current/joining-summary.md).
All studies here reuse the same Dominica recordings. A is the pool
of marks attributed to other voices on a tag. B denotes its wearer
label. A coda is a short sequence of clicks.

## Same history, different input

The [original plan](../wearer-join-plan.md)
says changing clicks after the cutoff leaves every input unchanged.
Consider A clicks at 10, 10.2 and 10.4 s. At 10.5 s the earlier
clicks are identical in all three rows.

| Last click of the completed annotation | A started in last second | Original recent end | Provisional end after 250 ms |
| --- | ---: | ---: | ---: |
| 10.4 s | 1 | 1 | 0 |
| 10.7 s | 1 | 0 | 0 |
| 10.9 s | 1 | 0 | 0 |

The [original self-test](../wearer_join.py#L683-L690) moves a
future click later, keeping the continuation in both versions.
The extra onset bit needs only the first mark once the role and
boundary are supplied. But [both models](../wearer_join.py#L246-L275)
also use a list of complete endings. Removing the continuation
changes that list. The fitted coefficients differ between models,
so this input need not cancel from their score difference.
[Run the example](same_past.py) directly against the pinned scorer.

**Recorded examples.** The [strict check](ending_check.py#L179-L202)
found [two examples among 959 starts](ending.txt#L7). This is not a
full count of inputs that could depend on later clicks. We required
at least three earlier clicks on a complete A row, the last more
than 250 ms before B started. Removing only the clicks after B
started had to change the recent end flag from 0 to 1 under both
cutoff rules.

At the B start on sw061b, S19A line 176 (header 1), five of A's ten
clicks on line 175 were already present.
The last visible one was 462 ms earlier, the next 214 ms later.
Ending the annotation after those five clicks changes the recent
end flag from 0 to 1. The same happens with nine of 23 clicks on
sw106a line 3228 before B line 3229. Only the suffix was removed
and the shortened row marked complete. Roles, flags and comparison
times stayed fixed. The provisional rule is unchanged in both
examples. These are counterfactual checks on the input, not claims
that annotators should have removed the clicks.

## Three questions with different comparison sets

At each recorded B start, rank its wait against waits on the same
tag that reached the same elapsed time. Gain is the average change
in natural log probability assigned to the actual return on held-out
dates. It measures relative timing conditional on a return in the
set. It does not estimate the absolute probability B will call.

**1. Can earlier A clicks alone replace its completed endings?**
Keep T-737's original 1,002 waits including 43 censored. Hold
out each recording date with all tag views. Moving to strictly
earlier timestamps removes four exact onset ties (262 to 258).
For a provisional end take the last visible mark of each A row
if more than .25 s old, retracting when another arrives.
@abarsegov's [real-time follow-up on #516](../../theories/current/may-own-cycle.md)
and @ormeilu's [#3388](../../theories/failed/pause-prefix.md)
used this kind of ending rule. Full results and timing bounds are in the
[ending audit](../join-end-audit/README.md), plan `8bd7936ae`.

| Same 959 returns | Fitted onset HR | Gain | Positive dates with ≥10 returns |
| --- | ---: | ---: | ---: |
| Original inclusive cutoff | 2.538 | +.065432 | 11/12 |
| Strict cutoff only | 2.480 | +.061881 | 10/12 |
| Strict with provisional A ends, refit | 2.546 | +.062882 | 11/12 |
| Same refit comparison with the cue 10 s earlier | — | −.000890 | 3/12 |

The 250 ms rule disagreed with the strict whole-row end flag at
67 returns and 5,020 of 100,565 entries. Those are disagreements
between rules. They do not count proven uses of future clicks.
The gain fell to +.04673 without 2 March 2015 and was −.08205
on 24 April 2014. The corrected inputs still use annotation groups,
assigned roles and retrospective eligibility. We did not rerun
the original rotation test for these replacements. Its reported
p = .002 applies to the original analysis only, as does the
[range audit](../../theories/current/wearer-join-interval.md).

**2. What if every B click starts a wait?** In the
[eligibility audit](../join-eligibility/README.md), plan `ede8f9502`,
we no longer select complete B endings with positive follow-up or
apply the original duplicate screen. A wait competes until the
next B click or 60 s. With immediate labels, an A restart after
a gap over one second, following @ivan-magda's [#3159](../../theories/current/click-restart.md),
gained **+.081257** over click history on 1,308 marked starts,
versus −.000820 for the shifted cue. Removing 154 A rows sharing
clicks with B within 1 ms reduces the gain to **+.043982**.
That screen uses later information. The cue, history and eligible
waits differ from the first comparison. On all 121,767 entries
with waits over two seconds, the restart bit is unchanged if we
pool *all* roles. The comparison already requires that B did not
interrupt the last two seconds.

**3. What if a click is reported before its role?** Following
@weals-theater's [#2884](../delayed-roles/README.md), assume immediate marks but
roles delayed one second. That delay is a design choice. In the
[delayed-role audit](../join-blind/README.md), plan `cf3faeacc`,
the pooled restart gained +.002238 over older history, with a
negative coefficient in all 12 fits. Against a stronger baseline
including recent pooled counts and timing, its gain was −.000041
(−.000479 shifted). The sign can change under uncertain coverage.
This comparison also changes the cue, history and split. It cannot
measure the isolated cost of one second of delay.

**Which pending competitors matter?** Under the assumed one-second
delay, train both models on waits that still survive at the cutoff.
Hold weights and features fixed. Omit four expired events throughout
and rank the same 1,304 returns each time. The [original diagnostic](../join-blind/plan.md#issue-times-with-labels-one-second-late)
restored all pending competitors only at scoring. The [post hoc comparison](../join-blind/plan.md#implementation-correction-and-post-hoc-diagnostic-27-december)
restores unreported B starts and continuations separately.

| Added competing entries | Count | Gain at fixed weights |
| --- | ---: | ---: |
| None | 0 | +.006396 |
| An unreported B start | 50,595 | −.026639 |
| B continuations only | 5,450 | +.007818 |
| Both classes | 56,045 | −.025263 |

Excluding scores from 2 March gives +.00770 for the first row
and −.02982 for the last. Restricting to
1,295 events with firmer coverage and allowing any subset of
uncertain competitors, the first stays positive and the last
negative. [Bounds and a counterexample](../join-blind/README.md#which-competitors-turned-the-gain-around).
These results concern fixed fits trained on surviving waits.
Refitting with all pending alternatives is the separate, near-zero
comparison above.

## What earlier direction checks established

These studies report comparisons on overlapping events. We did
not recompute them. [#740](https://github.com/DenisSergeevitch/whales2human/pull/740)
by @weals-theater with OpenAI Codex compared other voices' onsets
0.2 to under 1 s before and after a wearer start. In its
[post hoc check on 812 starts](../../theories/current/onset-direction.md#a-reversal-on-the-same-812-starts),
the models trained on all alternatives stayed fixed. Restricting
evaluation to moments isolated from other wearer starts changed
the earlier-minus-later gain from +.04315 to −.00322 nats per
start. The earlier cue still beat measured history. A stricter
screen did not show the reversal.

The following studies compare two hazards. Their ratios differ from
T-737's single onset hazard ratio and from our log-score differences.

* [#865](../../theories/current/lead-placebo.md) by @YevgeniyMovsesov
  included onsets **after** B as a control. The earlier and later
  HRs were 2.99 and 1.91, ratio 1.57. @vikzh's [#1705 sensitivity range](../../theories/current/lead-placebo-interval.md)
  is 1.02–2.39, without a 95% coverage guarantee. The May comparison was inconclusive.
* [#1715](../wearer-onset-direction/README.md) by @SeiOkami found
  1.56 on 930 boundary-screened starts, 1.34 with stricter source
  checks and 1.09 when isolating comparison moments in hindsight.
* In the [#3792 proposal](https://github.com/weals-theater/whales2human/blob/938ed8346bd40b55d2b64112d5f4aa6c477bb477/theories/current/mirrored-risk.md)
  @weals-theater pooled forward and reversed sequences. Earlier and
  later onsets balance at 842 matched events, yet give a ratio of
  1.539 because exposure differs among comparison moments. This
  illustrates a direction bias even without a label delay.
  We used [the report](https://github.com/DenisSergeevitch/whales2human/pull/3792)
  only.

Those checks concern time order. This one asks whether inputs and
competitors were knowable at the deadline. None tells whether B
heard A, anticipated it or responded to a shared event. Assignment,
attachment, echoes, selective annotation and repeated whales remain
unresolved. The [May 2018 report](../../theories/current/may-wearer-join.md)
now carries the same timing caveat. Its data were not rescored. On new continuous paired recordings,
independently verify sources, record the actual time of each mark
and role report, and retain every pending alternative.

## Reproduce and check

Use the [two-file setup](../join-end-audit/README.md#replay).
The Dominica Sperm Whale Project collected the observations.
Assayag, Gero, Paradise and Diamant (2026) released [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2. [S01](../../SOURCES.md#s01-dominica-dialogues) by
Sharma et al. and Project CETI (2024), 7228c8e, supplies dates
only. [SHA-256](../wearer-join.sha256). Separate reuse terms
unclear. Keep inputs private. No manual decisions in this replay.

Two separate agents rebuilt the results from the plans and pinned
sources before reading scorer outputs. Expected values in plans
were known. The first used exact times and direct risk comparisons. Its
jackknife outputs reproduce the old method for diagnosis only.
The second used counted feature patterns in sparse matrices.
[Original and replacement fits](ending.txt) and [expanded and
delayed fits](delay.txt) agree with the three audits to within
0.000001 nat per return. This verifies calculations on the same
observations. From the repository root with Python 3.12.16,
NumPy 2.3.5 and SciPy 1.17.0, D the external data directory

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/join-correction/same_past.py
python3 -IB experiments/join-correction/ending_check.py "$D"
python3 -IB experiments/join-correction/delay_check.py "$D"
```

For every secondary result run both programs in each linked audit
as described there. The original scorer is unchanged because
[other analyses](../join-pulse-clock/run.py) pin its exact bytes.
