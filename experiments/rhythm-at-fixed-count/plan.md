# Does the latest opening help when the returning role keeps its count?

27 December 2026 - @ivanbaluta - exploratory plan before scoring

On the same seven Dominica dates as [T-1887](../../theories/current/uneven-return.md),
an older opening could beat the intervening one for unsigned unevenness.
If the returning role B tracks the **latest** relative length of the middle
gap, that opening should beat an earlier one even when the two suggest
opposite changes and B keeps its own click count.

[T-697](../../theories/failed/rhythm-bend.md) tested the presence of a start
and a reversal. Here the cue has a signed magnitude. This differs from
[third-gap shape](../../theories/failed/return-shape.md), [slope](../../theories/current/coda-contour-contagion.md)
and [four-gap alternation](https://github.com/DenisSergeevitch/whales2human/pull/3653).
See [shared rhythm](../../theories/current/shared-rhythm.md) and
[coda choice](../../theories/current/coda-choice-summary.md).
We already studied [count retention](../../theories/current/retained-count.md)
on these annotations, read published results and checked input headers,
hashes and inventory. No reserved test, training, tuning or new encounters.

## Data and split

Use [T-3092's three files, hashes and reader](../count-roles/plan.md#inputs-and-split).
Verify all hashes before parsing. Dominica Sperm Whale Project recordings,
Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment)
for marks, Sharma et al. with Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues)
for sections and @lemonleks [S3092L](../../SOURCES.md#s3092l-cross-tag-links)
for provisional links. Separate table terms unclear. Keep files outside Git.
Use T-3092's fixed single view per date. Other views only flag disputes.
All views, reannotations and movement records stay together by date.
The same animals could occur on multiple dates.

Tag, number of labelled rows, first and last starts in tag seconds
(rounded out). Ranges describe marks, not continuous coverage.
Last column is the suspected release flag in seconds on the selected view.

| Date | Selected | Other views | Flag |
| --- | --- | --- | ---: |
| 2014-04-16 | 106a 105 10000-31398 | 106b 68 26934-27711 | 30655 |
| 2014-04-24 | 114b 50 3535-21879 | 114a 1 24044-24045 | 23390 |
| 2014-04-29 | 119a 95 1975-4507 | 119b 94 105-2637 | 33470 |
| 2015-03-02 | 061b 1270 126-25087 | none | 26830 |
| 2015-03-19 | 078a 182 408-9477 | 078b 14 1939-13223, 078c 58 697-21327 | 35600 |
| 2015-03-26 | 085a 427 53-22551 | none | 34260 |
| 2015-03-31 | 090b 295 3273-32285 | 090a 333 607-33735 | 32485 |

## Freeze the openings

Use [the reviewed parser](../count-roles/audit.py), header line 1.
B = Focal 1.0, other = 0.0, possibly pooled. Group by tag and REC,
restoring sw061b00 by the unique S01 section at equal decimal TsTo.
Use the tag map for dates. Order by TsTo then line. Use Python floats
in seconds. Four marked clicks give gaps x, y, z, each at least .015 s
to screen tiny gaps. Fourth time = start + sum of these three.

For consecutive B starts P and Q, use the first mark of Q as cutoff.
Require 0 < Q start - P start <= 30 s and P's fourth strictly before Q.
Within this section take two other-role openings.

- A starts strictly after P's fourth and reaches four strictly before Q.
- C starts at most 30 s before P and reaches four strictly before P.

Take the latest qualifying fourth in each window, breaking ties by higher
line. Never require a completed call to choose A or C. Use the same 30 s
local history scale as the count study, here timed from starts.
Record first losses in order (time, P, A, C). Freeze all four estimates
before examining Q's gaps. Conditional on the listed roles and sections,
later clicks cannot change these estimates. Check with altered tails.

For any opening let b = log(y / sqrt(x z)). It is zero for equal gaps
and for a constant ratio between successive gaps. Multiplying all gaps
by any tempo factor leaves it unchanged. Compare four estimates of
the value b(Q) that will be observed at click four.

- Repeat b(P).
- Move one quarter from b(P) towards zero, a smoother opening.
- Move one quarter from b(P) towards b(C), the earlier local pattern.
- Move one quarter from b(P) towards b(A), the proposed update.

Use the quarter weight of T-1887 without fitting. C checks whether a
nearby example would do as well. Zero checks shrinkage. Only for scoring,
require a usable Q opening then equal literal counts P and Q. Report both
losses. This retrospective subset cannot be selected at Q onset.

## Score and try to break it

Mean absolute error within date, then equal weight per contributing date.
Tabulate all errors, wins, losses and ties against each alternative,
counts of distinct rows, prefix clicks and sections, individual locators
and each date deletion. Treat absolute error differences within 1e-12
as ties for the tally. Calls can recur. Date deletions show influence,
not independent intervals.

Check these subsets separately without replacing any cue.

1. Opposing predictions, (b(A) - b(P)) times (b(C) - b(P)) < 0.
   Count which direction Q moved, including exact ties.
2. A has a different count from P. Separately hold C and A to the
   same exact count and identical nonempty guy_coda_type string.
   These are retrospective repertoire checks.
3. Keep only the first use of each row, greedily by Q start then line
   within date. Skip a quartet if any of its four rows was already kept.
4. For a strict screen require complete gaps throughout all four calls,
   each >= .015 s, ends before flag minus 30 s, no S3092L row, no disputed
   B (same count and stored length on another tag that day with every gap
   within .002 s, strict), and full ends strictly before the next start
   in C,P,A,Q. Require no other nonfocal start between A and Q.
   Report first failures. End = start + sum of all gaps.

Also check whether *any* positive weight up to one could beat repeating P
under squared loss, a diagnostic on these same returns. For d = b(A)-b(P)
and r = b(Q)-b(P), report equal-date means of d*r and d*d. Gain at weight w
is 2w mean(d*r) - w^2 mean(d*d). No fitted weight or new primary score.

Require 5% lower primary error than each alternative (T-1887 scale),
at least three dates and a positive advantage against all three after
each date deletion and in the opposing and strict samples. A loss or
a shortfall on the full set retires this rule on these data. Empty
comparisons, too few dates or failed guards after a primary pass leave
it unresolved. Report all results even on failure.

## Limits and verification

This audit can resolve whether recency helps these marked forecasts.
It cannot measure power to rule out a listener response or pass a
translation check. [Known faults](../../tools/known-faults.md) include
restarted role numbers, loudness labels, echoes and shared clicks.
Use no animal IDs, IPI or cross-clock timing. The skipped seconds on
078c affect no forecast clock. Omitting 2 March removes both reported
[missing clicks](../../theories/current/ending-sound.md). Missing
annotations do not imply silence. Direct arrivals, filtering delay,
sampling precision, drift, attachment, source separation, shared activity
and movement are unverified. No claim of hearing or physical order.

Run `python -I experiments/rhythm-at-fixed-count/run.py DATA --cases`
with Python 3.12 and the three linked files. Rebuild the key comparison
independently from the CSVs before reporting.

## After scoring - 27 December 2026

The latest opening lost to P and C on 129 returns but won on the
74 strict returns. The independent check already found that omitting
16 April, with just one strict return, left only a 0.48% gain over P.
Show every strict date and deletion. Score the original rows again on
the dates represented in the strict set to separate losing a date from
selection within dates. Also show errors before conditioning on Q's
final count (all usable Q openings). These descriptive checks use
the frozen estimates and cannot rescue the primary prediction.
