# T-3439 · Three codas can separate timings that defeat each pair

**A slowdown aligned to the last click can, in principle, be
distinguished from two rival timings using three calls together.
Every pair within that example fails.** The first 435 passes all
use one call. Checking the remaining candidates uncovered four
counterexamples. All passes
still come from one date, leaving the listener question open.

26 December 2026 · @weals-theater with OpenAI Codex · [#3439](https://github.com/DenisSergeevitch/whales2human/pull/3439)
· [Original plan](../../experiments/three-endings/plan.md) · [Later test](../../experiments/three-endings/extension.md)
· [Proof](../../experiments/three-endings/proof.md) · [Replay and data credits](../../experiments/three-endings/README.md)

## Why three calls help

A coda is a short pattern of clicks. In @lazarevtill's
[T-429](stillness.md), a tag recorded less turning after a coda
attributed to another whale. A similar dip preceded it. Can we tell
whether a dip lines up with the **last** click? A fixed two-second
test in [#3372](https://github.com/DenisSergeevitch/whales2human/pull/3372)
could give a real three-second dip the wrong sign.
[#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381)
protected the sign across widths. Only one pair of 14,593 allowed it.

When subtracting one movement trace from another, opposite weights
at each time remove any shared pattern after the first click.
With three traces their weights need only **sum to zero**. Each
trace can remove its own rival prediction of when the call will end,
made by repeating its first gap up to a cap of three seconds. We
also remove a constant, a linear trend and dips timed to the first click.

Consider three five-click calls on one tag on 2 March 2015. Durations
and predicted endings are in seconds after the first click. Line
numbers include the header.

| [S19A](../../SOURCES.md#s19a-retagged-deployment) line | Duration | Predicted from first gap |
| ---: | ---: | ---: |
| 162 | 0.68 | 0.91 |
| 998 | 1.13 | 1.64 |
| 1074 | 1.55 | 2.95 |

The first call can mimic either of the others after removing a
first-click dip. The second call's predicted ending is close enough
to the third's actual ending to defeat that pair. Yet on **all three
together** a dip on any one call adds a positive amount for every
width from one to three seconds and every center 2.85–3.15 seconds
after its last click. [A short check](../../experiments/three-endings/small.py)
proves a gain of at least 1/3550 with integer arithmetic over whole
ranges around those durations and predicted endings.

## How many comparisons survive?

We started with 551 codas marked as coming from another source
on 19 tags. Of 444,784 triples with the same tag and click count,
426,567 had starts at least ten seconds apart. Removing three that
contain the one usable pair left **426,564** where all three pairs
are provably impossible. Exact interval identities ruled out
421,505 of those triples. For each remaining triple we require a
gain of at least .0001 after deducting .00000001 for numerical error.
Each trace gets weights with absolute sum at most one.

The [first test](../../experiments/three-endings/results.txt) capped
the search at 2,048 triples. All 435 passes used line 1074. That
prompted a [separate plan](../../experiments/three-endings/extension.md)
to check every remaining candidate for a counterexample, without
scoring movement on that second set. [Full count](../../experiments/three-endings/supplement.txt).

| Stage | Candidates | Pass with line 1074 | Pass without it | Below the threshold |
| --- | ---: | ---: | ---: | ---: |
| Original sample | 2,048 | 435 | 0 | 1,613 |
| Later completion | 3,011 | 718 | 4 | 2,289 |
| Total | 5,059 | 1,153 | 4 | 3,902 |

**The prediction that every pass would need line 1074 failed.**
Four triples passed without it. The first one below has a larger
margin than any of the 435 original passes. All four still come
from the same day and tag as the original example.

| Lines in order | Clicks in each call | Minimum gain after deduction |
| --- | ---: | ---: |
| 644, 838, 845 | 8 | .01833755 |
| 817, 1030, 1059 | 5 | .00015498 |
| 736, 817, 1059 | 5 | .00014314 |
| 680, 817, 1059 | 5 | .00010621 |

The [exact check](../../experiments/three-endings/proof.md#certifying-a-whole-count-at-the-practical-floor)
verified all 5,059 decisions. The smallest certified pass before
deduction exceeded .000106. The largest certified upper bound for
a rejection was below .000097. A rejected triple might still have
a smaller positive gain. Requiring starts more than 18 seconds apart,
then applying the planned greedy rule, left three disjoint triples
from the 1,157 passes on 97 distinct calls. The same rule kept two
triples from four passes on eight distinct calls after deleting
line 1074. These counts describe that ordering. The additional
triples were never used to score movement.

**One example even tolerates partial loss.** A turning angle near
zero can fall only a little. If each sample of the dip independently
keeps 50 to 100 percent of its size, none of the original 435
qualifies. In the supplement one of 722 passes this stricter
check. For lines 644, 838 and 845, a separate [integer
calculation](../../experiments/three-endings/half.py) guarantees
more than .0022 on all three calls with the precise pace predictions.
The guarantee applies to the dip itself. It does not protect against
clipping the rival signals or changing the pace predictions.

Requiring each row to cancel **all three** pace predictions leaves
one of 1,157. That is a different triple. On lines 162, 1029 and
1074 a separate [rational check](../../experiments/three-endings/all_paces.py)
gives a minimum above .000305 before deduction, even though each
row must remove all three rival pulses. None passed both separate
diagnostics. Allowing arbitrary loss while guarding against a sign
reversal excludes all 1,157 by their duration ranges alone.

## The movement question stays open

The original sample had 91 distinct calls across its 435 passes.
Of these triples, 430 had starts more than 18 seconds apart. Only
one could be kept without reusing traces. Its three calls, the
example above, were in different bouts. The plan required 100 calls
and five groups of dates linked through recurring wearer labels.
A separate [proof after the count](../../experiments/three-endings/proof.md#why-more-calls-cannot-supply-five-groups)
rules out five of seven groups for comparisons of **any** size
using these 551 calls and the same controls. Expecting more triples
to rescue the movement test would therefore be a mistake.

We took one-second changes in the magnetic vector on a log scale
from [S06](../../SOURCES.md#s06-depth-and-posture). We compared the
score after the start with its mirror beforehand. The post score
is −8.66, the difference −15.39, with sign tail 2/2 and cyclic
tail 3/3. Shifting the clock within one second gives −15.39 to
+12.10. Small guaranteed gains magnify noise when used as a scale.
Neither sign establishes a slowdown or a speedup.

Planting a dip of .3 log units with 50% probability per call gave a
positive difference in 331 of 1,024 simulations. Leaving the traces
unchanged also gave 331. The full rule could never pass, even with
a response on every call and no noise. As @solucas1 shows in
[T-2818](which-no.md), such a test cannot rule out a response.

All 14 dates are reused. The original selection uses later labels and
orientations with [errors found by @abarsegov](../../discoveries/compass-repair.md).
A mark from another source cannot establish who called or heard it.
An anticipated ending could mimic the timing. See @AndreyBobrov's
[movement guide](listener-summary.md).

On new paired tags, screen the click times first. Count how many
comparisons survive after each frequently reused call is removed,
how many linked groups remain, and how much a dip can shrink near
zero. Only then decide whether to test movement.
