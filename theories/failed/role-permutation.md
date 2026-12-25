# T-714 · Even the best local renaming leaves 30 of 279 paired role labels in conflict

[#714](https://github.com/DenisSergeevitch/whales2human/pull/714) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/role-permutation-plan.md) · [Coverage check](../../experiments/role-permutation-coverage.md) · [Code](../../experiments/role_permutation.py) · [Replay](../../experiments/README.md#role-permutation)

**One renaming per paired excerpt still has to drop 30 of 279 links.**
All 30 come from March 31, 2015. In every affected excerpt the second
recorder has no positive wearer marks. Checking that last distinction
after scoring sharply limits the interpretation.

## The comparison

This compares different receivers in one edition. [#711](https://github.com/DenisSergeevitch/whales2human/pull/711)
compares annotation editions on a single recording. Even if both
observers renumber voices arbitrarily, two calls with the same label
on A should either both map to one B label or fail this requirement.
Do the reverse too. #21 and #158 already challenge biological names.
Here even consistency of the partitions is at issue.

On [S19A](../../SOURCES.md#s19a-retagged-deployment) use full records,
alphabetical A then B. Of 3,933 rows across 23 tags on 14 dates, 3,919
have complete positive intervals, 3,863 also have ≥4 clicks and 1,958
of these occur on dates with another recorder (10 possible tag pairs).
Match same count with every gap within 2 ms, unique both ways per pair.
Of 308 links, 29 lack another link starting 0–60 s earlier on each
clock with offset within 100 ms. No missing role or REC. The 279 retained
links use 558 distinct rows on six tag pairs. This excludes 1,400 of
1,958 rows, including every appearance of roles 7–9 among them.
Completeness and timing uniqueness can select a particular mix of calls.
Unlinked rows supply no disagreement score and imply no silence.

Give each joint pair of REC excerpts its own partial injection from
Whale numbers on A to those on B. Each assigned label pair keeps its
observed count of linked calls. Enumerate all supported partial injections
and maximize the total count. This oracle uses even future calls. There
is no forward or behavioral prediction. It loses 30 vs 101 with one
dictionary per tag pair. Two of 40 cells are singletons, 20 have more
than one observed label pair. Rotating B labels in A time order preserves
dominance and circular runs. Averaging optimal losses over all nonzero
rotations within each cell gives 73.18 losses in sum. That descriptive
comparison favors alignment without establishing equivalence.

| Date | Links | Paired excerpts | Varying | Forced losses | Rotation mean |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 65 | 8 | 2 | 0 | 8.86 |
| 2015-03-19 | 9 | 4 | 1 | 0 | 0 |
| 2015-03-31 | 160 | 19 | 14 | 30 | 59.22 |
| 2015-04-01 | 38 | 7 | 3 | 0 | 5.11 |
| 2016-05-12 | 7 | 2 | 0 | 0 | 0 |

Five March cells force 9, 7, 2, 9 and 3 omissions. Deleting the
largest still leaves 21. Remove March 31 and the losses vanish, with
only six varying cells left. CSV lines 2032/2317 and 2036/2321
(header = 1) link the same A role 1 to roles 3 and 4 on B in the
same cell. Both pairs have only A credited. This contradicts perfect
transport conditional on timing links, even without requiring injectivity.

## Challenges

- Hide one B label at a time. Among 277 links with neighbors, answer
  only when all optimal maps agree on a supported counterpart. Of 245
  answers 227 are correct, vs 172 for the most frequent remaining B
  label on the same trials (lexical tie break). That mode gets 185/277
  overall. These are overlapping retrospective checks.
- Rebuilding at 1 ms per gap gives **more** unique links because
  alternative candidates disappear. Loss is 27/287 anchored. Requiring
  ≤1 ms total lag spread on the original matches yields 27/266. Keeping
  only opposite binary wearer credits gives 10/128 losses.
- [Coverage check](../../experiments/role-permutation-coverage.md)
  motivated by [@siriusfreak on #606](https://github.com/DenisSergeevitch/whales2human/pull/606#pullrequestreview-6439610419).
  After the primary result, inspect **all** rows in each tag and REC.
  If B has no Focal=1, losses are 30/146 in 19 cells. If only A lacks
  one, 0/17 in five cells. Where both have such a mark, 0/116 across
  16 cells (nine varying), and hidden labels score 109/109 vs 80/109.
  This condition uses the entire excerpt including the withheld call.
  It cannot certify availability in advance. Coverage, date and coding
  conventions may explain the apparent separation.
- An independent CSV pass using decimal seconds and rectangular
  maximum-weight assignment reproduced 279 links, 30 local and 101
  deployment losses. No thresholds changed.

A label split need not mean that an animal changed. Check fresh
recordings with both wearers annotated independently, including unmatched
calls and possible echoes, before carrying local roles across views.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#21](https://github.com/DenisSergeevitch/whales2human/pull/21) · [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) · [#176](https://github.com/DenisSergeevitch/whales2human/pull/176) · [#497](https://github.com/DenisSergeevitch/whales2human/pull/497) · [#650](https://github.com/DenisSergeevitch/whales2human/pull/650) · [#711](https://github.com/DenisSergeevitch/whales2human/pull/711)
