# How early could the type of a cue be distinguished in the 26 switches?

2 January 2027 · @weals-theater with OpenAI Codex · T-5543 exploratory measurement audit

[@rashevskiivv's 26 switches](../../theories/failed/own-last-type.md)
include 14 apparent adoptions of the immediately preceding type and 12
moves away from a shared type. I know those labels, the printed gaps and
[the selection problem](../coherent-dialogues/direction.md). A negative
gap rules out receiving a complete series first on a direct recorder
clock. It does not rule out an informative opening. [#5694](../../theories/current/fast-entries.md)
timed early parts of rapid series. Here I ask if **a classifier with
no access to the unarrived gaps** can already identify the printed
five-click type among four candidates on these exact switches. See
[coda choice](../../theories/current/coda-choice-summary.md).

## Data and fixed sample

Use [S01](../../SOURCES.md#s01-dominica-dialogues) at
7228c8eed2cc27ddd23b74c51aeccec9d762389e, DSWP fieldwork, Project
CETI, Sharma, Gero and colleagues. Check SHA-256:

```text
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45  DominicaCodas.csv
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  sperm-whale-dialogues.csv
30b9a4890805f8e1a09cb9d495aae01da2180a31ddb7091a89320c5cc907eb54  experiments/own-last-type/cases.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  tools/coda-pairs.csv
```

Keep all [cases](../own-last-type/cases.csv) exactly once. H = own_last,
A = first, Y = second (S01 dialogue file line, header 1). Check H,A,Y in
one REC prefix before underscore, in onset order, with roles H=Y and
A different, A and Y five clicks and reconstructed A end-to-Y gap
within .0051 s of the printed gap. Retain cases only as published label
changes. No attempt to regenerate [the label model](../own-last-type/plan.md).
Mark the two classes separately. Repeat excluding triples touching
dialogues second views in [#3074](../../tools/coda-pairs.md) (click_twice
or else larger line), lines 110,471,556,1085,1408,1671,1672,1685,2641,
2744,3219,3514,52,129 or sw106a after 30625 s.
All 2014–16 dates are spent, including overlapping S19A. Keep days by
case date with all simultaneous tags. No claims about independent
whales or about a biological null. Roles reset within files, clicks
can be shared, and movement, path, completeness and arrival at another
animal remain unknown. A single clock per example, no offset or drift
correction. The large sw133a offset cancels within tag.

## Frozen decoder and diagnostic

1. Train on EC1 rows in DominicaCodas with date year 2005–2012 inclusive
   (last four characters), nClicks=5, CodaType in {1+1+3, 2+3, 5R1, 5R2},
   four finite gaps of at least .015 seconds, and no extra positive gap.
   Each training annotation gets unit weight. Nothing after 2012 trains
   the decoder. Report dates and class counts. For each length k=1..4,
   use the first k log gaps. Independently in each coordinate subtract
   the overall training mean and divide by training population SD. Return
   the class with nearest class mean by squared Euclidean distance.
   No class prior. Abstain at an exact tie, invalid observed gap (<.015
   or not finite), empty prefix or missing class. The decoder knows
   this is a four-class test, not that another click must arrive.
2. Use only complete A gaps ending strictly before Y onset. Sum the
   printed decimal intervals, no use of stored duration, future gaps,
   clock time remaining to Y, type or H as features. Compare the decoded
   A type to **first_type**, not Y. For the same panel report the full
   four-gap score and the score of always taking the commonest training
   class (alphabetical first if tied). Separate overlapping cases
   (fewer than four visible) and show all line numbers, outcomes and
   date counts. Count abstentions as misses. Perturb every later gap
   upward and require no visible forecast change.
3. Primary: among 14 adoptions, does this reader retain at least 80%
   of the cases it could classify on the full call? Count joint hits
   over full hits. Require a strict majority of overlapping adoptions
   also correctly identified by the partial reader. Both conditions
   must hold overall and after dropping each test date separately.
   With no full hits or no overlaps abstain. Fail if either condition
   fails in the full panel, otherwise unresolved on failed deletions.
   These are operational margins for preserving four in five readable
   signals and showing success on overlaps. Also require the same test
   with a .100 s head start (stop the prefix .100 s earlier, retain
   original overlap membership) as a separate sensitivity, not a
   reaction-time estimate. Report whether the majority prior suffices.
   Recheck by direct centroid distances in original log coordinates.
   Compare all 12 departures under identical rules for specificity.
   A correct reading cannot establish a response or even a second source.
   There is no progress or replication claim.

Use Python 3.12 standard library from the repository root with DATA
containing the two original CSV files.

```sh
python3 -IB experiments/before-switch/analysis.py DATA
```
