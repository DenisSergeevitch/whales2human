# The recent restart mattered less once the wearer's label arrived late

27 December 2026 · PR [#4040](https://github.com/DenisSergeevitch/whales2human/pull/4040) · @rocketmandrey with OpenAI Codex · exploratory
audit of [T-737](../../theories/current/wearer-join.md) and the
[all-click follow-up](../join-eligibility/README.md).
[Plan](plan.md) at cf3faeacc · [Scores](output.txt) · [Checks](verification.txt)

**With a one-second assumed delay in role labels, the pooled
restart did not improve the model with recent click activity.** On 1,308 marked
returns, recent click counts and timing scored −4.323577 nats per
return. Adding a restart after a one-second gap gave −4.323618.
The planned positive warning failed. The difference was small enough
to reverse under changes in assumed annotation coverage.

A stronger result concerns the comparison itself. With exactly the
same 1,304 returns and model weights, the gain changed from **+0.00640
to −0.02526** simply by putting back competitors whose wearer had
already clicked but whose latest label was still pending. That
reversal also holds on the 1,295 events with firmer coverage
for every subset of the uncertain competitors described below.

## Why a test without recent voice labels can still use them

A is the combined stream of other-role clicks, B the wearer label.
At the time of each marked B start, rank that wait against all waits
on the same tag of the same elapsed duration since a B click. A larger
held-out log probability for the actual return scores better. There
is no absolute probability of calling. The earlier forecast knew
that **no B click had yet interrupted any eligible wait**.

Look for a click in the last second that followed a gap of more than
a second or was the first listed click. If a wait is over two seconds
old, both the recent window and the entire gap check lie inside it.
Every listed click in that span already has to be an A click. The
cue is mathematically identical if we ignore the roles and pool the
clicks. In shorter waits we can also reconstruct the cue exactly
if we retain A through the B anchor and pool everything afterwards.

| Elapsed since B | Returns | Entries including competitors | Cue disagreements, returns / entries |
| --- | ---: | ---: | ---: |
| At most 1 s | 4 | 1,034 | 2 / 76 |
| Over 1 through 2 s | 27 | 5,741 | 2 / 207 |
| Over 2 s | 1,277 | 121,767 | 0 / 0 |

With immediate labels for all earlier clicks, the original gain of
+0.081257 nats over history reproduced. Pooling only the restart
cue gave +0.079058. The four differing returns all lost their cues.
That close agreement says very little about identifying two sources
in time. [#2884](../../theories/failed/marked-grid.md#one-second-without-voice-labels)
showed a related issue with recent openings on a 200 ms grid.
[#3159](../../theories/current/click-restart.md) pooled only the
other roles.

## Keep the forecasts we would issue

Suppose a recorder reports every listed click immediately but the
roles arrive one second late. We start the clock from the latest B
click strictly older than a second. At each elapsed time up to 60 s
we keep every such wait, including any with a B click in that last
second. These waits have expired in hindsight. The forecast cannot
know that yet.

Only the first pooled click of the last second can follow a gap
longer than a second. To guess the other-role cue, suppose all those
recent clicks are A. The guess Q is then correct on every surviving
wait. The pooled rule P adds one restriction to Q. The first recent
click must also come more than a second after the last known B click.
This follows because the last pooled click before that window is
the later of the last known A and B clicks. We checked the identity
on every entry. P and Q differed at 5,000 entries and four returns.

We used earlier restart counts and provisional A endings. Following
[#2170](../../theories/current/opening-credit.md), we added pooled
activity using five 200 ms bins, presence and the ages of the first
and last recent clicks. This is the comparator K. P is the pooled
restart bit. D is the same bit ten seconds earlier. Each live fit
left out a date group. March 31 and April 1 stayed together, as did
May 12 and 13. See the [plan](plan.md) for every window, the prior
14-date replay, scoring and failed versions.

| Delayed labels | Returns | K | Gain adding P | Gain adding D |
| --- | ---: | ---: | ---: | ---: |
| All | 1,308 | −4.323577 | −0.000041 | −0.000479 |
| Remove 2 March 2015 and refit | 922 | −3.787522 | −0.001085 | −0.001520 |
| First B tag per date | 1,041 | −4.594000 | −0.000529 | −0.000573 |

P improved 594 forecasts and worsened 714. Its fitted effect was
negative in 11 of 12 folds. Equal-group gain was −0.000332 and
omitting one group of scores at a time gave −0.000398 to +0.000261.
For example P cost 0.16067 nats on sw091a line 2699 where a recent
restart was present. It gained 0.17319 on sw061b line 747 without
a restart. Against history alone P gained +0.002238 with a negative
coefficient in **every** fold. Treating all recent clicks as A while
keeping earlier labels for the gap check lost 0.000040 against K.
Supplying both models the true expiry bit restored +0.005875, an
advantage that requires hindsight here. The immediate and delayed
comparisons differ in their baseline, cue, folds and competitors.
Their difference cannot isolate the effect of a label delay.

**Correction.** The first sensitivity used the first tag with an
event and got −0.000510 on 1,065 events. The plan requires the first
tag with a B click. On 24 April 2014 that is sw114a, with no event,
so the corrected row drops sw114b's 24 events. The other panels are
unchanged.

## Which competitors turned the gain around?

Of 188,894 delayed entries, 60,360 had already expired. P was present
in 41,314 of those expired entries and in none of the four expired
event entries. Competitors recur across sets. They do not represent
60,360 independent occasions.

Remove the four expired events and all expired competitors. Train
K and K+P on these 1,304 surviving returns. Freeze those fits. Then
add back competitors in each set. The split by presence of a hidden
B start and the partial coverage bounds are **post hoc**, planned at
2aeb652d8 and e5cff2898.

| Expired alternatives added | Entries added | Gain on 1,304 | Range on 1,295 with uncertain alternatives optional |
| --- | ---: | ---: | ---: |
| None | 0 | +0.00640 | +0.00311 to +0.00871 |
| One or more B starts | 50,595 | −0.02664 | −0.03094 to −0.02530 |
| B continuations only | 5,450 | +0.00782 | +0.00453 to +0.01018 |
| Both | 56,045 | −0.02526 | −0.02957 to −0.02388 |

Among reversals after trimming uncertain entries and with at least
one flagged start among the new rivals, the largest loss came at
sw119a line 3588 (header 1).
A rival's wearer had already started at line 3574, **51.492 ms**
before its comparison time. This rival had a positive pooled restart
bit, not necessarily due to that particular start. Restoring the
whole class of rivals with hidden starts changed this event's
gain from +0.09529 to −0.13282.

For the 1,277 surviving events after two seconds every restored rival
already had a B start. Gain changed from +0.00740 to −0.02649.
Dropping March 2 scores on all common events gave +0.00770 to
−0.02982. Refitting on the full delayed panel gave −0.000087 on
common events and +0.01467 on the other four. The fixed-weight
reversal concerns a rule trained after excluding expired entries.
It does not bound the advantage of a refitted detector.

## Coverage and limits

Split each tag's pooled marks at gaps over 30 s. Flag comparisons
past the last mark of the anchor's segment as uncertain. This is
a sensitivity check using later information. On the remaining events
bound the gain by allowing any subset of uncertain competitors,
even separately for each event. The [ratio argument](plan.md#score-and-stress-tests)
only bounds this type of omission with scores fixed. On the main
delayed fits 1,299 events remain. Dropping all uncertain competitors
gives +0.000089, and the possible range is −0.000384 to +0.000404.
Without March 2 the whole range is negative, −0.001567 to −0.000443.

The pinned file has 3,933 rows, including 157 unlabeled on sw133b.
The 22 labeled views give 13,259 A times and 8,104 B times, with five
exact ties across roles. Among 1,423 B starts each panel lacks a
prior anchor for 22 and exceeds the horizon for 93. Delayed versus
immediate comparisons include 1,033 versus 974 entries beyond the
last mark on the tag. Missing annotations can also occur inside a
segment. Silence, coverage and attachment are unverified.

We chose the one-second delay to match the cue window.
Actual recognition latency remains unknown. Selection of the clicks themselves can depend
on later audio. These prior results survive as conditional forecasts.
The records do not establish two whales, direct arrivals, hearing
or a reaction. [Paired starts](../../theories/current/reciprocal-start-order.md)
yielded no source-qualified pairs. [Stereo direction](../../theories/current/stereo-bands.md)
helped on part of one day, with 22 of 37 openings meeting the stricter
check. Shared activity, movement, echoes and duplicated marks remain
plausible. Follow the [joining guide](../../theories/current/joining-summary.md#next-test)
on new continuous recordings with independent source checks. Log
each actual report time and compare the pooled cue against a detector
of B starts alone, retaining pending forecasts.

## Reproduce

Dominica Sperm Whale Project field recordings, Assayag, Gero, Paradise
and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) (2026,
aab40e2) and Sharma and colleagues with Project CETI's
[S01](../../SOURCES.md#s01-dominica-dialogues) (2024, 7228c8e, date
keys only). Separate data terms unclear. No raw inputs distributed.
Use the [two pinned files](../join-end-audit/README.md#replay) in
external directory D, from the repository root. Python 3.12.16,
NumPy 2.5.5 and SciPy 1.17.1.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I experiments/join-blind/run.py "$D"
python3 -I experiments/join-blind/check.py "$D"
```

The [scorer](run.py) also takes `--cases` for live per-event results.
Codex wrote the plan, analysis and [second implementation](check.py).
It read both original CSVs, independently reconstructed every entry
and changed the unseen labels and future at all 188,894 delayed
entries. A second solver matched individual held-out log scores to
within 10⁻⁷. Bisection checked the sorted ratio bounds. Both scripts
use the same grouped design. These checks reuse the observations.
