# Which part of the correction changes the sign in T-858?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Correction to [T-858](../../theories/failed/yield-diversity.md).
@sergey-nechaev reported the [error](https://github.com/DenisSergeevitch/whales2human/pull/858#issuecomment-8091962474)
in the Mediterranean restriction after [T-3340](../mediterranean-repeats/README.md).
We already verified the four reported differences by enumerating
pairs in [S782M](../../SOURCES.md#s782m-mediterranean-dialects).
For example, draw two where each file offers at least five five-click
codas and +2.31 points becomes −0.48. The old verdict stays.
This plan documents the correction and fixes an additional diagnostic
**before** computing it. No fresh data or test on Dominica.

## Restore the table

Use the [original](../yield-diversity-plan.md) and [follow-up](../yield-support-plan.md)
definitions. Compare the unedited [CSV](https://osf.io/download/hvj6k/)
(SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`)
with that table excluding the 33 later codanum in [T-3340](../mediterranean-repeats/repeats.csv).
Keep rows with all positive inter-click intervals and type neither
empty nor NA. File key is loc, grpvar, file. Compare every pair of
files with unequal counts within calendar date, loc and click count.
The larger file predicts the larger probability that two codas drawn
without replacement have different types. Average the difference
across pairs within each stratum, then strata per date, then dates.
Main uses five-click codas, at least two per file. Require +5 points
and positive after leaving out any year, with at least 12 dates from
at least three years. Show one-date and one-year omissions.
Repeat with, in turn, at least a twofold size ratio, all lengths by
length, at least three or five fives per file, five drawn rather than
two at minimum five (expected distinct types), and Hellenic rows with
nonempty socunit within unit instead of area at minimum two.
Compare the two-draw scores by direct pair enumeration and by counts.
Leave the primary decision to the main test.

## Why the sign moves

Under the minimum five restriction, independently switch (i) the
counts defining eligibility, pair direction and weights and (ii) the
type distributions used for drawing two between old and corrected
files. Count reversed, removed and added file pairs. Report all four
combinations and the contribution of each switch averaged across
its two possible positions. If any selected file has fewer than two
available calls in the other version, abstain. Predict that the
larger part of the drop comes from changed ordering and eligibility,
not changed diversity inside files. Retire this explanation here
if that contribution is no more than half of the fall. Check directly
whether exchanging first for second in each repeated five would
change any of its matching keys or type. Files and pairs overlap,
so these are deterministic accounting changes on one archive.
No timing, individual, behavior or communication inference.

```sh
python3 -I experiments/yield-copy/check.py "$D/hvj6k"
```
