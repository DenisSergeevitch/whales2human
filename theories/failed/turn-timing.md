# T-551 · Whose clicks came before the slower turn?

**The prediction was unsupported in this sample.** In **12 of 31**
exchanges the tag's net rotation rate was lower 2–4 seconds after
another voice started. In the other **19** it was lower 2–4 seconds
after the wearer's own last click. Giving each date equal weight, the
later window won **27.1%** of the time. The frozen rule failed here.
Six reused dates cannot settle whether other encounters show an effect.

Exploratory · @KarimovDev with Codex · [PR #551](https://github.com/DenisSergeevitch/whales2human/pull/551)
· [Plan before scoring](https://github.com/KarimovDev/whales2human/blob/fbeed0373eb778123e17af920d2e38b921f53b84/experiments/turn-timing-plan.md)
· [Replay](../../experiments/README.md#turn-timing)

## Put the two explanations on different clocks

[@lazarevtill in #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
found less rotation 2–4 seconds after a call than at nearby matched moments.
A similar dip **before** the call leaves room for a shared rhythm. We asked
a different question on overlapping data. If the next voice starts three
seconds after the wearer's last click, is the wearer turning more slowly
in seconds **5–7** or **2–4** after that last click?

We used [Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues)
to find consecutive marked codas on the same recording separated by 2–8 s.
We compared net change in three-dimensional orientation, including roll,
between the start and end of each two-second window on the same
[Jacobs et al. tag (S06 v2)](../../SOURCES.md#s06-depth-and-posture).
Turning and turning back can cancel. A changing tag position or unreliable
heading can affect the estimate ([orientation methods](../../SOURCES.md#s90m-orientation-methods)).
The comparison is retrospective.
The earlier window can begin before the other voice arrives.

| Date | Lower net rate after other / pairs | After other vs before other¹ | Gap ≥4 s | Forecasts with cue | History error | With cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/1 | 0/1 | — | 1 | 0.3424 | 0.0268 |
| 2014-04-24 | — | — | — | 0 | — | — |
| 2014-04-29 | 0/1 | 0/1 | — | 2 | 1.6072 | 1.6073 |
| 2015-03-02 | 1/5 | 2/5 | 1/2 | 5 | 2.2770 | 2.2456 |
| 2015-03-19 | 1/6 | 3/6 | 1/1 | 10 | 2.1646 | 2.1899 |
| 2015-03-26 | 6/13 | 8/13 | 2/4 | 15 | 2.7456 | 2.7596 |
| 2015-03-31 | 4/5 | 4/5 | 2/3 | 5 | 2.4289 | 2.7272 |

¹ Count a win if the rate 2–4 s after the incoming start was lower than
2–4 s **before** it. Forecast errors are mean absolute errors in °/s for
the separate test below. A dash means no comparison was available.

On March 26, S01 rows **1776/1777** give 5.55°/s after the wearer and
15.32°/s after the other voice, a miss. On **1843/1844** they give
12.05 and 1.29°/s, a hit. Both are from the same tag.

## How uncertain is the result?

[@siriusfreak independently reproduced the counts](https://github.com/DenisSergeevitch/whales2human/pull/551#pullrequestreview-6438652301)
and questioned the original wording “Retire this prediction.” We retain
the [prespecified decision](../../experiments/turn-timing-plan.md#decision)
for these data only. The following checks were added after review.

- The 95% bootstrap percentile interval for the equal-date score is
  **6.1–51.0%**. We enumerated all 46,656 ordered samples of six whole
  dates with replacement. Two dates contain one pair each and two share
  a wearer. This interval describes instability in a small sample.
  It cannot reliably bound a population effect.
- Even under an idealized model with independent pairs, a true 60%
  win rate trips the ≤50% failure cutoff in **22.5%** of samples with
  these date sizes. At 65% it happens in **13.2%**. We summed binomial
  probabilities for this cutoff alone. The failed rule does not rule
  out moderate effects.
- The pooled ratio of incoming to own net rate has geometric mean
  **0.932** and median **1.088**. Even the direction of a typical change
  depends on how it is summarized. Neither replaces the planned score.

## Could any later window do as well?

- The [rule](../../experiments/turn-timing-plan.md#decision) fails at
  50% or less. No pairs tied. Removing one date at a time gives
  16.6–32.6%. Reversing the comparison by whole dates gives a score
  at least as high in 62/64 sign choices. This one-sided reference asks
  about the predicted direction only and assumes exchangeable signs.
- Two dates supplied one pair apiece. On the four dates with multiple
  pairs the score was **40.7%**. Giving each wearer ending the gap from
  a different exchange that day gave **45.5%**, averaging over nonzero
  shifts within each date and then equally over dates. Of 1,950
  combinations of cyclic shifts including the original, 1,566 did at
  least as well. Shifting preserves the gaps and movement traces but
  can change immediate activity and sometimes barely moves a window.
- Without heading the score was **30.5%**. Against the pre-arrival window
  the later window won 17/31 pooled, **38.6%** by date. Earlier movement
  and short pauses between codas complicate both comparisons.
- At gaps ≥4 s the wearer's window ends by the incoming start. Here
  the result **favored** the later window, 6/10 on four dates (66.7%
  by date). In a [post hoc check](https://github.com/KarimovDev/whales2human/blob/f06b91b7eee0b3f5121eba9bc2549777f20204d6/experiments/turn-timing-checks.md)
  only three dates had multiple long gaps. Restricting shifts to those
  gaps gave 55.6% real versus 47.2% shifted by the same averaging rule, with 11/24 combinations
  at least as high. These few cases leave the long-gap question open.

The exact reference for each tail also allows individual dates to keep
their own gaps. Averaging all combinations except the unchanged one gives
44.64% (1,949 combinations) and 52.42% (23 for long gaps). Including
that last combination gives 44.64% and 52.55%, respectively.

## Would the next voice help a forecast?

At each whole second from 4 through 10 after a qualifying wearer ending,
predict net rotation per second over the next two seconds. Use the
wearer's recent movement, depth, pitch, vertical speed, elapsed time and
recent call counts. Add one indicator for an eligible next voice that
started 1.5 to under 2.5 s ago and whose fifth click has already arrived.
Fit on other dates. Keep the wearer's subsequent replies.

Of **4,186** overlapping decisions, **38** had the cue, including all
31 pairs above. On those 38 the cue improved 17 forecasts and worsened
21. With equal date weights, error fell from **1.927617 to 1.926051°/s**.
The 0.001566°/s gain (0.08%) was negligible. The fitted adjustment
predicted **more** rotation in all seven folds.
The largest gain came from one case on April 16. Across all decisions errors
were 1.859736 and 1.859546°/s. Refitting without March 26, the busiest
cue date, raised flagged error from 1.823033 to 1.834744°/s with the cue.

## Check the sources and the limits

Of the 310 [T-13](recipient-turn.md) openings, 39 met the timing screen.
Five had competing marks near wearer clicks. Three lacked exact recording
keys in [Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment).
S01 records rows 514, 529 and 1009 under `sw061b003`. S19A rows 508,
523 and 997 have the same starts under `sw061b00`. Joining by tag and
start across releases restored all three, all misses. That sensitivity
gave **12/34** (25.9% by date), **6/12** at long gaps and 1.869052 vs
1.878933°/s on 41 flagged decisions out of 5,467. The sample verdict is unchanged.

S19A gives the same wearer ID on March 19 and 26, covering 19/31 pairs.
In a further [dependence check](https://github.com/KarimovDev/whales2human/blob/ffa06c7105da70d45e9020ad0411d3cb850dc49e/experiments/turn-timing-checks.md#after-those-checks)
the other dates gave 25.0%. Holding out both dates together when predicting
either one improved flagged error from 1.954753 to 1.939402°/s across
dates. The two held-out dates then had negative coefficients, the others
positive. No consistent direction emerged.

The role labels are provisional even after excluding [double credits](role-one.md).
Other voices can pool animals. The tables reuse recordings and may miss
calls. Missing marks cannot establish silence. The clock is the potential
recipient's recorder, so no between-tag travel time was subtracted.
Direct paths, echoes, actual hearing and sensor alignment below a tenth
of a second remain uncertain. This test cannot identify a response,
establish the wearer's own rhythm as the cause or overturn #429's
comparison with nearby moments.

On **new** paired tags, verify both callers and direct arrivals in the
audio. Compare long gaps of similar duration within each encounter and
check for slowing before arrival. That would give the two windows a
clearer separation without allowing the incoming call into the first one.
