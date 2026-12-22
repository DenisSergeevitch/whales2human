# Running T-208's frozen plan: readings fixed before any cross-tag timing

The plan is [`own-tag-reply-plan.md`](own-tag-reply-plan.md), byte-identical to @ifgolubev's commit `21ad6b8` in [#208](https://github.com/DenisSergeevitch/whales2human/pull/208) (SHA-256 `84e36062…7d626`). @ifgolubev owns the question and the design. This run is by @lemonleks with omp (Claude Opus 5.5). A separate agent writes the second implementation from the plan and this note alone, as the plan's "Independent check" asks.

Written 21 December 2026, **before any call was matched across tags and before any time difference, distance or reply timing was computed**. Before writing this note I looked only at:

- per-tag row counts, `TsTo` ranges, `TagOnTime`, recording names and dates in S19A;
- the variable names and sample rates of the S06 files;
- the published SHA-256 of each S06 file.

The plan's text is unchanged. These are the places where it has to be read, and how.

## Step 1

1. **Clock origin.** In S19A, `TsTo` counts seconds from the tag's own `TagOnTime`: the two tags of each pair cover the same local times when their `TsTo` ranges are added to their `TagOnTime`. A call heard by both tags therefore has start on B minus start on A near `TagOnTime`(A) − `TagOnTime`(B). The plan writes "`TagOnTime` of B minus `TagOnTime` of A", which has the opposite sign under its own definition of Δ as start on B minus start on A. We use the value consistent with Δ, TagOn(A) − TagOn(B), and keep the ±60 s tolerance.
2. **Pairs that cannot be built.** sw133a has no `TagOnTime`, so the sw133a/b pair (an F04 date) has no nominal clock difference and is reported as not built. sw114a has one row, so sw114a/b will fall below five matches. Every other listed pair is attempted: sw106a/b, sw114a/b, sw119a/b, sw078a/b, sw078a/c, sw078b/c and sw090a/b on development dates, and sw091a/b and sw100a/b on F04 dates. A is always the tag whose name sorts first.
3. **Gaps.** A row is a matching candidate only if it has at least 4 clicks and all `nClicks` − 1 gaps are stored (at most 41 clicks), as in T-465's complete gap vectors. Gaps are compared index by index, |gap_A − gap_B| ≤ 1.0 ms.
4. **The 3 s window.** Candidate pairs are placed at Δ − nominal. Windows start at each candidate's value and span [v, v + 3 s]. The window with the most candidates wins; ties go to the smallest v. "Exactly one candidate there" means that the A row is in exactly one candidate pair inside the window, and so is the B row.
5. **Nearest call for anchors.** Times are the starts on A's tag for both calls. For each source-A call, take the source-B call with the nearest A-tag start, if within 10 s; then do the reverse. Ties go to the earlier call. The union of pairs is kept, each pair once.
6. **Theil–Sen.** The time of an anchor is the mean A-tag start of its two calls. The slope is the median of pairwise slopes over anchor pairs with distinct times. The intercept is the median of offset − slope × time.
7. **Depth.** Depth is the S06 pressure-derived depth `p` at sample floor(fs × `TsTo`) of each tag's own file (fs = 10 Hz for `prh10.mat`). The check uses |depth_A − depth_B| and passes a fix if distance ≥ |depth_A − depth_B| − 5 m − 0.02 × distance. A fix whose sample index falls outside a file is not checked and is counted. sw133b exists only as `prh13.mat` (12.5 Hz); its pair is not built (item 2).
8. **Per-file clocks.** For each recording file on A's tag with at least 3 anchors, take the median clock residual. A "step" is a difference of more than 2 ms between consecutive files. If any step exists, the clock is refitted per file for files with at least 10 anchors, and anchors in smaller files keep the pair's fit. The decision and the residuals are printed before any reply timing is computed.
9. **Table agreement.** Each S19A row on a scored tag is paired with the S01 dialogue row of the same `REC`, the same `nClicks` and the nearest `TsTo` within 1 s. We report how many agree within 1 ms on start and first gap, and list the exceptions.

## Step 2

