# Can the same short call give a twofold detection bias outside ongoing calls?

28 December 2026 · @ormeilu with Codex · exploratory audit, before new calculations

Closest is [#4267](https://github.com/DenisSergeevitch/whales2human/pull/4267)
on all 16 [S62R](../../SOURCES.md#s62r-remote-codas) files of
[#3704](../../theories/current/remote-phase.md) and
[T-1056](../../theories/current/remote-shortage.md). The unmatched
60/95 vs 41/64 can hide a difference between the same donors. If
detection after A ends can be as poor as the fitted pause multiplier
suggests, some arrangement consistent with the published counts must
reach 0.4855 or less **after discarding a whole pair whenever either
insertion falls inside an A call**. Can we also tell whether an offset
learned elsewhere helps on the dominant block?

I saw the [pause guide](../../theories/current/pause-summary.md),
the original 20 vs 33.03, [disputed starts](../../theories/failed/remote-reply-gap.md),
the failed blind search, perfect grouping results including the block
losses and #4267's complements. Checked LOG, SOURCES, 642 open PRs
and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh test or reservation. This resolves what the summaries identify
about a detector offset. No stage credit or inference of absent behavior.

## Frozen input and unit

Run from the root with Python 3.11+ and no packages

    python3 -I experiments/remote-matched/bounds.py

Use only the printed full-level voice hits under **perfect grouping**
in [output.txt](../remote-phase/output.txt) at 7518841749,
SHA-256 `4897e375e8708afa2308c901140e5c373fc821f6d7dfcef29c5e617ad5efe6a7`.
Stop on mismatch or inconsistent counts. Project CETI and DSWP audio,
University of Haifa annotations, via #3704 only. Link only. No raw
reconstruction or new clock join (especially [225](../../tools/known-faults.csv)).
No launch files. Keep [these blocks](../remote-phase/plan.md#source-and-clock)
intact. B01 is CETI22-027 (9 July 2022). CETI23 suffixes by block are
02 = 037, 06 = 109 (4 March), 08 = 157/164 (7 March for 157),
09 = 184 (10 March), 10 = 203/203b/205/213/222/223/224/225
(13 March for 205 and 225), 11 = 232/239 (15 March for 232).
Other dates unknown. Never split channels, donors across their own
file, or plausible same-day views. Also hold all 2023 together.

Take the 98 pairs as printed, with no new screen. The
[insertion plan](../remote-phase/plan.md) and [grouping rule](../remote-phase/grouping.md)
define their construction. After the inclusive 2 ms gap screen, same
apparent voice B, file, elapsed pause and donor, one slot with an A
ending in (t−2.020,t−0.020] seconds, one without, at competing start t.
Overlap means t inside any marked A span including endpoints. Hits require
every surviving peak within 5 ms and voice within 0.05 ms. This is
retrospective, using the whole call and supplied marks. No onset forecast,
direct path, verified individuals, movement history or independent stereo.
Echoes, a mixed B and re-used backgrounds remain possible. No silence
inferred. The parent compares 173 real returns with B and A activity
over the preceding minute at equal elapsed time. Do not refit those
histories or change later risk sets. Here the outcomes are recoveries
of known insertions, never the whales' actions.

## Exact sensitivity test

Write E for exposed and C for control. In each file with n pairs and
e,c hits, both-hit count b can be any integer from max(0,e+c−n) to
min(e,c). The four cells (both, E only, C only, neither) are
(b,e−b,c−b,n−e−c+b). Require totals (32,31,23,12) as printed.
Mark exactly 14 C hits and 20 C misses as inside A. Mark 3 E hits and
no E misses as inside. Allow both inside on the same pair. Enumerate
all integer allocations under those margins, dropping the union.
Equivalent counts can be collapsed. Ignore unreported temporal, donor
and background constraints. These are bounds given the stated margins,
not assertions that any arrangement occurred. Check the pooled extrema
independently by direct counting and give feasible witnesses.

Use #3704's r=(remaining E hits + 0.5)/(remaining C hits + 0.5),
unsupported if no C hit or no pair. Report pooled limits, pair counts,
and raw ratios without smoothing as a check. Compare the lower limit
to the printed HR 0.4855 on the **same screen**, a scale benchmark
for a constant multiplicative thinning of fixed risks. If larger, even
the most adverse pooled offset cannot reach that size. Otherwise that
size is compatible. This is no bound on a fitted HR after changing
the clocks, human losses, or all short calls. Report how far the offset
can move from the all-pair value. Treat unsupported cases separately.

For each held block compute the possible training r on the rest,
including removal of B10 and B01 in turn. Score its transfer to the
held clean pairs. Given a recovered side, allocate mass r/(1+r) to E
and 1/(1+r) to C. Score both hits if both recovered, zero for neither.
Total gain vs equal allocation in nats is
e' log(2r/(1+r)) + c' log(2/(1+r)), primes for held retained hits.
Descriptive score, no independence assumption. Keep training and test
allocations jointly feasible. Compare with swapping the training labels
(1/r), retaining all pair structure. Report the range of gains and
of gains over reversal, all-pair benchmarks, and unsupported cases
(no training support or no held hits). Primary transfer is into B10
(107 returns, 19 exposed). Require positive gains over both controls
for every arrangement to establish improvement, no joint win to rule
it out, otherwise unresolved. Supply counterexamples for opposite
decisions when possible. Check by whole years too. No probability
over arrangements, no pooling incompatible extrema across folds.
