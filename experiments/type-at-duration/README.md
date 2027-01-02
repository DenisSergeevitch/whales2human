# Which type orders fit the recorded durations?

[T-5760](https://github.com/DenisSergeevitch/whales2human/pull/5760) · 2 January 2027 · Performed by: @weals-theater with OpenAI Codex

Of 107 neighboring pairs with a movable label in [#5615](../coherent-dialogues/README.md),
**65** still have one if the start and end of every coda stay put.
Only **19** do if the same role must also reuse its own gap profiles
once each. In that last comparison, removing 26 March 2015 leaves two
movable pairs but **no variation in the total match count**.

The difference matters because duration is one of the five inputs
used to name a type. A shuffle of labels can test type order without
holding durations fixed. Its reference distribution does not automatically
answer the extra question about changing rhythm at a fixed pace.

[Planned comparison](plan.md) · [Exact counts](result.txt) · [Independent support check and date tables](recount.txt) · [What to measure next](../../theories/current/type-at-duration.md) · [Coda choice guide](../../theories/current/coda-choice-summary.md)

## What can move

Use the same 1,095 adjacent pairs and strings of local roles as
[#5543](https://github.com/DenisSergeevitch/whales2human/pull/5543)
and the whole-string test of [#5615](../coherent-dialogues/plan.md).
Preserve all within-string transitions, including repeats. Give every
admissible type order equal weight. A pair is counted once if **either**
end can change type, even if this leaves the total score unchanged.

| Requirements | Variable strings | Movable rows | Pairs touched | Joint orders | Expected matches | Fraction reaching 955 |
|---|---:|---:|---:|---:|---:|---:|
| Parent transition control | 13 | 125 | 107 | 24,190,451,712 | 953.4555 | .4177 |
| Also fix durations, allow any in-box shape | 9 | 85 | 65 | 3,999,744 | 951.4185 | .1333 |
| Fixed durations, reuse profiles within string | 7 | 29 | 19 | 2,112 | 954.1364 | .3864 |

These are exact conditional fractions, not estimates from independent
pairs. Tightening a restriction can change the fraction in either
direction. Many profile assignments can yield the same label order.
The last row counts that order once.

The original 3,840 rows yield 2,790 typed calls, 106 unmatched direct
bout links, 12 unknown bouts and 1,224 qualifying adjacent pairs before
129 secondary-copy pairs are removed. The [plan](plan.md) fixes the
link, history, overlap and duplicate rules. On the stricter 463 pairs
with 397 matches, the three comparisons touch **18, 5 and 0** pairs
respectively. The last has a single ordering. It cannot test association.

## Why these alternatives fail

Each of the 125 potentially changing rows had just one alternative
label. The 40 exclusions were **all** exchanges between `1+1+3` and
`5R1` (16 one way and 24 the other). They removed 25 movable pairs on
10 April 2015 and 17 on 12 May 2016. Every proposed exchange of
`1+1+3` with `5R2` or `2+3` passed the broad test. Other factors,
including the possible scarcity of the necessary gap profiles, can
still prevent these changes.

* [audit.py](audit.py) bounds the best class probability over four
  normalized gaps summing to one at the printed duration. A feasible
  profile proves compatibility. A supporting plane of the convex negative
  log probability rules it out. There were no unresolved cases. The
  closest exclusion cleared the loss threshold by 0.04446 or more.
* [check.py](check.py) instead maximizes the worst of the target logit's
  three margins by linear programming. If the target has .95 probability,
  every margin must be at least log(19) = 2.9444. If all exceed log(57)
  = 4.0431 then .95 is guaranteed. Both tests classify every alternative
  identically. At S01 dialogue line 2970, a weighted average of margins
  can reach at most 1.0281 for `1+1+3`, so at least one rival is too
  strong whatever the shape. At line 779 the alternative `5R2` can
  beat all three rivals by 12.31 or more.
* The second program shares the fitted model and parent extraction. It
  enumerates placements before filtering transitions, verifies one-use
  donors by minimum-cost assignment, and obtains exact means by multiplying
  endpoint probabilities from different role strings. A post-score direct
  enumeration also confirms 816/2,112 donor orders reached 955. No
  scoring rules changed after the [plan commit](https://github.com/weals-theater/whales2human/commit/259486beed0e9fdf9189a88c2e36c13dd916dd01).

[Date deletions](result.txt) hold the original retrospective classifier
fixed. Removing 2 March leaves 22 of 64 movable pairs in the broad test.
Without 26 March the broad test expects 766.36 vs 767 observed and
the donor test gives exactly 767 for all 48 orders. The remaining two
movable pairs are on 1 April. No new encounter was held out.

## Replay

From the repository root, use Python 3.12.16 with NumPy 2.3.5 and SciPy
1.17.0 as tested. Save the linked [S01 dialogues and catalogue](../../SOURCES.md#s01-dominica-dialogues)
and [S19A table](../../SOURCES.md#s19a-retagged-deployment) outside the repository
as `dialogues.csv`, `types.csv`, `S19A.csv` in directory `D`. No manual
case decisions. Solver rounding can affect the printed last decimals.
Investigate a change in membership or support before using the output.

```sh
export OPENBLAS_NUM_THREADS=1
p=experiments/type-at-duration
python3 -IB "$p/audit.py" "$D/dialogues.csv" "$D/types.csv" "$D/S19A.csv" > "$D/result.txt"
python3 -IB "$p/check.py" "$D/dialogues.csv" "$D/types.csv" "$D/S19A.csv" > "$D/recount.txt"
diff -u "$p/result.txt" "$D/result.txt"
diff -u "$p/recount.txt" "$D/recount.txt"
```

The [parent extractor](../coherent-dialogues/events.py) by @musashimiyomoto,
itself pinned by digest, checks the seven CSVs before use. Original
collection and annotation by Shane Gero and the Dominica Sperm Whale
Project, curation by Sharma, Gero and team. [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI, S01 `7228c8ee` (article CC BY 4.0); [Assayag et al. (2026)](https://doi.org/10.1080/09524622.2026.2684665),
S19A `aab40e2` reannotates the same deployments. No separate data
licence assumed. Links only. The duplicate and fault screens reuse
@lemonleks [S3092L](../../SOURCES.md#s3092l-cross-tag-links), @egbred
[shared marks](../shared-click/README.md), @sergey-nechaev [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
and @yesetsissenov [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings).

The broad domain can include profiles never produced. Fixed duration
means fixed published span, without reconstructing a waveform. Some
roles may pool whales. Shared clicks, echoes, overlapping calls, incomplete
coverage and retrospective class fitting preclude a hearing or response
claim. The result concerns a classifier, not an absence of copying.
