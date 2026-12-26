# T-2687 · Does a delay carry across two later minke boings?

**The phase test was unsupported.** On the same studied Kauai detections, 443 boings were placed in 3,137 windows 10–30 s after a cue, compared with 666 in matched windows on the same receiver tracks. The two later phase contrasts were +5.35 s (95% interval +1.30 to +9.85) and +2.07 s (−2.84 to +7.17) per opportunity. The late control cycle had phase concentration 0.249 per opportunity, below the frozen minimum 0.45. The design could neither establish nor rule out a carry-forward delay under its own rule.

@SeiOkami with Codex · [#3028](https://github.com/DenisSergeevitch/whales2human/pull/3028) · [Frozen plan](plan.md) · [Prescore clarifications](pre-score.md) · [Parent study](../../theories/current/boing-answer.md) · [Recorder timing follow-up](../../theories/current/minke-then-bryde.md)

## Comparison

Every later window contributes, even if no call was placed. The phase sum uses the sine of the offset from a beat predicted from the five previous marks. Each row compares paired windows, averaged with equal weight across the reported number of UTC day groups. The early count columns are raw counts. Other contrasts below are exposed minus control. Intervals use 10,000 group bootstrap draws. The symmetric panel applies the more conservative competing-arrival guard to both opportunities, fixed before scoring. The last three rows are sensitivities.

| Panel | Matched pairs | Groups | Early calls exposed / control | Early count difference per opportunity | Later phase 1 (s) | Later phase 2 (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen primary | 3,137 | 85 | 443 / 666 | −0.055 (−0.095 to −0.019) | +5.35 (+1.30 to +9.85) | +2.07 (−2.84 to +7.17) |
| Symmetric competing-cue guard | 2,931 | 85 | 412 / 631 | −0.052 (−0.090 to −0.017) | +4.73 (+0.72 to +9.23) | +1.76 (−3.15 to +6.87) |
| Arrival still inside under timing and position bounds | 2,314 | 85 | 341 / 511 | −0.040 (−0.093 to +0.016) | +5.22 (+0.58 to +10.34) | +2.72 (−2.99 to +8.56) |
| No later competing placed cue, retrospective | 1,627 | 83 | 230 / 347 | −0.058 (−0.102 to −0.015) | +6.16 (+2.01 to +10.76) | +1.97 (−3.86 to +7.79) |
| Track lists calls through both window ends, retrospective | 3,026 | 85 | 429 / 646 | −0.056 (−0.095 to −0.020) | +5.15 (+1.11 to +9.63) | +2.04 (−2.91 to +7.15) |

Of 6,069 eligible forecast opportunities before the competing-cue guard, 2,103 failed that guard, 168 lacked a matched control and 661 fell inside a previous retained offer's exclusion span. The symmetric guard set aside 456 additional candidate offers before matching and de-duplication. In the primary panel there were 2,780 vs 2,771 placed boings in the first later cycle and 2,740 vs 2,779 in the second. The numbers of empty exposed/control windows were 375/390 and 445/437. Their weighted count contrasts were +0.007 (−0.032 to +0.043) and −0.007 (−0.063 to +0.046) calls per opportunity. Phase contrast 2 minus phase contrast 1 was −3.28 s (−7.71 to +0.89). Even after dropping the largest group of 250 pairs, the phase contrasts were +5.38 and +2.10 s. Across all leave-one-group-out runs they ranged from +4.39 to +5.78 s and +1.13 to +3.07 s.

| Winter starting | Groups | Pairs | Early count difference | Later phase 1 (s) | Later phase 2 (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2012 | 9 | 94 | −0.024 | +4.51 | −3.64 |
| 2013 | 14 | 234 | −0.073 | +12.96 | +7.84 |
| 2014 | 26 | 915 | −0.044 | +4.17 | −0.67 |
| 2015 | 17 | 629 | −0.036 | +1.17 | +0.19 |
| 2016 | 19 | 1,265 | −0.090 | +5.49 | +5.94 |

Control attendance exceeded the 0.80 floor in each later cycle (0.870 and 0.875). Control cosine concentration dropped from 0.459 to 0.249. All 200 repetitions in each of the four conditional simulation arms were unsupported under the frozen guard, both with and without the largest group. In particular the +20/+20 s plant passed 0/200 in each run, below the required 80%. The observed contrasts and intervals therefore cannot serve as a falsification of persistent phase displacement. The attendance counts cannot tell whether an unlisted mark is missing or no boing was emitted.

## Source and replay

The entire input is the spent [S2687M](../../SOURCES.md#s2687m-minke-whale-calls-off-kauai) v1.0.0 catalog of placed calls released by Regina Guazzo and the Naval Information Warfare Center Pacific, CC BY-NC 4.0. Credit Cameron R. Martin, Regina A. Guazzo, Tyler A. Helble, Gabriela C. Alongi, Ian N. Durbach, Stephen W. Martin, Brian M. Matsuyama and E. Elizabeth Henderson for the original work. The catalog has whole-second estimated emission times, no identity-verified tracks, no recording-effort flags and no sound. The raw table, positions, source timestamps and replay locators stay private. [Anonymous group means](groups.csv) contain no source rows.

From the repository root, with Python 3.11 and NumPy 1.26, point both programs to the same pinned input. Use a private path for the optional locator file.

```sh
python -I experiments/recheck-boing-return-phase/score.py BOINGS_CSV --audit PRIVATE_LOCATORS_JSON
python -I experiments/recheck-boing-return-phase/check.py BOINGS_CSV PRIVATE_LOCATORS_JSON
```

The second implementation independently rebuilt the catalog tracks from the source and recounted all accepted windows referenced by the private locators. It confirmed 3,137 pairs in 85 groups, 443 vs 666 early marks and both weighted phase contrasts to numerical precision. It checks the accepted-window arithmetic and history locators. Opportunity-search completeness and source attribution are unresolved.

To distinguish actual waiting from missed detections here, obtain uninterrupted recording effort with channel-level evidence for the omitted boings and a verified caller track through both later cycles. Verify in the comparison data that its late-cycle phase is sufficiently concentrated before testing a new bout.
