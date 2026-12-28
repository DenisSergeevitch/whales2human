# Does the opening gain require choosing the waits in hindsight?

27 December 2026 · PR [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040) · @rocketmandrey with OpenAI Codex · exploratory audit
of [T-737](../../theories/current/wearer-join.md) · [Plan](plan.md)
at `ede8f9502` · [Replay output](output.txt) · [Checks](verification.txt)

**After a gap in clicks credited to other whales, their first new click
helped predict a marked start by the tag-wearer role.** That gain
survived opening a wait at every wearer click, without first deciding
whether it ended a coda, whether a matching call occurred on another
tag, or whether the activity cluster continued. We still assume each
listed click's role is already known. Two distinct animals and a
reaction to sound remain unverified.

## How we removed the choice

The [previous audit](../join-end-audit/README.md) hid later clicks of
the other role, called A. But a B wait still had to begin at the last
click of a complete coda credited to the wearer. Its eligibility could
depend on later marks on either of two tags.

Now every B click starts a wait. At elapsed time e it competes if
no more B clicks have been listed strictly before that instant.
A continuation ends the wait and starts another. A marked coda start
ends the wait with an event. We count up to 60 seconds, even across
gaps in the annotations. For each event we rank that wait among all
waits on the same tag that reached that elapsed time. This comparison
conditions on knowing there was a return somewhere in the set.
It gives no absolute probability of a reply.

