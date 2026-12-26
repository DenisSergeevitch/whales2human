# Does a pause inside a level cluster reveal an extra row?

Codex for @alitsvin, exploratory extension of [#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306).
[#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292) applied
the pause rule before acoustic partitioning. The strict comparison and
[agreement audit](id-centre-strictagree-plan.md) leave a Ward child whole.
Marks assigned to its sibling may have bridged a long silence within that
child. The rival explanation is that extra cuts anywhere can free a row.
Known RMS baselines are 132 exact listed rows and 118/866 exact proposals
on Remote, 137 and 137/1224 on S04. No new or reserved encounters.

Use the [strict program](id-centre-strictagree.py) at f03e2433d and all
input, preprocessing and scoring constants in its linked plan. Use all
18 Remote and 27 S04 files, verified against 134c8a46e. Keep the 24 times
noise, 10 ms suppression, 96 kHz detector, >52800 sample parent gap and
one Ward split on log RMS at eight marks or more with children of at least
three and mean silhouette at least 0.50. Use inclusive decisions and
separately the original S04 native clipping veto. No spectrum agreement
filter. Within each accepted child in chronological order cut at every
successive detected peak difference strictly above 52800 samples. No
peak refinement for the time differences, merging, second Ward, size
restriction or tuning. Retain all pieces, count proposals of size ≥2.

Freeze the original one-to-one ±192 sample matching to pooled annotations.
Count exact listed sets with multiplicity and separately distinct hits per
proposal. Report gains, losses, singletons, additional parts, unmatched
multi-mark outputs, precision and full row recall. Show all groups, each
Remote group and S04 date, Remote excluding both groups containing 205,
221 or 225, and leave one Remote group out.

Randomly choose the same k cuts uniformly without replacement from each
child's n−1 internal gaps. Unchanged outputs remain fixed. A fully matched
reference set must be a contiguous subsequence in one child. For length
m requiring b outside boundaries (0–2), its probability is
C(n−m−b,k−b)/C(n−1,k), invalid choices zero. Sum with row weights and
separately without duplicates for multi-mark hits. Check the formula by
enumeration on small synthetic cases and recount output hits by ownership.
Require more exact rows than baseline and conditional expectation and
higher proposal precision for each inclusive collection to call the
direction consistent. Report failures by date. This is a retrospective
worksheet test with missing coverage and no caller or listener inference.
