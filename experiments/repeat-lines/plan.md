# Can a count return be unavoidable even without knowing who called?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory. [#3807](https://github.com/DenisSergeevitch/whales2human/pull/3807)
tests count returns in a mixed list against adjacent preferences.
[#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
and [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
study binary credits on the same Dominica dates. Here the neighbours
*on each possible line* change with the assignment. A positive minimum
would rule out explaining every interrupted return by switching between a
bounded number of non-overlapping lines. This is conditional segmentation
of complete, ordered annotations, with no forecast, evidence of hearing,
recipient, meaning or progress claim. See the [choice guide](../../theories/current/coda-choice-summary.md).

## Definition and proposed test

Within each block assign every row to exactly one line. On a line starts
increase and the last marked click must precede the next first click
strictly. There is no upper bound on a link inside a block. A **return**
is a pair of successive rows *on one line* with equal click counts and
at least one row of a different count starting strictly between them
in the whole block. Several intervening rows count once. An immediate
repeat without such an interruption does not count.

Let K be the fewest non-overlapping lines. Let J be the fewest such
lines avoiding all returns. R(k) is the minimum total returns allowing
up to k lines in this block. Report exact R(K) and R(K+1), numbers of
eligible links (sum n−min(k,n) across blocks using the maximum allowed
nonempty lines), blocks, dates and counts. Compare with max(J−k,0)
from cutting all returns, separately in each block. Test whether that
lower bound is always attained. Give a witness if it falls short.
If one drops the occupancy constraint, the single chronological line
always gives zero. These are constraints on a table, not a count of
individuals. Source interleaving, missed calls, shared clicks, echoes
and a recorder hearing only part of a group can defeat a biological
interpretation. Even two clocks repeating fixed counts need no memory.

**Primary prediction on the Dominica panel.** Some return remains even
with one spare line in every block, and after leaving out any one date
unit below. Require that same property after the shared-mark screen below.
Failure of either requirement retires the prediction. We know the binary
panel, #3807, the inventory, source headers, errors in
[#2524](../../theories/current/second-voice.md) and the simple synthetic
example below. No calculation of the new minima on any records yet.
Other checks cannot rescue this one.

## Spent data and clocks

* [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero,
  Paradise and Diamant, Dominica Sperm Whale Project, aab40e2 CSV,
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Use the [#3974 selection](https://github.com/weals-theater/whales2human/blob/f3c2db92b3fa894d3abcd3a1c5e2efadbff17e11/experiments/switch-margin/plan.md).
  One tag per date, sw followed by 106a, 114a, 119a (2014), 061b, 078a,
  085a, 090a, 091a, 097a, 100a (2015), 103a, 115b, 133a, 134a (2016).
  Sort within each tag by TsTo in seconds, splitting at every REC change.
  Break at Focal outside 0.0 and 1.0 for comparable coverage. No role
  constrains a line. Use nClicks and ICI1 through ICI(nClicks−1) in seconds.
  Join sw090a and sw091a into one omission unit across midnight. Use
  neither Date text nor another tag, S01 or a reannotation for replication.
* Two **separate detector stress tests**, not confirmations. Use only
  the corrected Gulf [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
  [#3248](../gulf-mended/README.md) `experiments/gulf-mended/gulf-fast-start/whole.csv`,
  SHA-256 `5a6cbf6ae995396a89d5a8328fa619812331eaf3fb02f393633aed58a8e1c864`,
  and Pacific [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
  [#2994](../../theories/current/deep-callers.md)
  `experiments/deep-callers/mended/whole.csv`,
  `4955c26697d7bf5331fe4e9422822bde40b667540e210e0df35d23186ac6f9e3`.
  These are @Tenischev's derived rows, not a new acoustic review.
  BOEM, Cornell, WHOI and NOAA NCEI in the Gulf, NOAA PIFSC and NCEI
  in the Pacific. Both use related click finders. Never pool the two or
  join against earlier versions of those tables.
  Use all kinds. Within deployment and file sort by start in recording
  seconds, use clicks and gaps in ms. Split at each change of UTC day
  (floor of clock/86400), or if successive clock and start increments
  differ by more than .002 s. For Pacific split at every multiple of
  75 file seconds, dropping rows whose last click reaches the next
  piece ([rests](../deep-callers/rests.py)). Exclude Gulf dep*_s9 on or
  after 2 April 2020 ([#2700](../repeated-recordings.md)).
  Omit whole UTC dates across deployments for sensitivity.

Use decimal source values. Split before an onset if its separation
from the preceding onset exceeds 10 s. Drop and break on **all** tied
onsets within tag (external, within deployment and file), missing time
or invalid length (require integer count ≥2 and exactly count minus one
finite intervals, each ≥15 ms). If any start is absent, discard the
whole tag or file rather than order it by guesswork. Keep singletons.
Report exclusions. A link means consecutive selected annotations in a
candidate line. No absence of an intervening sound or continuous
annotation follows.

**Shared-mark screen.** Within each retained block reconstruct marks by
cumulative summation from start. Remove both rows of each pair with
any marks within 2 ms inclusive and split the block at each removal.
Use original blocks to flag all pairs before removing any. This screen
is deliberately conservative and cannot exclude distant echoes.
Also give R(K) and R(K+1) allowing up to 2 ms overlap instead of strict
separation, on the original roster. Report the effect of omitting
sw061b, including the errors on that day in
[#2698](../../theories/current/ending-sound.md). No inferential p values.
Dependence affects generalisation even across dates and regions.

## Reproduction and failure checks

Use bipartite matching of earlier to later rows, with costs 0 and 1
for the two kinds of link. Check an independent calculation by computing
maximum matching sizes before and after removing the return edges and by
validating primal and dual certificates for minimum costs. Enumerate all
line assignments for short artificial examples. In particular test r
successive pairs of overlapping A calls, with one disjoint B call in
each break. I expect K=2 and J=r+1 without any reaction at all. A
disagreement between methods stops interpretation. Give one inspectable
example and per-unit output even if the primary prediction fails.
Replay from the root with
`python3 -I experiments/repeat-lines/score.py S19A.csv`.