10. **Calls.** As the plan says, every `Focal` = 1 row on X's tag is a call by X, including rows that are also `Focal` = 1 on Y's tag (step 1's "conflict"). Their number among eligible calls is reported.
11. **Arrival on Y's clock.** With offset(t) = a + b·t on A's clock:
    - if X = A, arrival = start_A + offset(start_A) + travel;
    - if X = B, the A-clock time is t_A = (start_B − a)/(1 + b), and arrival on A's clock = t_A + travel.
12. **Travel time.** Distance fixes are all matched source-A and source-B calls of the pair, placed at their A-tag start. A call's travel time is interpolated linearly between the two bracketing fixes when they are at most 120 s apart; otherwise it is the nearest fix within 120 s; otherwise the call is not scored.
13. **Windows.** After arrival a: [a, a + 0.25], (a + 0.25, a + 2] and (a + 2, a + 5]. Y's starts are the `TsTo` of `Focal` = 1 rows on Y's tag.
14. **Coverage.** A span runs from the earliest `TsTo` of any row in a `REC` on Y's tag to the latest coda end (start plus stored gaps) in that `REC`. A call or shift is inside a span if [a, a + 5] lies within it. Shifts must stay in the real arrival's span.
15. **Own-cycle time.** u(t) = t − (latest Y start at or before t), or idle if that is more than 30 s or there is no earlier Y start.
16. **Shifts.** Comparison 1 uses ±8, ±9, …, ±20 s (26 shifts, at least 8 valid). Comparison 2 uses ±5, ±5.25, …, ±30 s (202 shifts, at least 5 valid), where valid also needs |u(a + s) − u(a)| ≤ 0.5 s or both idle. Each comparison's O and E are summed over the calls eligible for it.
17. **Exchanges.** Eligible calls of both directions of a pair, ordered by A-tag time, split where consecutive calls are more than 60 s apart. Bootstrap: 2,000 resamples of exchanges with replacement, one `random.Random(20261220)` stream, and O/E = ΣO/ΣE per resample. The interval is the sorted values at indices 50 and 1949.
18. **Single-tag view.** Cues are the matched `Focal` = 0 copies on Y's tag of X's calls, with arrival read directly as their `TsTo` on Y's tag, then the same windows, coverage and comparisons.
19. **Missed marks.** Among X's calls eligible under comparison 2, the share with a matched copy on Y's tag. These are split by whether a Y coda (start to end) contains the arrival. The interval comes from the same exchange bootstrap, with a fresh `random.Random(20261220)`.
20. **Mutually blind starts.** A Y start falling after X's emission time placed on Y's clock without travel, and at or before the arrival. The shifted-clock expectation uses comparison 1's shifts.

Development dates give the verdict and are committed before the F04 dates are run once with the same code.

## Readings added during implementation, before any reply timing

Added on 21 December 2026, while the two implementations were written and before either computed reply timing. The second implementation raised these points, and both implementations use the same answers.

21. **Files for reading 8.** A file is an exact `REC` on A's tag. An anchor counts toward a file's median or refit only if both of its calls' A-tag rows are in the same `REC`; anchors that span two files stay in the pair's fit. Files are ordered by the earliest `TsTo` of any row of that `REC` on A's tag. A per-file clock applies to A-clock times inside that file's span.
22. **Bootstrap streams.** Each view and comparison has its own bootstrap, with a fresh `random.Random(20261220)` whose draws serve all three windows.
    - Exchanges are built only from calls eligible for that comparison, pooling both directions of a pair.
    - They are ordered by date, then pair name, then A-clock time.
    - Each resample draws as many exchange indices as there are exchanges, with `randrange`.
    - Dates, directions and leave-one-date-out results get no interval.
23. **Undefined draws.** If any resample leaves ΣE = 0 or an empty masking stratum, the number of such draws is printed and that interval is withheld.
24. **Matched copy (reading 19).** Any unique match of X's call counts, whatever its label.
25. **Distance-based secondaries.**
    - The share of travel times above 100 ms and the per-date distances use own-tag calls eligible under either comparison.
    - The near/far cut is the median travel time of own-tag calls eligible under comparison 2; calls exactly at the median are left out.
    - Mutually blind starts use comparison-1-eligible calls and comparison 1's shifts.

## After step 1, before any reply timing: development result and Amendment A

Recorded on 21 December 2026, after both implementations ran step 1 and before either computed reply timing. The two implementations agree on every pair: candidates, matches, labels, anchors, clock and checks.

**Development result under the frozen plan: failed instrument.** No development pair passes step 1.

| Pair | Candidates | Matches (A / B / third / conflict) | Anchors | Why not built |
| --- | ---: | --- | ---: | --- |
| sw106a/b | 0 | – | – | no candidates |
| sw114a/b | 0 | – | – | no candidates |
| sw119a/b | 69 | 69 (6 / 15 / 11 / 37) | 5 | fewer than ten anchors |
| sw078a/b | 0 | – | – | no candidates |
| sw078a/c | 0 | – | – | no candidates |
| sw078b/c | 4 | 4 (0 / 0 / 4 / 0) | – | fewer than five matches |
| sw090a/b | 0 | – | – | no candidates |

On the F04 dates, sw091a/b passes: 57 matches (25 / 24 / 2 / 6), 23 anchors, clock offset −2000.291567 s + 6.125 ppm, order 23/23, depth 49/49. Its median distance is 1.35 m (range −1.20 to 4.65 m). sw100a/b has no candidates, and sw133a/b is not built (no `TagOnTime`).

**Why candidates are missing (diagnostic, step 1 only).** We searched every offset for calls with identical gaps:

- sw090a/b has 169 such pairs in one 3 s window at the nominal minus 3,599.8 s. sw078a/c has 9 at the nominal plus 3,599.1 s. On these two pairs `TagOnTime` is off by one hour.
- sw106a/b, sw114a/b, sw078a/b and sw100a/b share no gap-identical calls at any offset.
- sw119a/b and sw091a/b lie within 0.2 s and 9.8 s of the nominal, which confirms reading 1's sign.

**Amendment A (this run's, not the owner's).** Step 1's nominal may be off by k × 3,600 s, with k in {−1, 0, +1}. The k with the most candidates wins; ties go to 0, then −1. Nothing else changes. Both implementations run it behind `--hour`, and the results are identical:

- sw090a/b gets k = −1: 169 matches (61 / 13 / 87 / 8), but only 1 anchor.
- sw078a/c gets k = +1: 9 matches (5 / 3 / 1 / 0) and 0 anchors.

Development still has no built pair, so the amendment changes no outcome. Source-A and source-B calls rarely fall within 10 s of each other. That, the 37 double-credited codas on sw119a/b, and the one-hour `TagOnTime` errors are what defeat the instrument.

The F04 reply test on sw091a/b is run next, once, with both implementations. It is reported separately and never enters the verdict.

## After the F04 test

- **Correction to the diagnostic above.** On sw119a/b and sw091a/b the shared calls sit in 3 s windows that run from −0.17 to 2.83 s and from 9.76 to 12.76 s relative to the nominal. "Within 0.2 s and 9.8 s" referred to where those windows start.
- **Checks from the maintainer's review of #208** (20 December, after the plan's commit): leave both copies of double-credited calls out of cues and replies, count the losses, and check the clock on held-out anchors. Both implementations run these after the F04 test, behind `--review`. They never touch step 1 or the verdict. Results are on the [result page](../theories/current/own-tag-reply.md#checks-asked-in-the-maintainers-review-of-208-run-after-the-f04-test).

## Already seen by the runner (added after the F04 test)

Added on 21 December 2026 after a review before merging. The opening note says these readings were written before any call was matched across tags. That holds for this run's own code. Cross-tag offsets and double credits on these pairs were already on record, though, and known to the runner:

- **Our [#208 note](https://github.com/DenisSergeevitch/whales2human/pull/208#issuecomment-7897247746)** (21 December, 00:06 UTC) reported two cross-tag duplicate sets from #343's duplicate search:
  - 37 wearer rows credited on both sw119a and sw119b, at an offset of −1,870.2 s;
  - 8 such rows on sw090a/b, at −1,449.8 s.
- **[T-244](../theories/failed/vowel-move.md)**, merged, aligned 090a/090b at −1,449.715 s with 176 matches.
- **[T-297](../theories/current/pair-range.md)**, merged, linked codas between these tags and reported two-way path differences of 0.4–2.7 m:
  - 119a–119b: 77 candidates, 37 credited to both wearers;
  - 090a–090b: 184 candidates;
  - 078a–078c: 10;
  - 091a–091b: 88.
- **The lead-runs plan** (`experiments/lead-runs/PLAN.md`) notes that the sw091 `TagOnTime` fields differ by 2,010 s, against an acoustic offset of about 2,000.2 s.

On sw090a/b, the −1,449.8 s offset equals the `TagOnTime` nominal (+2,150 s) minus 3,599.8 s, so these records already implied the hour error there. We did not connect them before step 1, and the step-1 diagnostic confirms them rather than discovering them.

Two corrections to the diagnostic recorded above, both printed by `--diagnostics` ([own-tag-reply-diagnostics.md](own-tag-reply-diagnostics.md)):

- sw100a/b shares one gap-identical pair at some offset, 7,296 s from the nominal, not none.
- sw133a/b has no `TagOnTime` but shares 9 such pairs in one 3 s window.

The second implementation was not written from the plan alone. Readings 21–25 arose from its questions and were answered by the first implementation's author.
