# T-1242 · A step toward the other count is common in the control too

[Decision](../theories/failed/count-convergence.md) ·
[Plan](count-convergence-plan.md) · [Scorer](count_convergence.py) ·
[Recount](count_convergence_check.py) · @embriodead with Codex ·
[PR #1242](https://github.com/DenisSergeevitch/whales2human/pull/1242)

## Question and prior information

Can the first role move closer without copying the second role
exactly? Does that process continue over a sequence of turns?
[Our earlier test](https://github.com/DenisSergeevitch/whales2human/pull/1170)
concerned repetition after a pause. [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1170#issuecomment-7942417678)
examined exact matches and found recorder disagreements.
[#251](https://github.com/DenisSergeevitch/whales2human/pull/251)
studied direction when counts changed and [#1002](../theories/failed/sync-buildup.md)
studied co-onset timing. Here unchanged counts stay in the analysis.

The [initial plan](https://github.com/embriodead/whales2human/commit/64264fd18)
preceded these contrasts. Scorer 844d3ca5d preceded the first scores.
We already knew parent outcomes, some counts and timing support.
All dates are reused. No new test set or fitted parameters. Later
diagnostics were added at 7c5bbe00e and 5e762ca01 after seeing results.

## One return

At the first marked click of B, find its previous series P in the
same recording with onset in the preceding 60 seconds and end by B.
Take the other role A with the latest completion at least 250 ms
before B among starts strictly between P and B. Reject unknown
intervening endings, ties for the last eligible completion and other
starts tied with P or B. Observe B's count at completion. All retained
histories survived hiding later starts, the target series after its
onset and the eventual ends of ongoing calls. This assumes known
onsets and roles. Annotation completeness is retrospective.

Measure whether the distance |P−A| fell (+1), stayed unchanged (0)
or grew (−1) when comparing |B−A|. The reference keeps P and B
fixed and replaces A by every eligible cue within the recording,
same two roles and same P count, including the observed cue with its
ordinary frequency. This is the mean over within-cell permutations.
It preserves a tendency to return to a common count and the actual
B history. It can break local activity trends. Only 759 of 1,433
returns have an alternative cue count. Cells with no variation
contribute zero excess. A separate partial approach requires B
strictly between P and A, with the same test applied to decoys.

| Panel | Closer / tied / farther | Partial / expected | Mean excess score | Partial excess | Sign tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| EC1 early | 97 / 773 / 116 | 30 / 30.97 | +.00066 | +.00048 | 64/128 |
| EC1 later | 19 / 172 / 24 | 6 / 6.21 | +.00060 | −.00083 | 32/64 |
| May | 33 / 134 / 23 | 14 / 13.93 | +.01578 | +.00549 | 2/4 |
| EC2 | 9 / 22 / 11 | 3 / 2.50 | 0 | +.01190 | 2/2 |

Counts are pooled. Excess scores subtract the reference within each
case, average within dates and give dates equal weight within each
panel. Tails flip the signs of whole dates under symmetry, counting
ties in the positive tail. These are small-sample references. Dates
can share animals. The two EC1 tails miss the planned .025 threshold.
Dropping one date gives −.00115 to +.00193 early and −.00288 to
+.00360 later. Both signs depend on individual dates. Pooling returns
gives −.00228 early and +.00271 later.

**Unequal starts, post hoc.** 793 started equal, leaving no room to
improve. In the other 640, there were 158 closer, 399 unchanged and
83 farther against 159.91, 398.50 and 81.59 expected restricting the
reference to unequal starts too. Including equal-start decoys in that
subset initially gave excess scores +.01354, +.01190, +.03254 early,
later and May. Matching that restriction gives −.00205, +.01190 and
+.00918. The primary comparison includes all starts on both sides.

## Three returns

Link (P,A,B) to (A,B,C) then (B,C,D) by exact mark identifiers.
Use the first five marks of each maximal linked path, with no filter
on starting distance. The two roles alternate in this chain. Other
marks can intervene. Eligibility conditions on the exchange continuing,
so this is a retrospective test. The 81 paths span 39 recording keys
and use 399 distinct marks. They can share marks.

Keep both starting counts. In the same recording take each occurrence
of P's count in its own role followed by that role's next two series.
Independently take every occurrence of A's count in its role followed
by that role's next series. Wrap within role, include the original
path, preserve multiplicity and average over all pairs of continuations.
This keeps ordinary persistence and regression toward common counts.
It cannot preserve shared activity, exact timing or selection for
continuing alternation. The no-wrap check below removes artificial
end-to-start transitions.

Compare the four absolute differences between successive marks.
Excess is observed shrinkage from the first to last gap minus
reference shrinkage, in clicks. Positive means more narrowing or
less widening than expected. A positive score alone need not mean
that the actual gap narrowed. The last column starts at the second
gap to check for further progress after the first response.

| Panel | Paths with alternative endings / all | Observed gaps in order | Reference gaps | Excess | Further progress |
| --- | ---: | --- | --- | ---: | ---: |
| EC1 early | 39/43 | .650, 1.094, 1.089, 1.272 | .650, .821, .991, .893 | −.37921 | −.10596 |
| EC1 later | 11/20 | 1.861, 1.742, 1.909, 2.000 | 1.861, 1.891, 2.242, 2.128 | +.12805 | −.02049 |
| May | 16/17 | .929, 2.586, 2.586, 2.171 | .929, 1.438, 1.513, 1.570 | −.60156 | +.54581 |
| EC2 | 1/1 | 1, 2, 2, 1 | 1, 1, 1.2, .7 | −.30000 | +.70000 |

Five early, five later and both May dates have variable final
distances. The planned minimum is met. The consistent positive
prediction fails. The upper tails are 34/64, 10/64, 3/4 and 2/2.
Deleting one date gives −.72074 to +.38706 early, +.05366 to +.20996
later and −1.49987 to +.29675 in May. Pooling paths gives +.09959,
+.12964 and −.44303. March 2 alone supplies 30/43 early paths.

### Date contributions

| Date | View | Returns | Step excess | Paths | Narrow / tie / widen | Path excess |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 27 | 0.00000 | 0 | — | — |
| 2014-04-24 | 114b | 16 | 0.00000 | 2 | 0 / 2 / 0 | 0.08333 |
| 2014-04-29 | 119a | 11 | 0.00000 | 1 | 1 / 0 / 0 | 0.00000 |
| 2015-03-02 | 061b | 595 | -0.00692 | 30 | 5 / 20 / 5 | 0.32350 |
| 2015-03-19 | 078a | 82 | 0.00000 | 5 | 1 / 2 / 2 | 1.32846 |
| 2015-03-26 | 085a | 162 | 0.01157 | 3 | 0 / 2 / 1 | -4.21053 |
| 2015-03-31 | 090a | 93 | 0.00000 | 2 | 0 / 2 / 0 | 0.20000 |
| 2015-04-01 | 091b | 45 | 0.00000 | 7 | 0 / 7 / 0 | 0.20714 |
| 2015-04-07 | 097a | 13 | 0.00000 | 2 | 1 / 1 / 0 | 0.14216 |
| 2015-04-10 | 100b | 74 | 0.01802 | 6 | 1 / 2 / 3 | 0.20048 |
| 2016-04-24 | 115b | 16 | 0.00000 | 1 | 0 / 1 / 0 | 0.50000 |
| 2016-05-12 | 133b | 52 | -0.01442 | 3 | 0 / 0 / 3 | -0.28148 |
| 2016-05-13 | 134a | 15 | 0.00000 | 1 | 0 / 1 / 0 | 0.00000 |
| 2018-05-20 | 140 | 129 | -0.00806 | 10 | 2 / 5 / 3 | 0.29675 |
| 2018-05-23 | 143 | 61 | 0.03962 | 7 | 1 / 5 / 1 | -1.49987 |
| 2016-04-12 | 103a | 42 | 0.00000 | 1 | 0 / 1 / 0 | -0.30000 |

### What qualifies as gradual?

After scoring, we counted individual trajectories. Of 81 paths, 12
narrowed, 51 tied and 18 widened. Of the 38 starting apart these
counts were 12, 19 and 7. Eleven of the 12 improvements never reversed.
Ten of those eleven narrowed in a single step. On May 20,
sw140b_Coda_25 rows 62, 61, 63, 64 and 65 in onset order gave 6, 4,
6, 5, 5. Its gaps were 2, 2, 1, 0. This was the only path narrowing
on at least two steps without a widening. The reference expected
0.32241 early plus 0.35638 in May and zero elsewhere. No path
narrowed at all three steps. One example cannot establish a pattern.
Restricting to unequal initial counts gave excess shrinkage +.31382
early (17), +.05857 later (7) and −.94172 in May (13).

**Post-score influence check.** On March 26 (085a, S19A rows 1720,
1731–1734) the sequence 5, 5, 19, 5, 21 ends 16 apart. On May 23
(sw143a_Coda_7 rows 22, 21, 23, 24, 25) the sequence 4, 5, 26, 5, 23
ends 18 apart. Removing these two paths changes the early and May
estimates to +.46290 and +.51824. We have no independent reason
to exclude them. Dropping each single path in turn spans −.87043
to +.46290 early, +.03607 to +.18793 later and −.89842 to +.51824
in May. Replacing the amount of shrinkage with +1/0/−1 for both
observations and controls gives −.0280, −.0238 and +.0684.
The direction of the effect is fragile.

## Counting and timing checks

Collapse each run of marks within a series whose adjacent separations
are at most the stated threshold. Retain original endpoints, roles,
eligibility and marked times. Recompute every reference. A zero stored
interval may represent missing information. The exercise cannot tell
whether a close mark was a distinct click. S19A row 396 has 54 reported
clicks with only 40 intervals available. Keep the published total,
subtract only known close gaps and never use its incomplete endpoint
as a cue. Unknown gaps are not imputed.

| Threshold | Marks collapsed / series affected | Approaches / expected among unequal starts | Strictly between / expected, all | Path excess early / later / May |
| --- | ---: | ---: | ---: | --- |
| Original | 0 / 0 | 158 / 159.91 | 53 / 53.61 | −.37921 / +.12805 / −.60156 |
| 0.5 ms | 79 / 45 | 145 / 147.85 | 53 / 54.25 | −.41763 / +.10926 / −.60156 |
| 2 ms | 80 / 45 | 146 / 148.85 | 54 / 55.25 | −.41763 / +.10926 / −.60156 |
| 10 ms | 83 / 47 | 147 / 149.85 | 55 / 56.50 | −.41800 / +.10926 / −.60156 |

Eligible returns stay fixed. Unequal starts number 640, 625, 625
and 624 respectively. The early single-step excess changes from
+.00066 to −.00056 at all three thresholds. The other EC1 and May
scores stay at +.00060 and +.01578. The single EC2 path changes
from −.30 to zero. The multi-step example survives all thresholds.

| Check | Returns early / later / May | Paths early / later / May | Path excess early / later / May |
| --- | --- | --- | --- |
| No cyclic wrap | 986 / 215 / 190 | 43 / 20 / 17 | −.40464 / +.11635 / −.60374 |
| Greedy disjoint paths | unchanged | 40 / 18 / 16 | −.54657 / +.11939 / −.57890 |
| Omit sw061b00 and disputed May sheets 27 and 8 | 591 / 215 / 152 | 26 / 20 / 12 | −.39646 / +.12805 / −.80164 |
| A starts after P finishes, no other ongoing at B | 213 / 120 / 101 | 13 / 12 / 8 | −.83094 / −.02667 / +.33471 |
| Other marks 100 ms earlier | 942 / 206 / 189 | 50 / 21 / 18 | −.36642 / +.16843 / −.68323 |
| Other marks 100 ms later | 1,037 / 242 / 190 | 40 / 18 / 16 | −.32107 / +.13789 / −.68627 |

The timing shifts perturb the other stream separately relative to
each target, rebuilding links. They are sensitivity checks, not a
single clock calibration. The stricter timing filter retains only
existing paths passing all three steps. Its reversal in May is
another reason to avoid a general claim.

## Coverage and replay

[S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
and Diamant, DSWP annotations aab40e2. [S01](../SOURCES.md#s01-dominica-dialogues),
Sharma et al., Project CETI and DSWP catalogue 7228c8e for modal
date and clan only. [S04](../SOURCES.md#s04-may-recordings), Gubnitsky,
Mevorach, Gero, Gruber and Diamant, 27 launch worksheets. Keep
15 with both and only binary roles, dropping 12 with 275 series.
Exclude overlapping views and keep each date together. Other studies
use these same encounters. Rights and credit remain with the original
teams. Separate dataset terms are unclear. No source rows distributed.

The selected 172 recording keys supply 3,668 series and 20,684
reported clicks. Exclusions in order are 379 without recent P,
21 with unusable P, 13 with incomplete intervening histories, 1,812
without eligible A and 10 ties. All 1,433 retained returns across
107 keys have counts. The printed audit lists views, sheet selection,
spans and date exclusions. Gaps in marking cannot establish silence.
Single-recorder timestamps and local role annotations do not verify
sample timing, masking, direct arrivals, echoes, attachment, movement
or hearing. In particular, the May nonfocal role may combine animals.
No inference about individual communication or meaning follows.

Use Python 3.14.11 with xlrd 2.0.2. Set D to an external folder
containing the [27 S04 worksheets](README.md#other-recordings) under
S04, with exact paths in [inputs.sha256](inputs.sha256). The CSV
pins are in [audience-identity.sha256](audience-identity.sha256).
Run from the repository root. Downloads are only needed for missing
inputs. The main analysis has no dependency on the parent PR.

```sh
mkdir -p "$D/S01" "$D/retagged"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01/DominicaCodas.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged/codas.csv"
python -I experiments/count_convergence.py "$D" --rows > "$D/sync-results.txt"
grep -E '^(main |date |tail |audit |collapsed )' "$D/sync-results.txt"
```

For the separate check, use the [pinned parent code](https://github.com/embriodead/whales2human/tree/357d8a839080f2f2d3eef42e608bea48b3486fcc/experiments)
after inspection. Use an absolute D and a fresh external directory.
If that commit is absent locally, fetch the parent branch first.

```sh
git fetch https://github.com/embriodead/whales2human.git research/return-identity
mkdir -p "$D/sync-parent"
git archive 357d8a839080f2f2d3eef42e608bea48b3486fcc -- experiments/return_identity.py experiments/return_identity_transfer.py experiments/return_count.py experiments/inputs.sha256 experiments/audience-identity.sha256 | tar -x -C "$D/sync-parent"
(cd "$D/sync-parent" && python -m experiments.return_count "$D" --rows > "$D/sync-parent.txt")
python -I experiments/count_convergence_check.py "$D" "$D/sync-parent.txt" "$D/sync-results.txt"
```

Each row lists convention, step or path, view, recording, row
numbers including headers, counts and two excess scores. For steps
these are direction and partial approach. For paths they are total
and further progress. Expect 1,433 steps and 81 paths verified four
times. The second program reads the parent assignments, reconstructs
counts with Decimal, joins triples directly and enumerates the
continuations without grouping. The first draft of the checker tested
whether A was between P and B. The equality assertion caught it.
Correcting the checker to test B between P and A reproduced the
unchanged scorer exactly. Both programs were written by the same agent.
