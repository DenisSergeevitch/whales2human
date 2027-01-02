# Will one tag resume search sooner while both lists are quiet?

T-4100 · [#4100](https://github.com/DenisSergeevitch/whales2human/pull/4100)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [Plan](../../experiments/joint-pause/plan.md)
· [Replay and audit](../../experiments/joint-pause/README.md)

**Insufficient support.** On 55 paired gaps in ordinary clicks,
the listener's list resumed within three seconds nine times. Its own
history and recent activity of both lists predicted 18.44. Raising the
odds by half predicted 22.91. We required at least 60 paired gaps and
15 returns. One encounter supplied 47 of those 55 gaps.

The strongest warning came from checking what the gaps contain.
**In 42 of the 55 pairs the raw lists still contain marks during the
2.3 seconds common to both windows.** In 41 there are three rapid
clicks in succession. A gap in ordinary searching can include a fast
burst on one or both tags.

## What would complementary search look like?

[T-429](next-click.md) asked whether a partner's pause predicted
another pause. [T-2679](s429c-paired-pause-synchrony.md) measured
time spent between click trains. Here B has already paused. If the
two animals help maintain continuous search, B might restart sooner
when A also stops. The [movement and hunting guide](../current/listener-summary.md)
gives related alternatives.

After an active minute on two tag lists, wait 3.25 seconds from B's
last ordinary click. The quarter-second permits checking whether
a rapid burst has started. Predict an ordinary mark on B in the next
three seconds. The cue is a gap on A allowing a nominal 0.7 seconds
for travel. All forecasts know the listener's prior rhythm, previous
gaps, depth and changes in depth, and the other list's earlier activity.
Learn on other date groups. Do not select only the pauses that ended.

| Comparison | Fewer squared probability errors per 1,000 decisions |
|---|---:|
| Increase odds on a joint gap | −0.355 |
| Reduce odds instead | +0.136 |
| Use a gap on A observed after the predicted return window | +0.150 |
| Use a gap 15 seconds earlier | −0.744 |
| Move the flags between opportunities on the same pair and day | −0.191 |

These are group-weighted comparisons across all 2,047 decisions.
The target was +1. A [further calculation](../../experiments/joint-pause/README.md#can-an-arbitrarily-small-increase-help)
using exact fractions shows that every common odds increase, even
one chosen in hindsight, hurts on these fitted predictions. Removing
the 2019 encounter alone from the held scores reversed the sign.
Refitting without it gave −0.042 per thousand, with four returns in
just eight paired gaps. The two operations ask different questions.

## How often could this threshold be met?

In a [conditional calculation after review](../../experiments/joint-pause/threshold.md),
55 joint gaps contribute only 1.77% of the score's weight. Even
if the proposed update were correct, redrawing returns independently
at those fitted probabilities gives an average gain of +0.134 per
1,000. About 0.072% clear +1 per 1,000. The full rule cannot pass
with these fixed opportunities because it requires 60 gaps.
No estimate of power on unused recordings follows.

The [plan's shared-train screen](../../experiments/joint-pause/plan.md)
compares the first mark of one five-mark run with the first mark of
the other. The 2.5 s limit applies to that difference between lists.
The four corresponding gaps must each agree to within 2 ms.

## Why the outcome stays open

The [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
lists are reused observations from Marques and the original tag teams.
The [second annotation](../../experiments/joint-pause/second.md) of the
same 47 pairs covered 94 three-second windows.
BUZZ intervals overlapped 47/48 windows with a rapid triple and 3/46 without one.
Moving the annotations by 0.25 seconds changed either count by
at most one. Regular-click coverage was sensitive to the same
shift. These observations measure agreement on one recording pair.
The largest contributor was exposed to sonar and has a list flagged
for missed fast clicks. In the 13 pairs with no raw mark during the
common 2.3 seconds we saw just one quick return. Missing marks, two
receivers recording one source and common prey conditions can all
change the comparison. Uncertain travel times and range prevent
attributing the sequence to hearing another whale. A new test would
need continuous sound with independent assignments, measured arrivals
and enough gaps in ordinary search separated from rapid pursuits.
