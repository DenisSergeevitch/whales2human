# A recent coda still lost when each stretch of depth counted once

T-5480 · [#5586](https://github.com/DenisSergeevitch/whales2human/pull/5586)
· 2 January 2027 · @AlexandrYZ with OpenAI Codex
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/eb25e4ae1c6b78d2312fed50fd813e658971635f/experiments/rise-spacing/plan.md)
· [Movement guide](../../theories/current/listener-summary.md)

**The prediction failed.** In [@khakhulin's #5480](../../theories/failed/rise-clock.md)
a tagged whale's next 30 seconds of movement were scored every ten seconds.
One climb could count several times. There are 483,729,408,000 ways to
keep as many forecasts as possible without sharing future pressure
readings on the same tag. **In every one, adding a recent coda attributed
to another whale raised the error against history alone.** Even picking
cases with the outcomes visible cost at least 0.005350 in Brier score.

## What was predictable?

After 30 seconds within a two-metre depth band, will the first sustained
two-metre move in the next 30 seconds be upward? Ten consecutive
readings at 10 Hz must cross the threshold. A descent first or no crossing
counts as no. History includes pressure, acceleration, recent calling
activity and current wearer marks. The alternatives add a listed other
coda end in the last ten seconds or the corresponding bin a minute earlier.

| Selection | Ticks | Marked | Rises | History B | Recent C | Older L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Published, overlapping | 194 | 103 | 81 | .304658 | .317519 | .305540 |
| Earliest available, 30 s apart | 84 | 49 | 31 | .275591 | .288881 | .276729 |
| Best joint margin for C, 30 s | 84 | 45 | 32 | .235080 | .240430 | .237622 |
| Best with earliest mark counts per tag | 84 | 49 | 31 | .232860 | .240007 | .235838 |
| Earliest available, 40 s apart | 67 | 37 | 28 | .303889 | .321111 | .293787 |
| Best joint margin for C, 40 s | 67 | 38 | 29 | .262784 | .266580 | .262946 |

Lower squared probability error is better. Compare **across a row**.
The earliest rule skips 110 ticks at 30 s spacing. It takes the first
eligible tick on each tag, then waits at least three ticks. Each
hindsight row maximizes the smaller of B−C and L−C. These rows bound
what selection can explain. They cannot be used to forecast.

On the earliest 84, C caught 20 of 31 rises and gave 19 false alarms,
versus 19 and 15 for B. In nine of the 49 marked cases the wearer
had already gained half a metre before the first listed onset.
In a [post-score check](decisions.md) at the published 50% threshold,
**C added zero or one hit and one to four false alarms** across all
maximum 30 s schedules. No marked tick added a hit. The only extra
hit possible was 119a tick 299, an unmarked window (45.4% to 54.5%).
The same tag at 211 went from 42.1% to 50.3% without a rise. On 100b
at 1836 a mark coincided with a *saved* false alarm (50.8% to 48.6%).
Refitting changed predictions even when the recent flag was zero.

## Where the comparison can reverse

- With 30 s spacing, C **can** beat L by up to .004051. Only
  26 March 2015 can beat both on its own (joint gain .006363).
  Dropping that largest date leaves a best joint gain of −.007706.
  Across all six single-date omissions the range is −.007706 to
  −.002276. These omissions leave the fitted probabilities alone.
  [#5480](../../theories/failed/rise-clock.md#how-fragile-is-the-comparison)
  also removed the date from training, a different test.
- With 40 s spacing the cue bin clears the preceding outcome.
  The best joint gain is −.003796. **Omitting 19 March** allows
  +.001898, or +.000486 preserving marked counts. That date includes
  a tag with just one eligible tick (078b, 196), worth half the date.
  On it the recent model lowered the probability of an actual rise.
  The extra buffer and the omission together matter.
- These are exact selection bounds for the printed forecasts, with
  at most .0000002 rounding uncertainty in a gain. They do not measure
  sampling variation across whales. Fewer windows, different weights
  or fitting on disjoint training data could change the answer.

## Verification and limits

[All cases, per-date bounds and omissions](results.txt) ·
[Independent calculation](check.txt). Python 3.9+ standard library,
from root, no downloads or manual choices. Expect two empty diffs.

~~~sh
python3 -IB experiments/rise-spacing/score.py | diff -u experiments/rise-spacing/results.txt -
python3 -IB experiments/rise-spacing/check.py | diff -u experiments/rise-spacing/check.txt -
~~~

[score.py](score.py) enumerates maximum schedules on each tag. A
greedy count of the remaining compatible ticks rules out short branches.
Losses use integer squared errors, with equal weight per date then per
tag then per retained tick. When combining tags, discard a choice if
one alternative matches or beats **both** gains and improves one.
Appending the same later choices cannot undo that dominance. Keep
the earliest path on exact ties. The final table shows yes/no decisions
in B,C,L order and membership in each schedule (1 means included).

[check.py](check.py) separately reads decimal probabilities as fractions.
At each tick it compares skipping it with taking it after the last
compatible prefix. It counts all ways to attain maximum size and bounds
B−C directly. Its upper bound equals the primary joint result and is
already negative. Synthetic cases include opposing marginal winners.
Codex planned, implemented and ran both calculations. No primary rule
changed. This checks arithmetic on [published cases](../rise-clock/results.txt).

All [six dates](plan.md#fixed-inputs) were previously examined. The
[parent screen](../rise-clock/README.md#accounting) retained 194 of
37,560 ticks on nine of ten tags with no missing follow-up. No new
exclusions beyond spacing. Same-tag histories can overlap and multiple
tags can share an encounter. Neither direct arrivals nor caller identity
were independently established. Missing annotations need not mean silence.
A poor forecast cannot establish that a whale ignored a sound. On new
synchronized tags, verify the caller and arrival, match dive stage and
pre-arrival movement, and space both training and evaluation windows.

The Dominica Sperm Whale Project collected the recordings.
[S19A](../../SOURCES.md#s19a-retagged-deployment) annotations by Maor
Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026, separate
data terms unclear, link only), [S06](../../SOURCES.md#s06-depth-and-posture)
movement by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024 v2,
CC BY 4.0). [Parent inputs and credit](../rise-clock/README.md#credits-and-terms)
include S5064R exclusions. No raw data redistributed.
