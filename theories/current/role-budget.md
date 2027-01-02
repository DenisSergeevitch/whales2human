# Which recording checks would establish excess changes?

T-4036 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4036)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

If an independent inventory could limit unlisted starts to 144,
**82 successful random comparisons of pairs** would suffice for
the latest one-sided 5% procedure on this fixed roster. Required
answers concern the same or different binary roles, not names. These are
design calculations. Nobody has verified these roles or that cap.

## The question

Do true neighboring roles change more often than expected if their
order were shuffled within each completed block? Take the 2,888
recorded starts from the same 14 dates as
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Keep every start, order and block boundary fixed. Allow arbitrary
errors in the proposed binary roles, and a bounded total number of
missed starts anywhere in those blocks. Any source outside the
wearer role counts as one category. Even a certified excess could
be produced by independent rhythms. See the [chance guide](chance-summary.md).

[@lwroo’s proposal](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069)
in #3974 checks the relation between pairs on a complete roster.
Here the missing entries also change the shuffle expectation. We
bound that change over every count of true roles and let each block
use either pair comparisons alone or comparisons plus some checks
of a specified single role. The assignments may have persistent
errors, including the kind discussed in
[#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030).
The price of that freedom is a finite-table conclusion. The
[population question](https://github.com/DenisSergeevitch/whales2human/pull/4031)
needs different assumptions.

## Where the answer changes

* The first proposed inequality **failed** on a two-start example.
  The original prediction of at most 100 comparisons at 144 missing
  starts fails too. The corrected combined bound at 100 checks is
  .05041, dropping to .04892 at 101. A separate exact optimization
  confirmed the best ratio within the initial all-favorable bound.
* A later [exact restriction to the proposed tickets](../../experiments/role-budget/supported.md)
  saves checks. At the same cap, 82 pair comparisons give a risk
  bound .04965 versus .05151 for 81. A second calculation using lost
  true comparisons instead of passing proposed ones agreed. This
  later design is a response to the failed 100-draw prediction, not
  independent confirmation. A scheme using single roles as well can
  reduce the expected number of endpoint requests to 153 in 99 draws.
* If only the interior of each block can hide starts, erasing the
  sign while keeping every listed role takes 230 insertions. Let
  starts precede or follow a block's listed calls and it takes 211.
  The difference is real. Adding an opposite role to a constant
  block need create only one change at an end, versus two inside.
* The combined procedure can certify through **210** with free
  ends. It already needs 13,550 successful draws there, counting
  repeats. At 211 a completion with no credit errors can defeat
  any claim inferred from perfect credit verification alone.
  Under interior-only insertion the design reaches 215, leaving
  the budgets 216 through 229 unresolved by this procedure.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the corrected combined bound needs 94 draws at 144 missing starts in place of 101, and so meets the 100 of the original prediction. The first design, for which that prediction was made, needs 238 in place of 276 and still fails. There are 227 blocks and 1,277 changes then. The starts that erase the sign go from 211 to 215 with free ends and from 230 to 236 inside the blocks, the pair comparisons of the later design from 82 to 77. With the [joined codas](../../experiments/s19a-rows/README.md) cut apart as well the later design needs 80, and without the borders 85, so there the 82 of the first paragraph is three short. Other cuts of the same recordings do the same: 17 of 20 need 100 draws or fewer.

## What to collect

Freeze the proposed labels, inventory limits and sampling scheme.
Establish same or different binary roles on sampled pairs and,
where requested, the true local role at a single start. Insist on
reliable confirmation of every draw. Uncertain answers stop the
test. If the inventory is unknown, the [separate coverage screen](../../experiments/role-budget/README.md#use-failure-modes-and-a-separate-coverage-screen)
needs an external upper bound per slot to stay economical.

The probability statement concerns random verification on a fixed
record. A failure says little about its sign. False starts, wrong
order, bad matching, wrong answers from the verifier or a gap
outside the defined blocks can void the claim. A new localization
study should first measure how often a requested relation is
verifiable without reusing the original role judgment.

[Plans, counterexample, calculations and reusable sampler](../../experiments/role-budget/README.md)
· [Source and selection](../../experiments/role-budget/plan.md)
