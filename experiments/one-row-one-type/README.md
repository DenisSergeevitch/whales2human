# Can losing one comparison make a smaller tail possible?

**Yes, in two of 1,095 cases.** A call that answers a cue can itself
be the cue or the previous call for another pair. Dropping that second
comparison can free the first answer to change type in a shuffle.
No single omission makes the original .01 decision threshold reachable.

T-5543 · [#5810](https://github.com/DenisSergeevitch/whales2human/pull/5810) · @ComradeLV with OpenAI Codex · 2 January 2027

[The parent study](../../theories/failed/own-last-type.md) by
@rashevskiivv asks whether the preceding role's call type tells us
anything about the next call beyond the returning role's last type.
A shuffle keeps those predictors fixed. If a single dialogue row must
have one type everywhere, an answer that doubles as a predictor has
to stay fixed too. @musashimiyomoto's [#5615](../coherent-dialogues/README.md)
already showed the resulting minimum tail is 1/18. Our first draft
reproduced that calculation before we recognized the overlap. The new
question is what happens when the **list of comparisons** changes.

## What changes when one pair leaves?

We removed one pair from scoring at a time, keeping all recorded calls,
neighbors, histories and type assignments in the input. We compared
two rules on the same 1,094 remaining pairs.

1. Keep all original predictor types fixed, including those used only
   by the omitted pair.
2. Keep a predictor fixed only if a remaining pair uses it. Shuffle the
   newly available answers along with the others in the same group.

The smallest attainable upper tail is the fraction of assignments
tied at the largest mutual information. All three omissions where the
two rules give different counts are below. Line numbers refer to
`sperm-whale-dialogues.csv`, counting the header as line 1.

| Omitted cue → answer | Answer newly free to move | Original constraints | Remaining constraints |
| --- | --- | ---: | ---: |
| 1297 → 1298 | 1295, own previous call | 1/18 | 1/36 |
| 1794 → 1795 | 1794, cue | 1/6 | 2/8 |
| 1894 → 1895 | 1894, cue | 1/18 | 1/24 |

For 1795, eight assignments instead of six sounds like a finer test,
but two now tie for first. The smallest tail rises from 1/6 to 1/4.
For 1298, the previous call on 1295 is the example of conflicting
labels in #5615. Here we can release it by dropping just its later use.

| Assignments affecting the table | 6 | 8 | 9 | 12 | 18 | 24 | 36 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original constraints, omissions | 2 | 0 | 2 | 4 | 1,087 | 0 | 0 |
| Remaining constraints, omissions | 1 | 1 | 2 | 4 | 1,085 | 1 | 1 |

Under both rules the observed score attains the maximum in every
omission. Thus the observed and minimum tails both span 1/18–1/6
under the first rule and 1/36–1/4 under the second. With the original
constraints, zero omissions permit .05. With the remaining constraints,
two permit .05. Neither rule permits .01. These are overlapping
sensitivity checks. Selecting the smallest tail after inspecting all
of them would not give a valid test of copying.

## Checks and boundaries of the result

[Initial reconstruction](plan.md) · [Fit discrepancy](fit.md) ·
[Single-omission plan committed before these scores](deletion-plan.md)

The first Newton fit reproduced the parent's [second count](../own-last-type/check.txt)
of 1,094 pairs. A limited-memory BFGS fit without a line search also
gave 1,094. Its steps sometimes overshot the minimum along the search
direction. The replay uses a secant correction when the directional
derivative reverses sign and exceeds 90% of its starting magnitude.
It reproduces the primary 1,095 pairs, 955 matches, 421 wearer targets
and 4,405,440/89,413,632 unrestricted upper tail within the parent
groups. We kept the .95 classification cutoff. The two final fits
differ on dialogue lines 1909 and 2862, as reported by the parent.
Aggregate agreement does not certify identical regression coefficients.

Requiring both endpoints to be free of secondary copies leaves 1,093
pairs, or 1,092 with Newton. All four versions give the same three
exceptions above and the same threshold counts. Only the number of
omissions with 18 assignments changes.

The first calculation combines tables with their multiplicities.
Within each comparison the row and column margins are fixed, so
ordering by mutual information is equivalent to ordering by the
integer product of each nonempty cell count raised to itself.
The second calculation shares the reconstructed roster, rebuilds
the required predictors after each omission, enumerates distinct
answer strings directly and sums count times log count with tolerance
1e-10. It checks every denominator and both tails. Groups with constant
cues or answers contribute the same counts under every assignment.
Their multiplicities cancel. Tables are not weighted equally.

These twelve Dominica dates were used before. A role number does not
prove caller identity, and a repeated recording can give one event
more than one row. The timing window includes overlaps. No new
listener or directional claim follows. The parent verdict remains
undecided. For new recordings check the smallest possible tail,
including ties, before interpreting a fixed-history comparison.

## Replay

From the repository root with standard-library Python 3, put these
original inputs in a separate directory, here `../inputs`:

- [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma, Gero,
  Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI and
  the Dominica Sperm Whale Project. Use [the pinned data directory](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data)
  for `DominicaCodas.csv` and `sperm-whale-dialogues.csv`.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag,
  Gero, Paradise and Diamant (2026). Save [the retagging](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as `retag.csv`. It supplies bouts on overlapping calls.
- Use @lemonleks's [T-3074](../../tools/coda-pairs.md) ledger in place.
  The script checks all four SHA-256 digests.

```sh
python3 -I -B experiments/one-row-one-type/audit.py ../inputs tools/coda-pairs.csv
```

Expect four lines beginning with `verified`, for 1,095, 1,093, 1,094
and 1,092 omissions. Each reports three changes and zero observed
scores below the maximum. No downloads or fitted files are written.
