# T-4245 · Can a recording hide two opposite kinds of switching?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Imagine two roles taking turns more often than expected in some
windows and less often in others. A device can miss a start or
register the wrong role. Would a longer list settle whether both
patterns occur?

**Sometimes no.** In two explicit populations every possible recorded
word has the same probability. Even identifying whether the true
list had an intervening start in any two chosen gaps of each window
leaves the populations indistinguishable. In one population some
windows alternate more often than chance. In the other all regimes
alternate less often. Neither example requires guessing any animal's
identity.

## What to check instead

With at most two visible switching values, one can recover both
signs in principle by checking up to **three linked gaps** and keeping
the marks on the same window. In the examples, on six retained starts,
checking gaps 1,3,5 can separate the two laws. Four checks in a row
cannot. A [general scorer](../../experiments/regime-audits/adaptive.md)
uses 19 retained starts for two possible values. Ask whether two
neighboring retained starts were truly adjacent. The answer determines
which pair to read next. Signed products of pair differences cancel a
recording effect while keeping information about actual switching.

The sign of interest is the expectation of changes minus the random
order baseline 2ab/n on fixed, unselected true blocks of at least three
starts. It links the [realized
score](https://github.com/DenisSergeevitch/whales2human/pull/3974)
to [missed starts](https://github.com/DenisSergeevitch/whales2human/pull/4005)
under a constant binary Markov regime within each window. See the
[proof, assumptions and invisible example](../../experiments/regime-audits/proof.md).
An informative mark must have nonzero lag-one covariance within
the regime. If there are at most r visible values, 2r−1 checks are
enough in the population law and sometimes necessary for r≥2.
With no limit on r there is no universal finite budget. An indefinite
moment matrix still suffices as a one-sided certificate of coexistence.

## How long must the window be?

The [length proof](../../experiments/regime-audits/sharp.md) after
the original study gives a sharp worst-case length of 6r+2 retained
marks at that minimum check budget. Fourteen marks suffice for two
distinct visible values. Thirteen can fail even with every choice
of three checks available across windows. This presumes that only
internal gaps can be inspected and that multiple regimes may share
each switching value. A shorter design can have much larger sampling
error. Six marks separate the particular example above.

## What changes in practice

The [power check](../../experiments/regime-audits/power.md) rules out
a tempting shortcut. Even with perfect answers the constructed pair
needs more than 114 billion independent windows for 5% error on each
side with three checks. This is a hard example. A protocol needs its
own evidence about separation. A field test would also need a reference
for adjacency, checks on spurious starts, defensible regime boundaries
and a design that keeps unsuccessful windows. An unverified gap or a
different model can invalidate the entire sign test.

[Plans, failures, programs and exact outputs](../../experiments/regime-audits/README.md)
