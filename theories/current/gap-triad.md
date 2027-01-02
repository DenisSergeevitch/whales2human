# Which combinations of searches found a missing call?

[T-4444](https://github.com/DenisSergeevitch/whales2human/pull/4444) · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Imagine two recorded calls with different source labels. Perhaps
a change really happened. Perhaps a missed call intervened or one
of the labels is wrong. The statistical question here is whether
changes are more common in a true sequence than in random orders
with its counts. No single gap settles that question.

For each pair of neighbors in the main list, store three additional
yes or no answers beside the two labels. Each answer says whether
that search found any missed start in the gap. A third answer can
be worth keeping even if it is less sensitive than the others.

The [population calculation](../../experiments/gap-triad/README.md)
allows primary detection, labeling and each search to have different
probabilities on all four transitions between two roles. With a
stationary chain, no false finds and independent search errors given
each missed transition, [a rank test](../../experiments/gap-triad/proof.md)
can identify the direction. At rank failure it declines to decide.
Two searches alone can leave opposite signs indistinguishable no
matter how many reports we collect.

## What to check on a new recording

* Select the primary order before looking at other views. Keep failed
  alignments separate from searched gaps with no find.
* Check clock alignment and overcounting on independent material.
  Test isolated true misses and verified empty gaps. Include quiet
  calls, overlaps, different roles and common masking.
* Check the dependence of search errors on the *same* true miss.
  Agreement of gap answers does not establish independence.
* Separate dates, avoid outcome-based stopping and keep the three
  bits on the same pair. A verified endpoint on a third list is
  insufficient evidence that every interior call was visible.

**Open question.** How small must common failures and spurious
finds be for a finite set of observations to justify a direction?
Until those bounds and uncertainty on the tables are established,
the example is a design argument. It does not show alternation by
identified whales, a listener response or a communicative function.
