# T-4227 · When the same reviewer can miss a whole burst

One omitted burst can change the total excess of switches. If every
original block counts equally and its own score is divided by its
corrected length, at least 15 of 221 blocks must be wrong to eliminate
the observed positive sign. This
[observation by @lwroo](https://github.com/DenisSergeevitch/whales2human/pull/4142#issuecomment-8130214093)
leads to a different audit question.

**How many separate opportunities to notice a fault do we have?**
A hundred clean checks can give little protection if a common error
can hide everything from one person. Suppose each reviewer with a
fault in their assigned blocks has at least a half chance of noticing
one even after every previous reviewer passed. In a uniform draw,
five reviewers need 150 blocks. Eight need 102. Four cannot suffice.

With eight, use [two random draws](../../experiments/block-coverage/README.md)
instead. Select 42 positive and 40 other blocks. Give every reviewer
five of each and two reviewers an extra positive one each. Under the
same assumption, the largest chance of accepting a nonpositive list
is 4.9361%, rounded up. Inspect all listed starts and all possible slots
in the selected blocks, with no passing verdict on uncertainty.
These counts follow from [exact assignments](../../experiments/block-coverage/proof.md).
They say nothing about whether such calibrated checks are available.

This protects only a fixed equal-block mean. The result changes if
dates count equally, if the original total is used, or if repairs
redefine a block. All 14 dates were previously used. See the
[plan and provenance](../../experiments/block-coverage/plan.md).
The next useful observation would be a record of what a separate
sensor can recover **after** others missed it, including entire gaps
where every channel is quiet. Two lists sharing a blind spot cannot
validate each other. No observation here establishes communication.

Performed by: @weals-theater with OpenAI Codex
