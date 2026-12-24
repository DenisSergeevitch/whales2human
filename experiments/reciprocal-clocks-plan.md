# Does the apparent repeat gain survive one clock per tag?

@zelibobi4 with OpenAI Codex, 22 December 2026. Exploratory sensitivity
analysis of [T-810](../theories/failed/restart-repeat.md). I know the
nominal scores, ±20 s donor-only stresses, membership and raw rates.
No new recordings, reservations or claims of replication. Keep the
original retirement regardless of this test.

## Fixed question and competing explanations

After B has a marked feeding buzz in a minute preceded by two zero
minutes, use the earlier A minute to forecast a further B start in the
next minute. At B's boundary t use the last A minute ending at least
90 s before t. Test X = a marked start versus an explicit zero.
T-810's common-effect model M includes B's movement and history, A's
history, relative depth, lag and X. Keep its extra log(1.5) times
(X minus predicted X) on restart rows, all coefficients, training and
abstentions fixed. The proposed extra gain should stay positive with
one clock per tag. A rival is that slicing A into minutes and choosing
a buffer inside a shared feeding spell determines the sign.

Use the same pinned S148M and S160W files, hashes and baseline rules
as [the parent](restart-repeat-plan.md). Fit on 199a/b/c (18 July 2005),
182a/b (1 July 2017) and 186a/b (5 July 2017), using the 531 parent
cases. Test on 241a/b (29 August), 244a/245a (2 September), 255b/c
(12 September), 259a/b (16 September), all 2019. Keep overnight data
and opposite directions in the same encounter. No partial dates, other
annotations, double tags, 254a or 255d. Reuse includes #368, #495,
#549 and #810. Animal overlap across dates is unresolved. Use published
wearer labels, not inferred synchrony. No raw paths, received times or
drift bounds. A zero is not silence. Test annotated starts only.

## Decision and checks

Reconstruct eligibility before consulting future marks. Use integer
tenths of a second as in T-368. For each pair independently add d to
the first-listed tag clock and leave the other fixed, so the relative
shift of A is d in one direction and −d in the reverse. Enumerate
d from −20 to +20 s at 0.1 s spacing. This is a stress range, not a
clock estimate. Use only restart B targets valid across the whole
grid. Report losses from this intersection and missing follow-up by X.
If fewer than 80% of the original 173 survive, any pair has fewer
than 10 targets, or either X level is absent at nominal on any pair,
call the test inconclusive.

Primary statistic is mean M minus adjusted log loss, first within
pair, then equally over four pairs. Retire the robustness claim if the
minimum across all independent offset combinations is ≤0. Support
only this finite-grid robustness claim if strictly positive throughout.
Find extrema by summing pair extrema, report the smallest maximum
absolute offset that erases the gain if any, pair deletions and examples.
Never choose a replacement alignment by score. Separately test whether
the two necessary T-810 gates (≥1% saving and ≥3 pair wins) can ever
coexist at fixed weight. These are not sufficient for discovery.

Control: keep clocks nominal and vary the common minimum lead before
B's qualifying minute from 10 to 50 s in 0.1 s steps. Use actual lag
as model input. Compare against same-sign donor-only endpoint shifts
and the parent's within-direction/hour rotations. Report cue switches,
prior movement, initial baseline and edge sensitivity. Flip later
marks to test leakage. Independently rebuild extreme alignments by
forward scans and a second fit. Run python3 -IB experiments/reciprocal_clocks.py
DIR --cases for all misses at nominal and decisive offsets. Stop after
these checks. No change to a threshold or scientific claim after scoring.

## Diagnostic after the first grid

Minimum −.003459 vs +.006183 nominal, first nonpositive radius 6 s.
The minimizer includes exactly −6 s on 259. Check whether this depends
on equality at the inclusive boundary. Show ±0.1 s around that offset,
the whole 259-only range with the other clocks fixed, and a single
changed target. Compare with moving only the common minimum lead to
24 s. Report an example passing both performance gates as a stress
test only. Preserve the full signed-grid result.

## Tie diagnostic after checking 259 alone

Only −6.0 s on 259 alone erased the gain, unlike −6.1 and −5.9.
Recompute the minimum and maximum dropping, for each pair, every
offset with an exactly 90 s selected lag in either direction. This
tests whether the sign can change away from all grid ties. Show
whether the common lead control still reverses at 23.9 s. This
does not replace the inclusive grid or estimate actual offsets.

## Tag inventory

Minute starts in archive UTC to minute precision below
(truncated, inclusive first and last starts). Computation retains
tenths of seconds. Each row inherits its release, annotations and
digest from [S148M](../SOURCES.md#s148m-norwegian-minute-records)
or [S160W](../SOURCES.md#s160w-norway-2019-paired-tags). The baseline
column counts flagged rows before motion and acoustic exclusions.
All rows reuse T-810. No additional tags, excerpts or reannotations.

| Source | Tag | First UTC | Last UTC | Baseline / total | Group and split |
| --- | --- | --- | --- | ---: | --- |
| S148M | 199a | 2005-07-18 11:35 | 07-19 13:13 | 1539/1539 | 199 train |
| S148M | 199b | 2005-07-18 13:13 | 07-19 02:31 | 799/799 | 199 train |
| S148M | 199c | 2005-07-18 15:27 | 07-19 04:18 | 772/772 | 199 train |
| S148M | 182a | 2017-07-01 17:36 | 07-02 13:43 | 437/1208 | 182 train |
| S148M | 182b | 2017-07-01 17:36 | 07-02 05:58 | 281/743 | 182 train |
| S148M | 186a | 2017-07-05 19:00 | 07-06 11:43 | 811/1004 | 186 train |
| S148M | 186b | 2017-07-05 23:40 | 07-06 13:29 | 271/830 | 186 train |
| S160W | 241a | 2019-08-29 08:33 | 08-30 07:58 | 1074/1406 | 241 test |
| S160W | 241b | 2019-08-29 09:43 | 08-30 06:36 | 998/1254 | 241 test |
| S160W | 244a | 2019-09-01 19:20 | 09-03 05:54 | 1749/2075 | 245 test |
| S160W | 245a | 2019-09-02 19:23 | 09-03 08:15 | 601/773 | 245 test |
| S160W | 255b | 2019-09-12 07:11 | 09-13 00:49 | 854/1059 | 255 test |
| S160W | 255c | 2019-09-12 08:04 | 09-12 16:15 | 473/492 | 255 test |
| S160W | 259a | 2019-09-16 09:25 | 09-16 15:27 | 241/363 | 259 test |
| S160W | 259b | 2019-09-16 10:28 | 09-17 08:59 | 1115/1352 | 259 test |
