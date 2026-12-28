# Can the short gaps tell us who starts first?

T-4035 · [#4035](https://github.com/DenisSergeevitch/whales2human/pull/4035)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Two independent clocks can alternate perfectly.** Each can also
appear to follow the other consistently at a particular delay. The
important count is how often the clocks get a new relative phase.
Sixteen excerpts with a shared phase can give a nominal 5% test
a **94.58%** false alarm rate. On 14 previously studied Dominica
dates we found no stable direction after conditioning on both
recorded rhythms and the number of changes each way.

## The two clocks

Suppose both call every two seconds with independent uniform
starting phases. Apart from ties of probability zero, the two
labels alternate forever. If one starts .4 seconds later, every
gap in one direction lasts .4 seconds and the reverse gaps last
1.6 seconds. Waiting for another thousand starts does nothing
to change this difference.

With a fresh independent phase, the two directions have the same
**expected** count at every gap threshold. This holds for arbitrary
cyclic rhythms and extends to independent stationary event streams
with finite rates. The [proof](../../experiments/clock-direction/README.md)
also gives the expected number of switches from the two lists of
within-stream intervals.

In the finite example, each of 16 excerpts contains ten starts
per clock. We keep the observed first and last roles, occupied time
bin, number of overlaps and switches. There are 1,901 allowed phases
on a millisecond grid. With a delay of .4 s, treating the excerpts
as independent gives a two-sided tail of 0.00000626. Using one
common phase gives 0.47291. Over all common phases the first test
flags 1,798 out of 1,901.

In a [follow-up](../../experiments/clock-direction/coupling-plan.md),
every excerpt still has exactly the same uniform phase distribution.
Changing only the dependence between excerpts makes the false alarm
rate range all the way from **0% to 100%**. A test protecting against
arbitrary dependence within the set of 16 flags none of these examples.
These extremes are constructions, with no claim that real clocks have
those joint phases.

## What survived on the tags?

We scored consecutive recorded coda starts more than 0.1 s and
at most 1 s apart. W is a tag-wearer credit and O any other credit
in the [S19A](../../SOURCES.md#s19a-retagged-deployment) table of
Assayag, Gero, Paradise and Diamant, fieldwork by the Dominica
Sperm Whale Project. The two directions were W→O minus O→W.

| Included dates | W→O | O→W | Difference | Expected | Residual | Two-sided tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 14 | 243 | 248 | −5 | +13.27 | −18.27 | .4667 |
| Without the largest date | 146 | 134 | +12 | +10.34 | +1.66 | .9348 |

The baseline moves a whole stream at a time. Each role keeps
all its intervals, and each block keeps its first and last roles
and the number of changes. The residual was −1.43 per 100 switches.
Even assuming independent phase choices for each block the tail
missed the planned .05 requirement. Removing the largest date
reversed the sign. With unknown dependence inside dates the
conservative upper bound is 1. This is an uninformative bound.

This question differs from the [joining forecast](joining-summary.md).
It compares two directions after the schedules are known. Assignment,
masking, shared clicks, coactivity and incomplete coverage could all
affect the comparison. Outside credits can pool several whales.
The test supplies no evidence of which animal heard a call, whether
any responded or whether the streams were independent.

For a fresh study, document which observation windows could share a
relative phase, obtain independently located sources and verify timing
at the potential recipient. Count independent phase resets before
predicting how many encounters will be informative.

[Original plan](../../experiments/clock-direction/plan.md) ·
[Derivation, control, data and replay](../../experiments/clock-direction/README.md)
· [Chance guide](chance-summary.md)
