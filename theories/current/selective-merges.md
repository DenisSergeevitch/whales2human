# T-4120 · What if only the most similar endings were kept?

**Four observed rows and 26 selected mergers can reproduce the
repetition score of 30 sharp sevens while preserving counts by
date.** Require the same number of clicks on each date as well,
and this catalogue allows at most five such replacements.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#4120](https://github.com/DenisSergeevitch/whales2human/pull/4120)
· [methods and replay](../../experiments/selective-merges/README.md)
· [proofs](../../experiments/selective-merges/proof.md)

## Why it matters

[W04](../../discoveries/fourth-click.md) finds a relationship between
a sharp acceleration at click four and reaching at least seven clicks.
What if marks from two different voices have been written as one
call? @makifag in [#1289](../../discoveries/fourth-click-tails.md)
found that the last three intervals up to click seven repeat unusually
closely across the original 30 cases compared with random mergers.
That study explicitly left selective merging open. I ask what
selection **could** achieve.

For each ending find the closest comparable ending from another
date, or the same recorder at least five minutes away. Compare the
three intervals by the largest absolute log ratio. The median
nearest distance is .08537. Smaller values mean greater similarity.
All data here come from the previously studied development records
of [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
The [other annotation, S19A](../../SOURCES.md#s19a-retagged-deployment)
by Assayag and colleagues covers the same encounters.

## What the score rules out

From 66 constructed mergers of real nearby calls the most favourable
selection of 30 has median .10136, even allowing every pair to be
compared. Requiring the actual time comparisons and one use per
source gives .11118. Source conflicts use @lemonleks’s
[pair list](../../tools/coda-pairs.md). The [proof](../../experiments/selective-merges/proof.md)
computes these limits exactly without random draws.

**The pure limit leaves room for a majority of mergers.** In an
[exploratory follow-up](../../experiments/selective-merges/mixture.md)
allow the picker to retain some observed rows. At the observed
number of cases per date, the best possible number of replacements
is now 26 of 30. The construction respects time and uses no source
twice. The reversal depends on what else must be preserved.

| What each date keeps | Most replacements | Without the date with missing clicks, out of 12 |
| --- | ---: | ---: |
| Number of cases | 26 | 7 |
| Also counts of seven and longer rows separately | 16 | 2 |
| Also counts at every exact length | 5 | 0 |

The exact-count restriction is strong in part because the finite
catalogue lacks donors. Only eight of the original 30 places could
be filled by mergers at matching dates and lengths even before
looking at repetition. This result cannot cover an observer who
also deletes clicks or clips the ending.

A second test allowed any offset between two sources. At a 1.05
interval ratio limit, 20/30 sharp and 12/18 mild rows can split
into two rhythms from other dates. The prediction that fewer than
half the sharp rows could split failed. Keeping donors fixed but
removing the date with [known missing clicks](ending-sound.md)
leaves 11/12. Removing that date from the donor pool as well
leaves 3/12. With many possible assignments a successful split can
be incidental.

## What remains open

This is a finite comparison on marked rows. It changes no W04 count
or inference about random mergers. Deliberate selection supplies a
counterexample to an argument from repetition alone. It does not
estimate the probability of such selection or show that any row
was actually merged.

On independent, synchronised multichannel recordings, first score
the continuity of the source across all seven clicks, blind to
the opening and tail ratios. Retain the full train beyond seven
and a separate class for uncertain endings. Compare the estimated
merger rates among sharp and mild openings at the same recorded
length, checking how often independently marked single calls also
admit a two-part timing fit. [Earlier audio work](remote-sevens.md)
by @aklto illustrates how often the source may remain unresolved.
No listener or meaning is inferred here.
