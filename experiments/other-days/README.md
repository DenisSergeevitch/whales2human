# Can another day pass the dive timing test?

T-2648 · [#4619](https://github.com/DenisSergeevitch/whales2human/pull/4619) · @ivanbaluta · 29 December 2026 · exploratory
· [Plan before scoring](plan.md) · [Replay](#replay)

**Timing alone can link recordings a year apart.** In the planned 2016 controls, ten of 45 files matched at least 60% of their marks. None beat both alternatives by the required 20 percentage points. One passed with a time shift alone. In a [post hoc check](#a-different-year-passes-the-main-test), one of 41 files from 2015 passed even with the main search. Checking the date rejected every false pass. The four original timing links survived.

## The recording that almost passed

A boat on 16 May 2016 and a tag on 13 May cannot have recorded the same event if both dates are right. Yet control file 37 matched the first dive on `sw16_134a`, starting 295 s into the tag record. Its 33 retained marks span 37.557 s. Compare the best of eleven dives with the next dive and with the best score from reversing the order of the boat gaps and searching all eleven dives again.

| Search | Best / 33 | Next dive | Reversed | Lead over stronger rival | Timing alone |
| --- | ---: | ---: | ---: | ---: | --- |
| Fit scale and shift, 30 ms | 23 | 17 | 17 | 6/33 = 18.18% | Fail |
| Fit scale and shift, 15 ms | 18 | 14 | 13 | 4/33 = 12.12% | Fail |
| Shift alone, 30 ms | 22 | 15 | 15 | 7/33 = 21.21% | **Pass** |

The main fit needed a lead of seven and got six. Removing the scale search cost the winner one hit and its rivals two each. **A smaller search can admit a false match** because the decision also depends on how well the alternatives fit. This is the closest main miss under the [planned ranking](plan.md#repeat-the-search-before-checking-dates).

The shift-only match includes 13 consecutive marks. After scoring we also printed runs for rejected fits. File 37 has **22 consecutive marks** in its rejected main fit, as many as two of the four original passes. The same counts hold when intervening original marks break a run. A long run by itself is weak evidence here.

## What the date would have hidden

We reused the [#4616 search](https://github.com/DenisSergeevitch/whales2human/pull/4616). For each boat file we compared the first 180 s from its first mark with the first ten minutes of each of seven dives on 12 May and four on 13 May. The dives compete regardless of date. The hit threshold is 60% of the retained boat marks. Timing additionally requires a lead of at least 20 percentage points over **each** alternative. The full rule then checks the day and requires the first mark within 120 s of the camera-based prediction.

| Boat files | Search | At least 60% | Timing alone | Also day and clock |
| --- | --- | ---: | ---: | ---: |
| 12-13 May | Main | 5/12 | 4/12 | 4/12 |
| Other days | Main | 10/45 | 0/45 | 0/45 |
| 12-13 May | 15 ms | 5/12 | 4/12 | 4/12 |
| Other days | 15 ms | 1/45 | 0/45 | 0/45 |
| 12-13 May | Shift alone | 3/12 | 1/12 | 1/12 |
| Other days | Shift alone | 4/45 | 1/45 | 0/45 |

The last column has to be zero on other days. The test of accidental alignment is the preceding column. The 12-13 May files are a reference group with **unknown** true matches. Four passes do not measure sensitivity.

### Short recordings

All ten other-day files reaching 60% at 30 ms had fewer than 48 marks. Chronological indices within that group are 6, 8, 17, 18, 20, 23, 26, 28, 37 and 41. Only 26 reached 60% at 15 ms. With shift alone the four were 18, 26, 37 and 41.

| Group and retained length | Eligible | Main hits at least 60% | Main timing passes | 15 ms passes | Shift-only passes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Other days, below 48 | 18 | 10 | 0 | 0 | 1 |
| Other days, 48 or more | 27 | 0 | 0 | 0 | 0 |
| Reference, below 48 | 3 | 2 | 1 | 1 | 1 |
| Reference, 48 or more | 9 | 3 | 3 | 3 | 0 |

The [movement comparison](../../discoveries/click-imprint.md) needs 48 consecutive clicks. We never required 48 to count a timing pass. The unequal length mix limits comparisons between the groups.

### What survived on the original days?

| Reference file | Tag, dive | Retained | Main hits | Next / reversed | Longest run, main / 15 ms | Shift alone |
| --- | --- | ---: | ---: | --- | --- | --- |
| 3 | 133a, 3 | 75 | 66 | 32 / 36 | 22 / 22 | Fail |
| 7 | 133a, 6 | 47 | 38 | 23 / 27 | 8 / 7 | Pass, run 8 |
| 8 | 134a, 2 | 155 | 101 | 55 / 54 | 22 / 22 | Fail |
| 12 | 134a, 4 | 192 | 146 | 61 / 60 | 31 / 31 | Fail |

Kept and original runs agree for all passing fits. Reference file 10 reached 16/22 in the main search but the next dive and reversed gaps both gave 15. Reference file 6 still failed at 58/110 for dive 5 on 133a.

## How much can ten days show?

| Boat day in 2016 | Eligible | Main hits at least 60% | Main timing passes |
| --- | ---: | ---: | ---: |
| 8 April | 2 | 0 | 0 |
| 22 April | 7 | 2 | 0 |
| 26 April | 4 | 0 | 0 |
| 30 April | 4 | 1 | 0 |
| 2 May | 4 | 2 | 0 |
| 3 May | 1 | 0 | 0 |
| 4 May | 2 | 1 | 0 |
| 14 May | 4 | 2 | 0 |
| 15 May | 6 | 0 | 0 |
| 16 May | 11 | 2 | 0 |
| **12 May, reference** | **7** | **2** | **2** |
| **13 May, reference** | **5** | **3** | **2** |

At 30 and 15 ms the equal-day mean timing pass rate was zero on other days under every one-day omission. The two reference dates averaged 34.29% (one date left, 28.57-40%). With shift alone, one of eleven files on 16 May passed. Other days averaged 0.91% including 16 May (omissions 0-1.01%). Only reference file 7 on 12 May passed, giving 7.14% across the two reference days (omissions 0-14.29%).

Even under the simplifying assumption of ten independent comparable days, zero days with a pass gives a one-sided 95% upper bound of **25.89%** on the chance of at least one pass per day. All searches reused the same two tag dates and some animals may recur. Day sizes varied from one to eleven. We cannot infer an error probability for any individual link, or for competing whales recorded on the same day.

## A different year passes the main test

[@YevgeniyMovsesov's review](https://github.com/DenisSergeevitch/whales2human/pull/4619#pullrequestreview-6545216585) suggested two controls after the original results were known. I reproduced both. They reuse the same eleven May 2016 tag dives. The planned 0/45 applies only to the 2016 controls.

**A boat file from 10 April 2015 passed against a tag from 12 May 2016.** File 44 in [#4620](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md) has 28 marks over 26.585 s. Its best fit was dive 5 on 133a (13703 s). At 30 ms it scored **24/28 against 17 and 18**, clearing the required six-hit lead exactly. The longest consecutive run was one. At 15 ms the fit fell to 16/28 against 13 and 15. With shift alone it passed again, 23/28 against 17 and 16. The date check rejects it every time.

| Post hoc control | Search | At least 60% | Both margins | Also day and clock |
| --- | --- | ---: | ---: | ---: |
| 2015 files | Main | 8/41 | 1/41 | 0/41 |
| | 15 ms | 2/41 | 0/41 | 0/41 |
| | Shift alone | 3/41 | 2/41 | 0/41 |
| 25-mark blocks | Main | 102/115 | 2/115 | 0/115 |
| | 15 ms | 47/115 | 0/115 | 0/115 |
| | Shift alone | 89/115 | 2/115 | 0/115 |

**Files.** Apply the [same selection](plan.md#separate-the-boat-dates) to 2015, numbering all 46 names by time and subtracting three hours as in #4620. Files 1, 2, 17, 24 and 32 failed the minimum of 20 marks spanning 20 s. This left 41 files on 15 of 17 dates. No date, midnight or shared-gap flags across either year. All eight files reaching 60% at 30 ms came from the 15 files with fewer than 48 marks. Only 10 April had a main pass (1/6). The equal-day mean was 1.11% (omit one date, 0-1.19%). File 38 on 8 April also passed with shift alone.

**Blocks.** Take the 41 controls from 2015 and 45 from 2016. From the first retained mark in each file, cut consecutive groups of 25 without overlap. Drop incomplete tails. Of 245 complete blocks, 130 spanned less than 20 s. Discard these without moving the boundaries. Refit each remaining block against all dives. The 48 blocks from 2015 and 67 from 2016 reuse 71 files on 22 dates. The two main passes came from the first block of 2016 controls 20 and 37 (2 and 16 May). They scored 19 against 14 and 14, and 22 against 14 and 13. At 15 ms both scored 16 against 12 and 11, one short of the five-hit margin. Neither full file passed at 30 ms. Taking just the first eligible block per file from the output still gives 2/71 main passes. Omitting one date at a time gives 1/108 to 2/102 blocks passing. Repeated blocks from one file share recording conditions.

**Implication.** For fewer than 48 retained marks, leave a main match unresolved unless the same dive also passes a full refit at 15 ms. The only short reference pass, file 7, keeps dive 6 on 133a (38/47 then 37/47). This precaution was chosen after seeing the results. Keep the date and clock checks. In a [different set of dives](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md#what-broke-when-we-changed-the-search), file 46 passed at 15 ms on the wrong day after failing at 30 ms. Neither tolerance establishes the caller.

## Coverage and limits

- [S120](../../SOURCES.md#s120-dominica-pulse-intervals) has 59 distinct first-click names for 2016. File 25 on 4 May had 19 marks in 16.455 s. Reference file 9 on 13 May had 30 in 17.710 s. Both fail the minimum of 20 marks spanning 20 s. Every day retained at least one file.
- All workbook days agreed with the filenames. No window crossed midnight and no eligible pair shared an exact run of 19 retained gaps. Jittered or partial copies can escape this check. We excluded the systematic protocol throughout because [T-772](../../theories/current/ipiclock.md) found shared marks.
- This is a control on the timing search. The four links still lack a key to the original paper's selections. A nearby animal, echo or repeated annotation could explain a shared train. No assignment of a caller, recipient or reaction follows.
- **Next check.** Use simultaneous competing tag lists on a different recording date with independent evidence about the source. Keep the date and clock checks. Do not promote a short series on hit fraction or a fixed-scale fit alone.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. Set `D` to an external directory containing `S120/IPI_dataset.xlsx` from the [pinned Project CETI release](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx) and `S429C/clall.txt` from the [click list instructions](../click-imprint/README.md#inputs-and-commands). See [source credits](../../SOURCES.md#s120-dominica-pulse-intervals) and the [plan](plan.md) for the selection and grid.

The [matcher](../five-dives/match.py) is unchanged from [#4616](https://github.com/ivanbaluta/whales2human/blob/a67a9ff81b9c0bf21d04b0f50bc1483ced81f8ff/experiments/five-dives/match.py). It checks the two original files and two repository tables against SHA-256. This run needs no photo workbook.

```sh
python3 -I experiments/other-days/test_check.py
python3 -I experiments/other-days/check.py "$D"
```

Expect seven tests. For the planned 2016 search, expect no shared pairs, two exclusions and `Decision: none observed`. The post hoc controls follow this decision. Block 0 denotes an entire eligible file window. Positive block numbers count from one before the span check. Expect 1/41 and 2/115 main timing passes. Neither control group has a pass at 15 ms. Each eligible row gives N, hits H, nearest rival A, reversed maximum R, the selected tag and dive start in seconds, scale step k, shift in 5 ms ticks, both decisions and both run lengths. For ties the program prints the first best dive and rejects the tie. Excluded rows give N and span in ms.

A separate program read the original sources, searched by FFT correlation and recounted individual pairs. It agreed on eligibility, flags, all 171 file and search combinations, winning fits, rival counts, decisions and runs. For the follow-up, an FFT search with direct pair counts agreed on all 123 file comparisons from 2015. A separate search by sorting pairwise time differences on the retained blocks reproduced all 1,035 best, next and reversed counts (115 blocks × three searches × three counts). These checks verify calculations on the same records.
