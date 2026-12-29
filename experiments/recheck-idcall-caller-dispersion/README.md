# Does coda dispersion link archival caller codes across dates?

2026-12-26 · @SeiOkami with Codex · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1c5d0505684b55950084649e43c544f22986238d/experiments/recheck-idcall-caller-dispersion/plan.md) · [Parent #3209](https://github.com/DenisSergeevitch/whales2human/pull/3209). Local analysis before public Draft.

**The registered comparison lacked coverage.** The six-call requirement left 2 of 16 date pairs, below the six-pair floor. One of the two favored the annotated pairing, and one tied. At the predeclared two-call minimum the date-pair score averaged 79.44% across the three panels, with 57.78% for timing-grid precision and 50% for chance. After matching the longest-gap position, seven date pairs were eligible and the score was 41.67%. That diagnostic has a different denominator. The broader score leaves within-type shape composition as a plausible explanation.

## Observed comparisons

The score gives half credit for ties and weights panels equally after averaging within panel. The two alternatives use the same four sets of calls, with the corresponding caller codes paired directly or swapped across dates. All 211 linked marks passed the source and duplicate checks. Each of the 11 dates has just one IDcall repertoire label in the parent roster, so zero date pairs support reading the two caller codes directly from IDcall.

| Calls per caller-day cell | Date pairs | Dates | Panels | Wins / ties / losses | Dispersion | Grid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| At least 6 | 2 | 4 | 2 | 1 / 1 / 0 | 75.00% | 50.00% |
| At least 2 | 16 | 11 | 3 | 7 / 8 / 1 | 79.44% | 57.78% |
| At least 2, same longest-gap position | 7 | 6 | 2 | 0 / 5 / 2 | 41.67% | 16.67% |

The two-call score ranges from 68.33% to 85.00% after deleting one date, and from 69.17% to 91.67% after deleting one panel. Deleting the most represented date gives 77.78%. Panel scores at that minimum were 55.00% on 10 pairs, 83.33% on three and 100.00% on three. The six-call score ranges from 50.00% to 100.00% after deleting one date. The longest-gap-position score ranges from 33.33% to 50.00%. Repeated dates and recurring caller codes link the comparisons.

## Calibration

All 200 draws were scored in each row. A planted difference enlarges deviations around the second pseudo-code's own center by a factor of 1.5 in centered log ratios. The null shuffles labels with the exact same counts and omits this transformation. The registered orientation benchmark was at least 160 planted draws and at most 40 null draws reaching 60%.

| Assay | Null mean | Planted mean | Null at 60% | Planted at 60% |
| --- | ---: | ---: | ---: | ---: |
| Matched, six-call minimum | 52.50% | 68.25% | 69 / 200 | 163 / 200 |
| Matched, two-call minimum | 51.19% | 67.66% | 50 / 200 | 146 / 200 |
| Watkins, 46 cells on 14 dates | 49.84% | 64.44% | 11 / 200 | 142 / 200 |
| Balearic, 25 cells on 13 dates | 50.14% | 73.37% | 31 / 200 | 192 / 200 |

The wide assays used 1,416 and 1,449 eligible rows, respectively. Watkins had 55 smaller cells. Balearic had 59 smaller cells and 19 repeated vectors removed from 1,570 rows on the admitted days. The injection moved the longest-gap position in 1,626 of 16,400 matched planted calls, 38,735 of 135,600 wide Watkins planted calls and 8,348 of 140,800 wide Balearic planted calls, counting calls again for each draw. The wide assay measures sensitivity to the specified artificial change. It supplies no new evidence about natural caller differences.

## Replay and limits

Use the Hersh et al. S19 v2 CSV, the historical S01 catalogue of Sharma et al., Project CETI and the Dominica Sperm Whale Project, and the S28V catalogue of Vachon et al. All pins are in the plan. [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) · [S01](../../SOURCES.md#s01-dominica-dialogues) · [S28V](../../SOURCES.md#s28v-caribbean-repertoires)

The parent replay requires openpyxl. The two experiment scripts use the Python 3 standard library. Run the pinned [parent scorer](https://github.com/SeiOkami/whales2human/blob/8fdd8e7a9386f684685a586146fd08f7b9e11044/experiments/recheck-idcall-caller-rank/score.py) offline with the three original inputs. Keep both JSON case files private.

```sh
python -I parent-score.py idcall.csv historical-codas.csv s28v.xlsx --file-order --cases linked-cases.json
python -I experiments/recheck-idcall-caller-dispersion/score.py idcall.csv historical-codas.csv linked-cases.json --cases private-cases.json
python -I experiments/recheck-idcall-caller-dispersion/check.py idcall.csv historical-codas.csv linked-cases.json private-cases.json
```

The parent replay regenerated the supplied crosswalk. The independent rational-arithmetic checker rebuilt all 16 comparisons from native rows and supplied labels, and checked the observed votes, aggregates, omissions and matched simulation tallies. The first input check found a line-ending description error in the plan. Its crosswalk hash `d51a5a8584944f22a26479412bc99c299a10980bfb2ba54cae6cdf34d9f75a17` is for CRLF bytes. The scorer hashes after normalizing CRLF to LF, yielding `beaf90d9239c1c24b07c1cb49a92c0bd1f97c2541835a85dadd5f1ea93ab9037`. No scientific rule changed.

The result applies to linked archival labels among the same reused observations. Caller localization and annotation error cannot be checked from this material. There is no continuous sound, recipient assignment or behavioral outcome in the test. An informative follow-up would use more pairs of dates with independently localized callers, sufficient same-form observations on both dates and repeated annotation to measure the timing contribution. IDcall has no stated separate dataset license and the article is CC BY-NC-ND. The repository carries original code and aggregates.

## Post-score sensitivity to Balearic repeat annotations

The later [repeat audit #3340](https://github.com/DenisSergeevitch/whales2human/pull/3340) supplied a second screen for the S19 Balearic calibration. Its [pinned S28M repeat table](https://github.com/sergey-nechaev/whales2human/blob/6ad2683c59afe8c18911ef6a83d16c36650ad932/experiments/mediterranean-repeats/repeats.csv) identifies second occurrences to remove. For a replay, load the byte-pinned S19 v2 input with `csv_records`, keep only rows where `recloc` is `BAL`, and use the original `DAYS["BAL"]` date set as the sole entry in `DAYS`. Call `wide_controls` on these rows, then call it again after removing BAL rows whose numeric `codanum` occurs as a second member in the repeat table. Keep the original date, validation, exact-vector deduplication and assay settings. Each call starts the original random seed. The BAL-only replay uses a different random stream from the original combined replay, which also shuffled Watkins cells between BAL iterations.

There were 25 matching BAL rows, all on admitted calibration dates. The extra screen removed six eligible calls (1,449 to 1,443), with 25 cells on 13 dates in both versions. Across 200 draws, the null mean moved from 50.64% to 50.32% and the planted mean from 72.59% to 73.09%. The number of draws at or above 60% went from 36 to 35 under the null and from 184 to 188 under the plant. Both versions satisfy the assay's calibration benchmark. This additional screen concerns the BAL synthetic control.

## Post-score caller order

Following [the review](https://github.com/DenisSergeevitch/whales2human/pull/3999#issuecomment-8123279910), we compared caller order on each date with the frozen median-distance vote. For order we use the mean of all pairwise L1 distances between normalized gap vectors within each caller-date cell. The same caller is wider on both dates in 12 of 16 pairs.

| Frozen vote | Same order | Opposite order |
| --- | ---: | ---: |
| Win | 7 | 0 |
| Tie | 5 | 3 |
| Loss | 0 | 1 |

The eight ties include five agreements and three disagreements in order. The median-distance matching cost ties when the intervals between the two caller dispersion values on each date do not overlap. Flipping the two caller labels together for each date across all pairs gives 168 of 2,048 assignments with at least 12 same-order pairs (one-sided p = 0.0820). This post-score check is descriptive and leaves the frozen vote unchanged. Holding the longest-gap position fixed retains seven pairs.

Replay with `python -I experiments/recheck-idcall-caller-dispersion/order.py idcall.csv historical-codas.csv linked-cases.json`. It uses the same private crosswalk and source inputs as the replay above.
