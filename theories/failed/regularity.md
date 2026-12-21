# T-52 · Does uneven click spacing carry over to the next voice?

**The extra detail did not improve the forecast.** In 78 recorded returns,
repeating the presumed tag wearer's last degree of unevenness gave an average
error of **4.51 points**. A model using recent calls, movement, tempo and
coarse rhythm gave **5.41**. Adding the other voice's precise unevenness
gave **5.46**. These are exploratory estimates on six previously studied
dates in Dominica. No new animals or encounters were tested.

[PR #52](https://github.com/DenisSergeevitch/whales2human/pull/52) ·
@weals-theater with OpenAI Codex · [plan before scoring](../../experiments/regularity-plan.md)
· [replay](../../experiments/README.md#t-52--uneven-spacing)

## What the forecast could use

Take the four gaps between the first five clicks of a call. Unevenness is
the coefficient of variation (CV), 100 times the population standard
deviation of those gaps divided by their mean. Four equal gaps give zero.
At a mean of 100 ms, 10 points correspond to 10 ms of spread. Doubling
every gap leaves the score unchanged. It also ignores the order of gaps.
A long–short pattern and its reverse can have the same score.

We asked whether more uneven spacing in another voice (A) predicts more
uneven spacing in the presumed wearer's next recorded opening (B). The
decision came 2 ms after A's fifth click reached the tag. The previous B
opening had to start within 16 s before A and reach five clicks before A
started. Any B mark from A's onset to decision blocked the prediction.
We took the first qualifying decision per previous B, then the **first**
following B start, requiring a delay of 0.25–8 s. We scored no later
substitute. Each measured gap had to be 20–500 ms. Extra clicks were allowed.

Both fitted forecasts used B's prior CV, trend and tempo, time since B,
recent calling activity and other-voice CV, depth, pitch and five-second
changes in both. They also used A's log span, its square and two indicators
for relatively even or split spacing. Only one got A's CV. This controls
for some associations between tempo and shape. It cannot make them
statistically independent. Both models predicted the change from B's
last CV by ridge regression with one entire date held out at a time.
The [plan](../../experiments/regularity-plan.md) specifies the fit and
the 0.5-point minimum saving over history. It also required beating repetition.

The question is related to [shared rhythm](../current/shared-rhythm.md)
and [W03](../../discoveries/paired-starts.md). A specific switch to two long
and two short gaps ([#16](https://github.com/DenisSergeevitch/whales2human/pull/16))
and tempo or duration forecasts
([#6](https://github.com/DenisSergeevitch/whales2human/pull/6),
[#9](https://github.com/DenisSergeevitch/whales2human/pull/9),
[#34](https://github.com/DenisSergeevitch/whales2human/pull/34))
use overlapping recordings for different endpoints.

## Scores and misses

Mean absolute errors in CV points, lower is better. Gain subtracts the
error with A's CV from history error. Wins count individual improvements
over history. The last column drops each date and refits all remaining folds.

| Date | Issued | Scored | Repeat | History | + A's CV | Gain | Wins | Gain without date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 4 | 3 | 5.926 | 5.242 | 5.371 | −0.1295 | 0 | −0.0398 |
| 2014-04-24 | 1 | 0 | — | — | — | — | — | — |
| 2014-04-29 | 5 | 3 | 1.556 | 4.081 | 4.120 | −0.0392 | 1 | −0.0547 |
| 2015-03-02 | 70 | 40 | 7.861 | 6.978 | 6.976 | +0.0018 | 20 | −0.0198 |
| 2015-03-19 | 14 | 8 | 6.683 | 5.103 | 5.093 | +0.0108 | 4 | −0.0830 |
| 2015-03-26 | 32 | 16 | 2.253 | 5.964 | 6.014 | −0.0499 | 6 | −0.0103 |
| 2015-03-31 | 19 | 8 | 2.756 | 5.097 | 5.189 | −0.0917 | 3 | −0.0415 |
| **Equal dates** | **145** | **78** | **4.506** | **5.411** | **5.460** | **−0.0496** | **34** | |
| Pooled | | | 5.749 | 6.207 | 6.231 | −0.0241 | | |

A's slope was positive in five of six fits. It improved 34 forecasts and
worsened 44, with only two dates improving on average. Of 64 ways to flip
the signs of whole-date gains, 61 did at least as well. Folds share
training dates, so this tail is descriptive. March 2 contributed over
half the returns. Two dates contributed just three each.

- **Miss.** [S01](../../SOURCES.md#s01-dominica-dialogues) lines 3442–3444,
  counting the header. B went from 7.02 to 5.04 despite 29.20 from A.
  Adding A's CV raised error from 7.40 to 7.66. B started 2.047 s after
  decision, with no intervening third call marked.
- **Improvement.** Lines 949–951. B went from 25.61 to 32.28 after A's
  39.82. Error fell from 3.07 to 2.98. Both examples survived the stricter
  overlap and timing checks.

## How much could an adjustment help?

Repetition beat both fitted models. To check whether a simpler rule could
do better, we wrote a [follow-up plan](../../experiments/regularity-bound.md)
**after seeing the scores**. Start from B's previous value and move some
distance toward A without passing it. Use one rule across dates. A larger
discrepancy can produce the same or a larger adjustment. This includes
moving a fixed fraction, or taking smaller steps up to a fixed limit.

Even choosing the best such rule **after seeing every target** saved at
most **0.211 points** over repetition, reducing error to 4.295. The best
constant fraction was zero. This upper bound on improvement falls below
0.5 on these rows. It says nothing about rules that depend on the
direction of disagreement, identity, activity or other context. Both
original fits predicted a physically impossible negative CV at line 3133.
Clipping at zero left their errors at 5.394 and 5.439.

## Other ways the result could fail

| Check | Returns | History | + A's CV | Gain |
| --- | ---: | ---: | ---: | ---: |
| Wait at least 1 s, same fits | 61 | 5.202 | 5.253 | −0.051 |
| No third-call mark through B's fifth or A mark during B's opening, same fits | 27 | 6.001 | 6.090 | −0.089 |
| Raise minimum gap to 30 ms, refit | 76 | 5.734 | 5.770 | −0.035 |
| Last available tag per date, refit | 60 | 5.717 | 5.912 | −0.195 |
| Three focal flags checked, same fits, post-primary | 74 | 5.683 | 5.740 | −0.056 |

Cyclic shifts changed which A value was paired with each return within
recording, A role, 60 s onset bin and 200 ms opening-span bin. Only 31
rows could move in 13 groups. With refitting, the mean shifted gain was
−0.0225 and the add-one upper tail 670/1,000. Shifts can break consistency
between CV, shape flags and later histories. Treat them as a stress test.
The alternate tags retained 56 original triples, so they offer little
independent leverage.

## Selection and source uncertainty

We used Sharma et al., Project CETI and the Dominica Sperm Whale Project's
[S01](../../SOURCES.md#s01-dominica-dialogues) and Jacobs et al.'s
[S06](../../SOURCES.md#s06-depth-and-posture) v2 pressure and pitch on the
[seven development dates](../../experiments/README.md#which-recordings-count).
One tag per date, exact REC histories, no spent dates. Local 1 stands for
the presumed wearer. Other numbers can pool individuals. We screened
against all same-day tags for a different tag's role 1 matching B's four
gaps within 2 ms each. This retrospective audit flagged 46 potential B
openings across the selected tags. Such collisions matter
([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)).
On each tag we also screened for a competing mark within 2 ms of a
prefix click and similar prefixes starting within 1 s as possible echoes.

- From 13,973 clicks in 2,491 calls and 103 recording segments, 1,525
  starts were A. Exclude 268 short, 35 outside the gap limits, 129 with
  competing marks and two possible echoes. Another 499 lacked a recent
  B and 301 had B marks during A's opening through decision.
- The prior B failed for 16 short, nine out-of-range, one disputed, 28
  competing and two incomplete openings. Eight decisions lacked sensor
  coverage and 82 were repeats for an already used B. Counts follow the
  first applicable exclusion.
- Of 145 issued, 12 had no later B in that REC (including line 3331 on
  April 24), 17 were early, 24 late, 13 had competing marks and one
  exceeded the gap limits. The 78 retained came from 28 segments.
  Twenty-two targets served again as a prior. Missing labels cannot
  establish silence.
- The [post-primary audit](../../experiments/regularity-audit.md) followed
  [#30](https://github.com/DenisSergeevitch/whales2human/pull/30) in
  comparing [S19A focal flags from Assayag et al.](../../SOURCES.md#s19a-retagged-deployment).
  Unique same-tag links within 2 ms of onset and each gap agreed for all
  78 priors, 76 A openings and 76 returns. A lines 3134 and 1363 and
  target lines 2231 and 2288 had no match. No conflicts or multiple links.

Tag arrival order alone cannot establish direct paths, hearing or a
whale's preparation to call. Reused coding is no substitute for independent
source assignment. **Retire this forecast here.** A stronger test needs
new synchronized recordings with both callers independently tracked,
measured propagation delays, prior activity and verified coverage.

## Independent arithmetic

A second local implementation enumerated consecutive B starts instead
of scanning A decisions. It used decimal times, a sorted click index and
augmented least squares. It matched all 78, 76 and 60 triples, errors to
eight decimals, the shift tail and the four unmatched lines.

To check the linear program independently, sort by absolute discrepancy.
For each row try steps from zero, all observed absolute discrepancies
and all absolute changes in B. Discard steps larger than that row's
discrepancy. Add its date-weighted loss to the smallest accumulated cost
at any step no larger than the current one. These are the bounds and
breakpoints of the piecewise linear losses, so one optimum lies on this
grid. All discrepancies here are distinct. The minimum was 4.29484604
by both methods. This checks the calculation on the same observations.
