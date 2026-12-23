# Does overlap lengthen the same gap in the next coda?

Exploratory work by @ildarshidullin-png with OpenAI Codex.
Related work includes [T02](../../theories/current/shared-rhythm.md) and [T-11](../../theories/failed/overlap.md).

**Timing.** This is a public copy of the test specified locally
before scoring. The outcomes were already known when this branch
was created. This copy isolates one question and updates links
and attribution. No new holdout or public preregistration is claimed.

This extends T02 to a particular gap.
[PR 97](https://github.com/DenisSergeevitch/whales2human/pull/97) and
[PR 247](https://github.com/DenisSergeevitch/whales2human/pull/247) concerned
whole patterns. A repeat can reflect habit. A gap that grows specifically
where another voice crossed the last series would be more informative.

Before scoring I saw file schemas, example first rows, prior work on these
recordings and the May tag disputes. All these recordings are reused.
There is no new blind confirmation.

## Clock and eligibility

1. Reconstruct marked arrivals from [S19A](../../SOURCES.md#s19a-retagged-deployment)
   in one primary tag per development date (106a, 114b, 119b, 061b, 078a,
   085a, 090a). Keep recording names separate. For a descriptive replay
   of this identical rule on the later, spent dates take the alphabetically
   first tag per date. Separately run the 27 nonduplicate
   [S04](../../SOURCES.md#s04-may-recordings) files. Use all available
   other views including May b19/21/26 only to screen assignments.
2. B is the tag wearer's focal label. At the annotated end of a B coda C
   use its first three gaps and those of the immediately previous B coda P,
   completed within 10 s before C began. Use positive complete series with
   at least four marks. Require an other-label A click during C within
   **4–25 ms** of B click k in positions 2, 3 or 4. Select the closest
   eligible pair, breaking ties by earlier k then A time. Reject the
   center if any A mark during C is closer than 4 ms to any C mark.
   This guard addresses shared impulses. The 25 ms window follows the
   proximity scale in [PR 22](https://github.com/DenisSergeevitch/whales2human/pull/22).
3. Score only the first following B coda N in the same recording with
   onset strictly after C ends and within 10 s. Count overlapping starts,
   missing follow-up, missing k and incomplete comparison positions
   separately. Unknown marks do not imply silence. If any of P, C or N
   matches a focal credit on another tag that day, exclude it. Match on
   equal count and all gaps within 2 ms. Also exclude when A matches
   any of P, C or N by that rule. Report a stricter subset with a
   counterpart for A on another tag credited to its wearer, plus C
   marked nonfocal there. These are retrospective quality checks. A row
   match cannot by itself establish identity, direct paths or receipt.
   A near arrival at the tag need not have obscured B's own click.
   The coda boundary is annotated retrospectively, so this is a
   conditional shape comparison.

## Score and safeguards

- Baselines for the three next intervals are the position-specific
  average of P and C and the corresponding C gap alone. Forecast a
  **5 ms** lengthening only before k (a fixed small perturbation).
  Measure reduction of absolute error in ms on k against each baseline.
  Within each date average all eligible centers, then weight dates equally.
  Report misses by row and a greedy disjoint subset, removing reuse of
  P, C, A or N within that subset.
- Compare the same adjustment against the P/C average one position to
  the right (wrap 4 to 2) and the other position. This cyclic shift of
  A's projected location preserves each exposed call and its local pace.
  As a timing control also shift all other arrivals by 50 ms cyclically
  within C and repeat the location rule, reporting its support. Check
  whether the same gain already existed from P to C at k.
- Demand at least 20 eligible centers over at least three dates per
  sample. Require positive gains against both baselines, larger gains
  than either adjacent position and the past control, and positive gain
  against the P/C average on every date omission. If coverage suffices
  but the mean correction loses or a competing position or past gain
  matches it, retire the fixed rule. Smaller samples or instability are
  inconclusive. Require support in the stricter subset and independent
  recordings for a biological interpretation. Print all comparisons
  even when the floor fails. No tuning on later outcomes.
- The script will accept paths for S19A, the S04 worksheets and the
  three extra overlapping sheets. A separate recount will check scoring
  from the row locators. The next decisive data would be new synchronized
  recordings with source positions known without using gap patterns.

## Additional audit after seeing the results

Keep the original annotation-only analysis. Also check the
[release limits](../listener.py) with their 30 s safety margin on
all four series wherever supplied. On the May replay omit disputed
worksheets sw140b_Coda_27 and sw143a_Coda_8 as in
[the earlier screen](../masked.py). The review identified two
late development cases and three May cases in sheet 27. The
direction of the sensitivity was known when adding this note.
These checks cannot establish identity or rescue the forecast.
