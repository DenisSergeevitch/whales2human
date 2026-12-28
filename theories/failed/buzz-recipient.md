# Can we predict a particular whale's next feeding buzz?

**The update failed against the whale's own history.** Across four
pairs of tags off Norway, adding a partner's recent buzz to a forecast
that already used both whales' movements improved it. But predicting
from the recipient alone still gave lower error on three pairs. Even
giving each pair its best possible weight on the cue left the average
error higher.

Thanks to [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3917#issuecomment-8123239732)
for suggesting this [post hoc breakdown](../../experiments/buzz-recipient/training.txt).
Moving from H to C added the partner's movement, earlier buzz starts
and shared context together and increased loss by .009662 nats per
recipient on average (all four pairs worsened). Adding the latest
partner flag in F recovered .005662 (three pairs improved).

[T-1286 · #3917](https://github.com/DenisSergeevitch/whales2human/pull/3917)
· @rocketmandrey with OpenAI Codex · 27 December 2026 · exploratory
· [Plan](../../experiments/buzz-recipient/plan.md)
· [Replay](../../experiments/buzz-recipient/README.md)

## Why count minutes when both whales start?

A feeding buzz is a burst of fast clicks associated with a possible
attempt at catching prey. [Wensveen et al. and the 3S field teams](../../SOURCES.md#s160w-norway-2019-paired-tags)
assigned starts to the tag wearers. A zero means no marked start in
that minute. Buzzing could already be underway.

[The earlier test](buzz-side.md) asked which of two tags had a start
**given that exactly one did**. On the [repaired minutes](../../experiments/buzz-side/clock.md)
it beat the whale's own history by .019961 nats and shared context by
.009463 per such choice. That result stands. But reducing each whale's
odds after **its own** recent start gives identical choices and
probabilities. The [listener guide](../current/listener-summary.md)
suggests scoring absolute probabilities to separate the forecasts.

We used the same 1,121 paired windows. We predicted a new marked start
for each tag separately in a 60-second window, issuing both forecasts
35–53.8 seconds before the earlier target. We scored all 556 windows
with just one positive tag, **317 with neither and 248 with both**.

* H uses the recipient's recent starts, depth, movement and strokes.
* C adds the partner's boundary depth, one- and five-minute depth
  changes, latest and five-minute mean stroke counts, the sum of
  buzz flags from k−6 through k−3 and the flag at k−3. It also
  adds the absolute depth gap and the signed difference in boundary
  times (recipient minus partner). Here k is the target minute.
* F raises C's odds after a start in the partner's last completed
  minute and lowers them after a zero. The size depends on how
  surprising that flag was given C's inputs.
* G replaces that flag by one minus the recipient's own flag. F and G
  use the same estimate of how likely a partner start was.

Lower log loss is better. We averaged the two directions and all
minutes within each pair, then gave each pair equal weight.

| Tags | Recipient minutes | Positive minutes | H | C | F | G |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 1,006 | 452 | .583703 | .595378 | **.582058** | .592300 |
| 244a/245a | 362 | 140 | **.511275** | .522607 | .524273 | .515144 |
| 255b/c | 518 | 259 | **.408562** | .413855 | .410265 | .418270 |
| 259a/b | 356 | 201 | **.578800** | .589146 | .581743 | .593356 |
| **Equal pairs** | **2,242** | **1,052** | **.520585** | .530247 | .524585 | .529767 |

F had to save .002 nats per recipient against each alternative and beat
all three on at least three pairs. It saved .005662 against C, .005182
against G and **lost .004000 against H**. Only 241 beat all three.
There F helped 241a compared with H (.573077 vs .578520) and hurt
241b (.591040 vs .588886). Moving every listed event one second
earlier reverses even this pair's gain against H (+.001644 to
−.000392 in the same 503 windows).

At a 50% cutoff H missed 613 times,
C 637, F 642 and G 652. For example, on 244a/245a target rows
33142/33775, both latest flags were zero. Tag 245a had a start.
H gave it 12.3%, F just 3.5%. The largest loss against G came on
259a/b rows 43840/44141, again after two zeros. Tag 259b started.
G gave it 3.20%, F 2.16%.

Dropping any pair left F behind H by .001001 to .005882. The middle
95% of the 256 ordered four-pair resamples ran from −.010174 to
+.000498 for H minus F. These are sensitivity checks on four reused
encounters. The overlapping minutes cannot supply thousands of
independent trials.

[@valeriyischenko](https://github.com/DenisSergeevitch/whales2human/pull/3917#issuecomment-8122736156)
reproduced the losses and reported a training sensitivity check.
We [verified it](../../experiments/buzz-recipient/README.md#training-sensitivity) on the same recordings. After eligibility screening,
we removed both directions if either tag had `UPAS_tsince == 0`
in [S148M](../../SOURCES.md#s148m-norwegian-minute-records) anywhere
from k−6 through k. This removed the first 132 eligible windows on
199a/b. Refitting on 597 windows and keeping all 1,121 test windows
fixed left F behind H on **all four pairs** (.535688 vs .527724,
H − F = −.007963 nats per recipient from unrounded losses).

## What did the other tag add?

The two updates agree on all 551 windows with unequal cue flags.
With two zeros (323 windows), F lowers **both** logits relative to G,
costing .006940 nats per recipient across the full sample. Two ones
(247 windows) raise both, saving .012123. The same change on both
sides cancels in the side odds. Even swapping left and right outcomes
within each window leaves the **combined loss difference** between G
and F unchanged. The gain over G could come entirely from predicting
how many tags are active.

We also moved the cue among nearby minutes while holding fixed the
recipient's own latest flag, the partner's preceding flag and all
forecast inputs except the cue. Of 2,242 predictions, 1,935 could
see both flag values. F beat the average shifted loss by .004673.
Averaging shifted **probabilities** before scoring removed
.002550 of that gain, leaving .002123. Moving the right clock 15 seconds later reversed this last
difference (−.000770). These shifts can use future marks and break
histories across forecasts. They diagnose timing, with no chance
probability attached.

Pooling minutes with a partner start versus a zero, the recipient
was already more active before the cue. The earlier nonoverlapping
comparison gives 520/1,045 vs 511/1,197 (49.8% vs
42.7%). During the hidden minute it is 506/1,045 vs 540/1,197
(the staggered bins can overlap the cue). At target it is 521/1,045 vs 531/1,197 (49.9% vs 44.4%).
The earlier difference goes the other way on 255b/c (103/257 vs
152/261). Shared prey, stage of the dive and persistent activity
remain plausible.

## Could changing the weight rescue F?

[@Waland2 in T-547](../current/buzz-within.md#could-a-different-weight-save-the-rule)
already tried separate weights and a direct update on these recordings.
[@storozhukkk in T-1230](../current/buzz-history.md#let-the-forecast-learn-during-a-dive)
let the forecast adapt during a dive. Their windows differ. Here we
keep the paired cutoff and repaired minutes used for the side choice,
so we can also compare against the identical side odds from G.

[After scoring](../../experiments/buzz-recipient/weight-plan.md) we let
the answers choose any nonnegative weight on the same surprise term
added to C. The best common weight gave .523490. Even separate optima
for the four pairs averaged **.521250**, still above H's .520585.
This bound applies only to that update with those fitted baselines.

**A lead survives.** Adding the original update directly to H instead
(the parent's D) gave .515731, saving .004854 over H on average and
winning on three pairs. The savings in table order were +.012147,
−.002303, +.002174 and +.007398. Omitting each pair in turn left
+.002423 to +.007240 over H. The gain over the average shifted
probability was only .001575 and reversed without 259 (−.000518). D still uses both whales to estimate
whether the partner's flag was surprising. This post-score comparison
needs new data. It leaves open whether the partner's latest buzz
adds anything to a well calibrated forecast of the recipient's own
activity.

In an exploratory check on the same four pairs,
[@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3917#issuecomment-8123993687)
reports that updating H during the recipient's current deep run reduced
the gain from the partner cue from .004854 to .001787 nats per recipient,
and shifting the right clock by +15 s reversed the gain on 2,198 common
recipient minutes (+.001876 to −.000371).

Only [241](norway-pair-separation.md) has strong field evidence of
sustained proximity. None of these summaries establishes reception,
verified paths or successful feeding. On new close pairs measure sound
arrivals, prey and prior hunting activity, designate the recipient
beforehand and test D against an own-history forecast that adapts
during the dive. Keep the minutes when both or neither start.
