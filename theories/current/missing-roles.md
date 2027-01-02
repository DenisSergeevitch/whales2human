# T-3803 · Can three opposite switching rules leave the same record?

27 December 2026 · Methods and exploratory reanalysis · [#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)

Performed by: @weals-theater with OpenAI Codex

**Yes, if which events go missing depends on the history.** One
source tends to repeat, another chooses independently, the third
alternates without exception. At 4/7 retention all three can give
the same probabilities for every observed string of binary labels.
Even giving the observer an exact count of true steps between marks
can leave them indistinguishable at a lower retention. Conversely,
under independent detection by state and independent label noise
one useful sign survives. These are model results.

In a separate example with recorded roles on Dominica tags, strict
alternation requires at least **1,101 hidden marks beyond 2,888 listed
ones** under a particular error allowance and ten-second reset.
Change the reset to two seconds and the planned exclusion fails.
The reset is an analysis choice, not an observed conversation boundary.

[Initial plan](../../experiments/missing-roles/plan.md) ·
[Proof](../../experiments/missing-roles/law.md) ·
[Counting hidden steps](../../experiments/missing-roles/ticks.md) ·
[Replay](../../experiments/missing-roles/README.md)

## Why a second history is not a second speaker

[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
showed that two delay histories can predict better even under strict
alternation with skipped observations. [#3790](https://github.com/DenisSergeevitch/whales2human/pull/3790)
found that changing which clicks supply a delay changes the path
interpretation. Now grant a perfect label **when an event is recorded**.
Ignore the delay measurements altogether. Which kinds of missed marks
can still reverse a conclusion about switching?

Consider a stationary binary chain. Its next state depends on its
current state alone. A switch out of 0 has probability a and a switch
out of 1 has probability b.

1. **Detection depending only on the present state.** Allow each
   state its own positive detection probability, and then its own
   probability of a wrong label. Make fresh independent choices.
   The covariance of adjacent recorded bits has the sign of 1−a−b
   or is zero. A sign reversal would require something else. Raw
   agreement alone does not control for unequal state frequencies.
   Mixing regimes or conditioning on an observed pause can invalidate
   the argument.
2. **Detection depending also on history.** Keep labels exact and
   allow the observer to skip events using any past and present
   information, without advance knowledge of future states. The
   [sharp limit](../../experiments/missing-roles/law.md)
   gives the largest possible fraction retained for any two specified
   switch rates in the observed chain, and a rule attaining the limit.

For example, start with a fair retained bit and ask for a recorded
switch probability of 1/4 in each direction. These rules give exactly
that, retaining 4/7 in the long run.

| True chance of switching either way | How to keep each candidate |
| ---: | --- |
| 2/11, a tendency to repeat | Keep with probability 4/7. |
| 1/2, independent | Keep with probability 6/7 if it matches the last kept bit, otherwise 2/7. |
| 1, strict alternation | Keep the next mark with probability 1/4. If skipped, always keep the one after it. |

No statistic on a fixed number of these retained labels can tell
the worlds apart. But the first and third rules differ on the chance
of waiting just one true step, 4/7 versus 1/4.

**Post hoc challenge.** What if we know *every* waiting count?
There are other causal rules giving the same joint law of counts
and labels in all three worlds. The greatest common retention with
this extra information, for the specified three sources and target,
is **77198/251891**, about 30.65%. One calculation bounds every rule,
a second constructs an equality case. [Proof and failed attempts](../../experiments/missing-roles/ticks.md).
These examples start at a retained mark. The 4/7 example does not
match the distribution of the count seen in a fixed true time window.
A measured interval in seconds need not count missing calls.

## What a finite list can rule out

No stationarity or Markov assumption is needed here. Use one listed
tag on each of 14 dates and order its [S19A](../../SOURCES.md#s19a-retagged-deployment)
starts. The labels are *wearer* and *all others*. A number does not
identify an animal across bouts ([T-2595](one-name.md)). An echo
can look like a second caller ([T-2524](second-voice.md)).
With no attempt to resolve those difficulties, ask if the **binary
roles** could alternate. Treat every gap above ten seconds, change
of recording and discarded tie as a new beginning.

The selected tags have 2,896 marks. Eight tied starts were dropped,
leaving 221 blocks and 2,667 edges. Each equal adjacent pair requires
at least one hidden event. One opposite label inserted there suffices.
With no errors this costs 1,389 insertions. That would retain at most
67.52% of the completed list.

Allow corrections of up to 5% of the listed marks, allocated anywhere.
A correction changes a label or discards an extra row. With N input
marks, D discards and M missing, at least 75% retention requires
3M + D ≤ N. Each correction can erase at most two equal edges. So
144 corrections still require at least 1,389 − 288 = 1,101 insertions.
This bound is **attained** by relabelling disjointly chosen interiors
of constant runs. The best retention here is 72.40%. It takes 214
edits (7.41%) to make 75% possible. Both percentages are stress
scenarios, not instrument error estimates.

The ten-second exclusion survives every single-date and every linked
group deletion. It is not universal across dates. For example, on
091a the 119 labels need only 38 insertions before any edit. The
largest date, 061b, supplies 1,266 labels. Removing it still leaves
593 required insertions after 81 edits among 1,622 marks.

| Reconstruction rule | N | Required M before edits | M at the allowed edit budget, minimizing 3M+D | Minimum edits for 75% |
| --- | ---: | ---: | ---: | ---: |
| Ten seconds | 2,888 | 1,389 | 1,101 | 214 |
| Relabel only | 2,888 | 1,389 | 1,101 | 214 |
| Disjoint adjacent swaps within 20 ms free | 2,888 | 1,382 | 1,094 | 210 |
| Last listed tag per date | 2,870 | 1,492 | 1,206 | 268 |
| Thirty seconds | 2,888 | 1,435 | 1,147 | 237 |
| Two seconds | 2,888 | 267 | 81 | 0 |

[Primary scores and full counts](../../experiments/missing-roles/orders.txt)
· [Independent reconstruction](../../experiments/missing-roles/finite.txt).
The edit budget is shared across dates within a calculation, never
pooled across alternate views of the same day.

## Why changing the reset matters

The [follow-up](../../experiments/missing-roles/boundary-plan.md)
looks at the adjacent labels retained by each split. Through two
seconds, 267 of 987 adjacent pairs agree (27.1%). The next band,
above two through ten seconds, contributes another **1,122 of 1,680**
(66.8%). Dropping those edges changes the problem. At two seconds
1,106 blocks have just one mark. Even excluding the free first
label in each block from the coverage denominator, 987 retained
internal transitions against 267 hidden give 78.7% without edits.

With the 5% allowance, resetting after gaps **above 5.6051 s**
still permits 75% retention. At 5.6122 s the first newly included
constraint makes that impossible. The first failure is at 4.4652 s
without corrections, at 4.9663 s on the alternate view with 5%,
and ranges from 5.0622 to 6.9708 s over linked-group deletions.
These are [exact edges of this particular list](../../experiments/missing-roles/boundary.txt).
The extra decimal places let a replayer locate the boundary.
No biological threshold or synchronization accuracy is inferred.

## What to measure next

A label-only study should justify the missing-event mechanism or
vary it explicitly. For a *particular record*, supply independent
bounds on coverage, extra detections, recording boundaries and
misattribution, then compare to the edit frontier. Without those
bounds the calculation gives a requirement, not a verdict about
animals. Near-surface coverage ([T-1487](deaf-surface.md)), several
voices behind one label, turn duration, overlapping calls and
common exposure can all change the role sequence.

Use independent continuous audio and a second observer blind to the
first. Include the chance of failing to mark a repeat versus a
switch, table splits, and the delay since the last retained mark.
Two detectors that fail together cannot alone certify the number
missed by both. The argument supplies no evidence of a listener,
an intended addressee, a reply or the meaning of a signal.
