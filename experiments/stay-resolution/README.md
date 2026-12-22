# Conditional exchange after the largest date is removed

[T-1003 results](../../theories/current/stay-resolution.md) · [initial plan](plan.md)
· [serial-order stress](phase.md)

The only numerical inputs from the whales project are the published
date counts and comparator summaries in [#325](https://github.com/Takexito/whales2human/blob/5df2f1a7ea5b0746102fcf0ed15a5976083891c8/theories/failed/paired-stay.md)
and [#332](https://github.com/vezmenov/whales2human/blob/0458ddf307c9e3f7cc6d35d10ab4835204002f6e/theories/current/calf-stay.md).
Use the [#325 scoring rule](https://github.com/Takexito/whales2human/blob/5df2f1a7ea5b0746102fcf0ed15a5976083891c8/experiments/paired_stay.py)
for recipient cases. No raw pressure, positions, sound or timing data
are used here. No new matches or eligibility decisions. The examples
and distributions beyond those counts are synthetic. Do not combine
their cases with spent dates.

From the root, Python 3.12 standard library, no network or manual steps.

```sh
set -eu
P=experiments/stay-resolution
O=$(mktemp -d)
python3 -IB "$P/resolution.py" "$O"
python3 -IB "$P/check.py" "$O"
python3 -IB "$P/phase.py" "$O"
python3 -IB "$P/linear.py" "$O"
for file in bounds frontier chances rotations phase linear
do
  diff -u "$P/$file.csv" "$O/$file.csv"
done
```

Expect 12 cases and eight fast in the reported table, a maximum
of one placement after omitting the dominant date at those margins,
or three if fast counts could change. All direct permutation checks
must pass. [bounds.csv](bounds.csv) has the best reciprocal worst
tail at each sample size ignoring discordance. Minimum-size rows also
list every admissible date-size layout. [frontier.csv](frontier.csv)
gives one witness for each number of dates from two through seven.
Use a single non-descending cell per date with half fast (round up).
The code tests every deletion for the witnesses.

## Optional count check before outcomes

[screen.py](screen.py) accepts one count per date-specific recipient
tag and prior descent bit. The following dates and names are artificial.

```sh
python3 -IB experiments/stay-resolution/screen.py <<'CSV'
date,recipient_tag,descending,cases,fast
2000-01-01,a,0,4,2
2000-01-02,b,0,4,2
2000-01-03,c,0,4,2
2000-01-04,d,0,2,1
CSV
```

Expected worst one-error p after deletion 1/24 with score margin 3.
The original plan breaks ties by the earliest date. This script
also reports the stricter requirement of surviving any deletion.
Provide only complete counts from a fixed eligibility rule. Validate
coverage, timestamps, duplicates and assignment separately. Discarding
trips to optimize these checks would change the test. A repeated
animal under a different label does not become independent.

## Exact calculation

Let a cell have n cases and f fast openings. The number of distinct
label placements is C(n,f). With perfect answers only the original
placement scores as well. For one flipped fast answer the altered
positive set must be a subset of the permuted fast positions to tie
the observed single miss. There are n−f+1 choices. After flipping a
slow one there are f+1. Include only possible flips. Any mismatch in
another cell costs at least two additional errors. Multiply placement
counts across all cells to get M. Divide the largest tie count T by M
for the worst one-error p. If there are D disagreements with movement
and all sound predictions are right, the minimum score margin after
at most one wrong answer is D−2 min(D,1). These conditions are
necessary and sufficient for the specified tests under the stated
label experiments, separately on each retained panel.

### Why the minima are sharp

1. Enumerate all integer partitions of N into at least two date totals.
   Omit one largest date. For any given size of mixed cell, balancing
   the flags maximizes placements and minimizes the worst tie count.
   A pure cell can be replaced by singletons with identical factors.
2. For a proposed upper bound u on T, compute the largest product
   possible inside a date by trying each admissible first cell size k,
   multiplying C(k, floor(k/2)) by the best product on the remaining
   cases and taking the maximum. Empty product is one. Multiply date
   maxima, divide by u and maximize over integer u. This is exact
   for the reciprocal tail on the retained panel. The true maximum
   tie count of any partition occurs in the search. If a partition
   uses less than u it obtains at least this ratio at its actual T.
3. Ignoring full-panel and movement constraints can only help.
   Reciprocal values below 20 therefore prove impossibility.
   Recheck concrete attaining layouts against all conditions, including
   the movement margin. Perfect labels also give the universal p
   floor for arbitrary answers because the original placement always
   counts. The one-error result means any one reversal **from perfect**.
4. [check.py](check.py) independently counts equally good label
   words by direct bit differences for every one-cell size through
   14 and the listed multiple-date examples. [rotations.csv](rotations.csv)
   records the worst over full and any deleted date. Repeated periodic
   rotations are correctly weighted because each distinct word in
   a rotation orbit occurs equally often.

### Random composition and order

[chances.csv](chances.csv) averages all binomial flag counts per
equal-size date. Each date has one non-descending cell. Weight an
unordered sequence of counts by its multinomial number of date
orders and product of binomial counts, then apply the exact flag
probability. `first` removes the earliest tied date and `any` checks
all deletions. This measures the chance of an arithmetic opportunity,
without observing any responses.

[phase.py](phase.py) holds both margins at n/2. In a date with j
shared positive positions, sound has 2j hits and movement n/2.
For uniform permutations the reference histogram for j has counts
C(n/2,j)². For circular exchange enumerate shifts, including zero.
Under independent phases, fix the cue phase by symmetry and count
all possible response phases. A copied phase adds a specified point
mass to exact alignment. For uniform scattered labels enumerate
all balanced words, reducing only by equivalent cue rotations with
multiplicity. Convolve score histograms across dates. Track the first
date separately to require the **same** realization to pass both
tests. [phase.csv](phase.csv) gives exact fractions and rounded
probabilities. A separate literal word enumeration agreed on all
40 initial and joint probabilities. This is a finite enumeration,
with no random draws or fitted parameters.

For two dates of twelve, let j₁ and j₂ be the intersections of fast
and stay positions. Uniform exchange requires j₂≥5 and j₁+j₂≥9.
The per-date weights for j=0,…,6 are (1,36,225,400,225,36,1) when
scattered and (1,2,2,2,2,2,1) for independent run phases. Summing
the products over the seven passing pairs gives 103/8712 and 17/144.

[linear.py](linear.py) separately enumerates balanced binary strings
without wrapping. A word with c changes in n positions has probability
proportional to q^(n−1−c) × (1−q)^c for the stated symmetric law.
Group cue words by c to form an exact conditional reference. Weight
each cue and outcome word by its own mass for independent draws.
With copying, weight the cue once. Repeat the same joint gate as
above. The input q is specified before conditioning on balance.
[linear.csv](linear.csv) includes exact fractions. The final two
columns are rounded. No independence across overlapping stays or
specific transition law is asserted in the actual tags.
