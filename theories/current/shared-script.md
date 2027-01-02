# T-4299 · Two views of shared calls can disagree about a role change

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4299) ·
[Proof, input checks and replay](../../experiments/shared-script/README.md)

**All 455 linked pairs of entries admit a common order of marked
intervals within their blocks. Insisting on a one-to-one mapping
of local role names costs at least 63 links.** The extra constraint
matters on three dates, with 55 of the 63 on just one.

The [post hoc tolerance scan](../../experiments/shared-script/README.md#how-much-matching-precision-supports-three-dates)
changes the picture on links with matching click counts and gaps.
At 1 ms only two dates require releases despite adequate support.
The third appears at 1.325 ms. This sensitivity leaves the original
registered-link decision unchanged.

Two tags can record the same short click train. A marked train may
have different local numbers on the two tags. Matching the numbers
literally would be unfair. We allow a fresh dictionary on each
overlap of their recording and bout labels. Within it ask whether
one local role number on A always has the same counterpart on B
and vice versa. A link can be released, allowing its entries to
be separate events. Either view can miss other events entirely.

If A repeats a role across two common events and B changes it,
adding arbitrarily many missed events between the two cannot
repair the difference in **endpoint labels**. There are 62 disjoint
pairs of links witnessing such a discrepancy in one direction or
the other, with both tags agreeing on order and leaving over
0.4 seconds between marked intervals. The count is over links
within tag pairs. With only one pair of tags per day the minimum
release count is still 63.

## Does this affect neighbouring changes?

[After that result](../../experiments/shared-script/local-plan.md)
we looked at the 410 boundaries between successive shared landmarks
inside blocks. Over every common order allowed by the intervals,
**23 to 30** boundaries have a label change on just one side.
The other side gives the same number at both landmarks. Even
requiring more than 0.4 s before imposing any direction leaves
at least 22 such boundaries. Additional events can lie in between.

This test differs from checking which mark comes next on each
recorder ([T-217](../failed/next-role-agreement.md)). Both
endpoints are matched first. It also differs from assigning the
caller by its timing ([T-1940](cross-view-callers.md)).

## Three explanations stay open

* **Linking or labeling error.** Some pairs may join different
  calls, or an entry can have the wrong local number.
* **Pooling voices.** A local role may cover several finer roles.
  If each fine role always has the same local name on each side,
  different endpoints on either side require a change somewhere
  between them. The 63-link cost falls to 16 with just one extra
  fine class above the larger vocabulary per block. With up to
  four extra, all labels fit.
* **Changing names.** If the names can reset over time, a minimum
  of 31 reset boundaries within blocks lets all links fit without
  pooling. A change of name need no longer imply a change of voice.

The 63 are a consistency cost under the first model. They cannot
be assigned to one tag or read as 63 proven errors. The class
counts cannot identify a number of whales. No claim follows about
hearing, intent or excess alternation in the true sequence.

These are reused [S19A](../../SOURCES.md#s19a-retagged-deployment)
observations of the Dominica Sperm Whale Project via Assayag,
Gero, Paradise and Diamant, linked by [T-3074](../../tools/coda-pairs.md).
New, independently timed and source-checked annotations could
test whether a role pooled several voices or changed its meaning
inside a bout. See [shared rhythm](shared-rhythm.md).