Neither cue nor history uses the exported coda boundaries once the
clicks are recovered. A restart means a click after more than a second
without a listed click of that role, or the first one on that tag,
following [#3159](../../theories/current/click-restart.md). Both forecasts
know elapsed time, recent B restarts, earlier A restarts and provisional
A endings. At each time, the additional bit says whether A restarted
in the previous second. Ignore a click exactly at the forecast time.
Only the outcome needs B's marked coda boundary. Which clicks the
annotators included and their role labels can still use hindsight.

## A stronger gain with more competitors

All gains are changes in mean natural log probability for the observed
return over the same panel's own history and activity baseline. Each
recording date was scored by models fitted on all others. The earlier
audit used different features. Here both panels use the same rule.

| Panel | Returns | A restart | Any A click | A restart 10 s earlier |
| --- | ---: | ---: | ---: | ---: |
| T-737 waits | 959 | +0.06450 | +0.04499 | −0.00142 |
| Every B click | 1,308 | **+0.08126** | +0.06032 | −0.00082 |
| Every B click, without 2 March 2015 | 922 | +0.06980 | +0.04461 | −0.00199 |
| First tag with B labels per date | 1,041 | +0.09002 | +0.06917 | −0.00066 |
| Remove A rows sharing clicks with B | 1,308 | +0.04398 | +0.02930 | −0.00081 |

The primary test passed. On 1,308 marked returns the score went from
−3.98869 to −3.90743. A restarted before 317, compared with 136.04
under equal weights within each set. Keeping the expanded comparison
but looking only at the original 959 events gives +0.08815. The 349
additional events give +0.06230. Adding rivals can make the event easier
to distinguish from a typical rival even while absolute scores drop.

**Failures.** The restart cue gained on 434 events and lost on 874,
including a loss of 0.69226 nats on sw115b line 3463 (header 1), where
there were two choices and no recent A restart at the actual event.
Twelve of 14 dates gained. Equal-date gain was +0.08436, with losses
of 0.08028 and 0.03547 on 24 and 29 April 2014. April 29 went from
two original returns to 102, with only six recent A restarts.
[All dates and cases](output.txt) can be inspected with the replay below.

**Accounting.** The same 3,933 S19A rows included 157 unassigned on
sw133b. From 8,104 distinct B and 13,259 distinct A click times on 22
labeled tag views, 1,423 B starts included 22 without a prior B click
and 93 beyond 60 seconds. The 6,681 B continuations supplied no event.
At the original events the 100,565 comparison entries expanded to
113,384. Across all events 974 of 128,542 entries extended beyond the
last listed mark on the tag. Such alternatives may have no monitored
follow-up. Missing annotations, notably near the surface, cannot
establish silence. The clock is an intentionally permissive test.

## Can selection alone reverse a fixed score?

Freeze the fits from the expanded sets. On the original events alone,
**even the least favorable subset of additional competitors** in every
comparison leaves +0.03787 nats per return (+0.00623 without March 2).
The first attempt to extend the bound to the additional events gave
a different answer.

| Allowed selection | Minimum gain | Without March 2 |
| --- | ---: | ---: |
| All events, any added competitors | −0.03476 | −0.08458 |
| Any subset of extra events and added competitors | −0.06492 | −0.13436 |
| All events, each scored wait competes until its own event | +0.05451 | +0.04032 |
| Restore extra events by tag, each scored wait competes | +0.02910 | −0.00066 |
| Same, one censor time per unscored wait, lower bound | **+0.03211** | **+0.00362** |

The last three rows are **post hoc**, planned at `6fb12f0ed` and
`7e44a1d5c`. The first two allow a wait to be absent at three seconds
even if it later scores at four seconds. The third row removes this
freedom for scored waits. The fourth lets each tag contribute either
its original events or all its events, keeping the original comparisons.
The negative value without March 2 restores sw078c, sw106b and both
sw119 tags. It still allows an unscored wait to disappear at three
seconds and reappear at four.

The last row requires any unscored wait to leave just once. We bounded
the cost of deviating from each comparison's individually optimal
choices and minimized that cost for each wait over possible censor
times. The [derivation](plan.md#can-the-same-wait-disappear-and-then-return-post-hoc-27-december)
gives a conservative guarantee. Feasible choices at those cutoffs give
+0.03698 and +0.01118 respectively. The exact minima lie between these
and the lower bounds. All these numbers concern the stated selection
families and weights. They give no guarantee for refitting after
arbitrarily changing the sample, or for freely selecting individual
additional events while also requiring time consistency.

## Limits and replay

Removing 154 A rows with any click within 1 ms of a B click almost halved
the gain. This uses later marks, may remove real coincidences and misses
other possible copies. The single-tag screen leaves 24 April 2014 without
a scored event. The shifted cue overlaps an older count in the baseline.
Shared activity, missed clicks, echoes, pressure, motion and anticipation
remain unresolved. No source clocks, direct arrivals, tag attachment or
role assignments were independently established. For the next [joining
test](../../theories/current/joining-summary.md#next-test), use new
continuous synchronized recordings, independently assigned sources and
actual report times. Record prior motion and match recent activity
before testing the frozen gap cue.

Dominica Sperm Whale Project fieldwork. Reuse Assayag, Gero, Paradise
and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
(2026, aab40e2), and Sharma et al. with Project CETI's
[S01](../../SOURCES.md#s01-dominica-dialogues) (2024, 7228c8e) for
date keys. All dates spent, shared views, potentially repeated animals.
Dataset terms unclear, link only. Follow the [pinned two-file setup](../join-end-audit/README.md#replay)
with external directory `D` and run from the project root.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I experiments/join-eligibility/run.py "$D"
python3 -I experiments/join-eligibility/check.py "$D"
```

The [scorer](score.py) and [censor calculation](censor.py) produce
the [results](output.txt). Append `--cases` to the first command for
the two expanded per-return tables. The [checker](check.py) independently
read timestamps, rebuilt both expanded panels and checked every entry
after deleting later marks and inserting marks at the deadline. The
original T-737 membership was shared. A second solver agreed on
individual log probabilities within 2 × 10⁻⁹. Ratio iteration checked
the alternative sets, bisection checked the combinations across tags,
and direct evaluation of each cutoff checked the penalties. See
[verification](verification.txt). Python 3.12.16, NumPy 2.5.5,
SciPy 1.17.1. No manual scoring.
