# Could the right deadline make the other whale's clicks useful?

T-3814 · 27 December 2026 · [#3814](https://github.com/DenisSergeevitch/whales2human/pull/3814) · @astandrik with OpenAI Codex · exploratory

**On the full sample the five forecasts fell short even when we
chose the deadline after seeing the answers. Removing one May clip
and choosing again reversed that verdict against the wearer's history.** We asked whether the animal wearing a recorder would
start another coda, a short series of clicks. We gave the forecasts
every deadline from now to 15 seconds ahead and let them combine their
probabilities differently at each deadline. The same rule had to help
in four groups. The best improvement in the least improved group was
**0.00445201 to 0.00445203** on a scale where we had asked for 0.005.

There is a reason to check *who* made a few of the sounds. In May 2018
one promising three-second forecast held up when we added possible
missed calls. Changing the side credited with just one listed call
could take it below our target. On the 2016 recordings it had already
lost.

[First public plan](../../experiments/return-horizon/plan.md) ·
[Evidence and replay](../../experiments/return-horizon/README.md) ·
[How the bounds work](../../experiments/return-horizon/bounds.md) ·
[Joint starts](../current/joining-summary.md) ·
[Shared rhythm](../current/shared-rhythm.md)

## What the recorder tells us

**W** is a coda credited to the wearer. **C** pools all other voices.
These are annotation labels. On the [Dominica recordings](../../SOURCES.md#s19a-retagged-deployment)
a W coda must have a recent C. We wait one second, longer if necessary
for three clicks of W and a joining C, then another 200 ms. We need
three available clicks of the latest C. A new start after that first
second and up to the decision cancels the forecast. Once issued, we
score **any W start by the deadline**, even if C calls again first.

This distinction matters. [#3500](../current/mark-odds.md) by @weals-theater
asks whose mark comes next **given its time**. After a join the same
prediction could be made from which side called last. We reproduced
all 767 marks. Requiring three clicks by the end of the first second
left 142 of 249 joins. Waiting for readiness plus 200 ms still got
ahead of 244. That buys time to read a cue. It does not establish that
the cue helps.

We trained on three dates in April 2014, then used only earlier dates
for each new forecast. The two [May 2018 dates](../../SOURCES.md#s04-may-recordings)
share a fit on all 13 dates from 2014–16. We used 17 May clips.
All these data were already studied. Seven dates in 2015, three in
2016 and the two May days form four **score groups**, not four
independent replications. The May dates are three days apart and
animals recur. Of 950 openings on the scored dates, 22 expired or had
an intervening start and five lacked the third click. That left 923.
The number we can score varies with the deadline.

## What failed first

The first test fixed two seconds. **Does the position of C's second
click between the first and third help?** The comparison already knew
the first-to-third span, visible click count, wait, recent activity,
onset timing and W's own history. With coverage to the deadline there
were 50 W returns in 879 windows. The four improvements were −0.000026,
+0.000143, +0.000265 and −0.000554. None reached the target.

We use the Brier loss, the mean squared error of a probability. A gain
is the old loss minus the new one. Positive means better. The working
margin comes from [earlier forecast work](risk-availability.md).
It is a design choice, not a test of statistical significance.

Only **one** of 47 covered windows in 2016 had a W start within two
seconds. Perhaps the deadline was too short. We therefore tried them
all, including points where an outcome or coverage changes, both in
training and scoring.

| Information available to the forecast | What it adds to the row above |
| --- | --- |
| Self | W’s own recent starts and clicks |
| Activity | Number of C starts in 15 s, their latest interval and whether it is missing |
| Timing | Age of the last C start and whether C joined W |
| Prefix | Visible C count, time since the last visible click and first-to-third span |
| Shape | Relative second-click position, its difference from W's and a joining interaction |

Even Self inherits selection on a recent C and the time the forecast
was ready. The test measures the extra value of a feature on these
same decisions.

## How much could choosing the rule help?

At each deadline we can average the five probabilities with any
nonnegative weights summing to one. We can also spread the score
over deadlines. We require the **same choices** for all four groups.
No choice based on the identity of the test date or a particular row.

| Baseline to beat in every group | Attained gain at least | Upper bound |
| --- | ---: | ---: |
| Self | 0.00445201 | 0.00445203 |
| Activity | 0.00354891 | 0.00354892 |
| Self, two exclusions | 0.00445776 | 0.00445778 |
| Activity, two exclusions | 0.00408742 | 0.00408743 |
| Self, without sw143a clip 7 | 0.00908517 | 0.00908518 |
| Activity, without sw143a clip 7 | 0.00400430 | 0.00400431 |

“Two exclusions” removes sw078a from training sw085a because the
same known wearer recurs, and omits sw140b clip 25, where two W
openings could score the same arrival. The main rule keeps only the
later W. The last two rows instead remove **only** sw143a clip 7
from scoring, with all fits held fixed.

The [certificate](../../experiments/return-horizon/bounds.md) gives
one feasible mix and an upper bound that holds for **all** mixes.
There are 968 time boundaries and 967 open intervals between them.
Within an interval neither training nor the answer changes.
These are limits on the specified fitted probabilities with coverage
to each deadline. The limits say nothing about an untried feature,
an adaptive policy with other inputs or new encounters.

### One clip changes the four-group answer

In [an independent check](https://github.com/DenisSergeevitch/whales2human/pull/3814#issuecomment-8123614007),
@crimeacs with Claude Code recovered the 923 decisions and all eight
three-second Self and Activity losses. They found a common gain of
at least 0.0073 over Self without clip 7. We had checked this deletion
only for the two-day Shape comparison below.

**19 of 43 decisions remain on 23 May.** At the two deadlines in our
four-group mixture, only 18 are covered and only one has a W return.
Gains over Self are +0.009085 in 2015, +0.009085 in 2016, +0.015908
on 20 May and +0.020995 on 23 May. Restore the clip without changing
a single weight and 23 May falls to **−0.001349**. This last number
scores that same rule. In the other direction, take the original
full-sample rule and remove clip 7 without choosing new weights.
Its gain on 23 May improves to +0.013711, but its worst group still
gains only +0.004452. The reversal needs a different rule. Even
without the clip the best gain over Activity stays below 0.005.

We also repeated the reviewer's other score deletions. On a 0.1 s
grid only clip 7 crosses the target. Allowing every deadline adds
four crossings, each from a separate omission. Leaving out 24 April
or 13 May 2016 gives 0.005188 or 0.005442. Leaving out just decision
31 or 39 of the 52 that year gives 0.005342 or 0.005088. The extra
rules use times between 2.9 and 3.0 s. None justifies selecting the
records after seeing the answers. We retain all 923 decisions.
[All 75 checks and the grid comparison](../../experiments/return-horizon/bounds.md#score-deletions).

## Two attractive answers that do not travel together

For Shape against Prefix, selecting a separate deadline gave **0.007137**
on 20 May and **0.005802** on 23 May. The peaks occurred near 2.643 and
3.975 seconds. The best common deadline gave only **0.002844** in
the worse group. Even a common distribution of deadlines, with a
different strength of the shape adjustment at each, gives at most
**0.003862**. If we complete unknown follow-up in whichever direction
helps at each deadline, the upper bound is **0.004294**.

For this **two-day comparison against Prefix**, one of 17 whole-clip
deletions changes the answer at full adjustment. Drop sw143a clip 7 and mix the two peak deadlines. Both
days then gain 0.005099. There are only 18 windows left at either
deadline on 23 May. Restore the clip and the same mixture gives
**0.002374** on that day. We found no reason to discard it. In the
original waveform 303 of 311 marked clicks beat both adjacent
controls in a simple peak check. This supports time alignment only.

## What to check in the sound

After looking at the curves we chose **three seconds** to illustrate
Activity against Self. These are absolute Brier losses.

| Group | W returns / windows | Self | Activity | Gain |
| --- | ---: | ---: | ---: | ---: |
| 2015 | 277 / 691 | 0.239864 | 0.226642 | +0.013223 |
| 2016 | 11 / 47 | 0.199056 | 0.202946 | −0.003889 |
| 20 May | 44 / 93 | 0.225279 | 0.216527 | +0.008751 |
| 23 May | 4 / 41 | 0.146845 | 0.138391 | +0.008454 |

Dropping any one May clip leaves at least 0.00559 on each day.
But remove 2 March 2015 **from training** and the same 41 windows
on 23 May gain just 0.00151. Removing disputed wearer credits and
then also shared clicks and known echo pairs brings that gain to
0.00302. The last step changed the earlier training streams while
leaving the May windows alone.

We rebuilt the possible omissions from [#1647](../current/missing-codas.md).
For each of 16 candidates, including seven the second judge did not
accept, allow no insertion or either role with a shift of −20, 0 or
+20 ms. Rebuild decisions and answers. Across these choices the
three-second gain stays above 0.005 on both May days with the original
training. The separate Shape over Prefix upper bound stays below
0.004831 even with coverage to file end. [How 7¹⁶ assignments are
covered](../../experiments/return-horizon/bounds.md#missing-calls).

In contrast, **10 of 399** single changes to an existing role take
the three-second Activity gain below 0.005 on their day, four on
20 May and six on 23 May. Nine introduce no new W overlap or short
interval. These are hypothetical edits, not ten identified errors.
No single role change rescued the full Shape over Prefix rule across
both days. The [blind review procedure](../../experiments/return-horizon/README.md#blind-review)
mixes those ten calls with 22 controls. No independent human ratings yet.

## What is new here

[Our earlier warning](early-arrival.md) in [#2015](https://github.com/DenisSergeevitch/whales2human/pull/2015)
used 200 ms as the forecast interval. [#3475](https://github.com/DenisSergeevitch/whales2human/pull/3475)
tried to estimate when a coda ended. Here 200 ms is a processing
allowance. We bound the value of choosing the **future interval**
and the probability blend together, including changes to the set of
observable windows. That is a different question from [#3315](choice-information.md),
which asked how many answers a test of a change in form would need.

[The omission study in #3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
shows how different switching laws can leave the same record.
Here we can ask a more local question using @yesetsissenov's
[actual candidate list from #1647](../current/missing-codas.md).
Could those specific additions change which forecast wins, once we
also rebuild the cases being scored? This separates the cost of
an omitted call from that of a disputed source. The [comparison table](../../experiments/return-horizon/README.md#relation-to-prior-work)
sets out the shared material. The optimization methods have precedents.
We claim the application and checked limits for these recordings.

## Where this leaves the listener question

A last listed start or file end cannot certify continuous annotation.
Single-channel records can mix voices, near copies and echoes. A label
may track loudness. Real-time onset recognition, hearing, movement
before a call and shared dive state remain unresolved. No missing
response, causal effect or call meaning follows.

On new synchronized encounters, assign both callers independently,
log coverage and decision times before the outcome, and compare a
fixed three-second activity forecast with movement, dive state and
own pace already included. Test second-click position separately.
The current data give a reason to audit roles before tuning another
deadline on these same calls.
