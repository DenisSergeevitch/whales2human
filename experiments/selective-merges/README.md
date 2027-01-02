# T-4120 · Selection and the repeated tails of sharp sevens

[Short account](../../theories/current/selective-merges.md) ·
[first plan](plan.md) · [mixture plan](mixture.md) · [proofs](proof.md)
· [#4120](https://github.com/DenisSergeevitch/whales2human/pull/4120)

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Repeat from original tables

At the repository root, set D to the local path of the S01 dialogue
CSV and R to the S19A retagged CSV. Keep the original file versions
in [plan.md](plan.md#units-data-and-versions). Use Python 3.12 with
assertions enabled. Only the standard library is needed.

```sh
E=experiments/selective-merges
B=tools/coda-pairs.csv
python -BI "$E/choose.py" "$D" "$R" "$B"
python -BI "$E/parts.py" "$D" "$R" "$B"
python -BI "$E/mixture.py" "$D" "$R" "$B"
python -BI "$E/verify.py" "$D" "$R" "$B"
```

[catalog.py](catalog.py) checks all three source digests.
[coverage.py](coverage.py) resolves development days and the affected
recording from the public [encounter register](../../tools/encounter-register.md)
and [fault list](../../tools/known-faults.md). The first plan fixes
the date split. [verify.py](verify.py) reads the tables again, builds
an independent graph of resources, computes exclusions by a different
bound and enumerates possible two-source partitions using intersections
of donor sets. It shares the public calendar reader. Codex wrote all
implementations. These are arithmetic checks on existing recordings.

## What was selected

W04 defines a sharp opening by the first three gaps. A “seven” here
means **at least** seven marked clicks. Take gaps 4 through 6 as the
tail. Compare a tail to another date, or on its own recorder to calls
beginning at least five minutes away. Score a pair by its largest
absolute log ratio of corresponding intervals. Let S be the median
distance to the nearest comparable tail. Lower S indicates closer
matches. The [original paper in this project](../../discoveries/fourth-click-tails.md)
by @makifag compared the 30 sharp hits to random sets, assigning
them to the observed layout. My new question gives an adversary
a choice of **which** constructed mergers to select.

| Reading | Sharp hits / openings | Mild hits / openings | S |
| --- | ---: | ---: | ---: |
| S01, #1289 | 30/63 | 18/368 | .08537302 |
| S01, #3074 | 30/62 | 18/363 | .08537302 |
| S19A, #3074 | 29/61 | 20/360 | .08419812 |

The original membership agrees under integer and published floating
point conventions. The newer list changes denominators. In S01 it
leaves the hits unchanged. S19A is another annotation of these same
encounters. Its denominators use the pair list here, unlike the
[earlier comparison](../../discoveries/fourth-click-dominica.md).
No cross-annotation pooling enters.

## A. Can a pure selection imitate the score?

Use mergers of observed neighbouring rows at their measured offsets
as in #1289. The 3,023 usable S01 calls give 69 constructed sharp
sevens and 66 after the original repeat filter. The 2,979 S19A calls
give 66 and 64. No constructed item enters twice. The first minimum
allows all pairs of items to compare. The second keeps actual
comparability and permits each connected component in
[#3074](../../tools/coda-pairs.md) to supply input **once**.
Both minima are attained. No random trial is involved.

| S01 | Targets | Pool | Observed S | Free minimum | Actual times and no reuse |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 30 | 66 | .08537 | .10136 | .11118 |
| Omit affected date only from targets | 12 | 66 | .09712 | .05347 | .05660 |
| Omit it on both sides | 12 | 31 | .09712 | .08965 | .11473 |
| All before the repeat filter | 30 | 69 | .08537 | .06276 | .11118 |

The affected date has known [missing marks](../../theories/current/ending-sound.md).
It carries 18 of 30 observed hits and 35 of the 66 constructed
examples. The original paper's reduced simulation retained the
whole candidate pool. Keeping that asymmetry permits an adversary
to beat S. Removing the date on both sides and respecting timing
and resources reverses that answer. The free comparison for the
full filtered pool excludes a pure selection even with looser
comparability than in the random simulation. With exact target
date quotas there is a shortage of at least one candidate in every
pure pool. [All scores](choose.txt) include S19A and each variant.

**Why the three discarded entries matter.** Adding just one back
makes matching possible in two of three cases in the free test.
All three share **both source components** with their retained
counterparts. Both S19A exclusions do too. Unconstrained repeated
views give cheap neighbours. Under the one-use rule, keeping those
views as additional **choices** leaves every substantive minimum
reported below unchanged. The 2 ms filter was inherited before
this calculation. The independently available component list lets
a reader impose one use before any tail comparison. It can still
miss links or connect different events.

## What if only some rows were merged?

I added this question after seeing the pure results. The picker can
now keep any original targets and fill the remaining places from
the constructed pool, under actual comparisons and one use per
component. The minimum number of original rows needed to reach the
observed S is shown below. The number in parentheses is the lower
bound from **supply alone**, ignoring both rhythm and conflicts.

| Sample | Size | No quota | Same totals by date | Also seven vs longer | Also exact mark count |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 | 30 | 4 (0) | 4 (1) | 14 (13) | 25 (22) |
| S19A | 29 | 4 (0) | 4 (1) | 13 (13) | 23 (21) |
| Either without affected date | 12 | 5 (0) | 5 (1) | 10 (5) | 12 (10) |

With date counts fixed, 4 original rows plus 26 constructed mergers
achieve .08004 in S01. With the extra seven-versus-longer constraint,
14 plus 16 achieve .07989. With the exact lengths, 25 plus 5
achieve .08537. Removing the affected date leaves a date-matched
witness using 5 plus 7 at .09395. Every witness and lower bound
is reproduced by [mixture.py](mixture.py), [output](mixture.txt)
and [verification](verify.txt). The proof gives the exact
[alternative exclusions](proof.md#3-a-second-exclusion-certificate).

The date-only result supplies a counterexample to inferring a
majority from S alone. The reversal with exact mark counts owes
much to coverage. No candidate retained in the S01 pool has exactly
seven marks, while 12 observed targets do. A merger in which a
click is lost, or a longer train is cut off, need not respect the
same counts. No number here estimates the frequency of real mergers.

## B. Allow a different relative offset

Partition the first seven clicks between two voices in all 56 ways
with at least two clicks each. Can both parts match prefixes of
distinct donor components from other dates, excluding all eligible
sevens from donors? A tolerance of 1.05 means that the larger gap
is at most 1.05 times the smaller at every assigned interval.
Different target rows may use the same donor.

| S01 reading | 1.02 | 1.05 | 1.10 | 1.15 | 1.20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sharp, 30 | 4 | 20 | 26 | 30 | 30 |
| Mild, 18 | 3 | 12 | 18 | 18 | 18 |
| Constructed, 66 | 23 | 57 | 66 | 66 | 66 |
| Sharp, 12 after omission | 1 | 3 | 12 | 12 | 12 |
| Mild, 11 after omission | 2 | 5 | 9 | 11 | 11 |
| Constructed, 31 after omission | 11 | 26 | 31 | 31 | 31 |

The prediction of **fewer than half** fitting at 1.05 failed. The
sharp fraction equals the mild fraction. The candidate library
fits 65/65 applicable controls exactly with their own dates back in.
One constructed example had only one mark from one part among the
first seven. The control demonstrates feasibility on constructed
examples. It gives no false-alarm rate for genuine single calls.

For sharp hits at 1.05 the date counts are 1/1, 9/18, 4/4, 3/3 and
3/4 in calendar order. Dropping one target date without changing
donors gives 61.5% to 91.7%. Omitting the affected day as targets
alone leaves 11/12. Also removing it from the **donor library**
leaves 3/12. The two questions must be kept separate. With S19A
the corresponding counts are 20/29, 11/12 and 3/12.

Requiring complete donors and a target of exactly seven marks
instead gives 1/12 on S01 at 1.05. There are no exactly-seven
constructed controls for this stricter test. No S01 sharp hit at
1.05 matched a single seven-mark prefix or a single six-mark prefix
after leaving one mark out. The two-part test has many more possible
fits and fewer constrained intervals. Its higher coverage need not
indicate two sources. [Full counts](parts.txt) include the additional
comparisons and S19A.

## Scope and credit

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) with
Project CETI and the Dominica Sperm Whale Project. [Assayag, Gero,
Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment)
on DSWP recordings. [Paired records](../../tools/coda-pairs.md)
by @lemonleks. The source ledger describes original terms and any
unclear dataset rights. Only original code and aggregate output
are included. The forecasts, random reference and scope limits of
[W04](../../discoveries/fourth-click.md) stay in place. These
calculations neither validate speakers nor identify a listener.
