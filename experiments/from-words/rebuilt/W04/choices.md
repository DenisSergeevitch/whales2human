# Choices, fixed before any outcome was computed

What I had looked at: column layouts, row counts, clock offsets between tags, and the number of Dominica calls whose first three gaps qualify. No sharp/mild split and no seven-click rate had been computed.

1. **Eligible call.** gap1 >= 0.220, gap2 >= 0.220, 0.015 <= gap3 < 0.160 s, unrounded values. A fourth click must exist, which gap3 >= 0.015 ensures. No filter on clan, type or "NOISE" label.
2. **Sharp.** gap3 / mean(gap1, gap2) < 1/3 strictly; everything else eligible is mild.
3. **Reaches seven.** At least seven clicks, i.e. six or more positive gaps (count of non-zero gaps + 1), not exactly seven. The stated click count differs from this in only four rows, none in a year or row that matters.
4. **Peers.** For each sharp case, all mild calls of the same date and collection with max/min <= 1.15 for gap1 and for gap2 separately; keep the three smallest ln(g1/g1')^2 + ln(g2/g2')^2. One or two peers suffice; with none the case is unmatched. Peers may be reused by several sharp cases. Ties keep file order.
5. **matched_*.** matched_sharp = sharp cases with at least one peer; matched_seven = how many of these reach seven; matched_expected = sum of peers' fractions, rounded to two decimals after summing.
6. **Date.** Dominica: day in the tag number (sw090a and sw090b are one date). Older: `Date` parsed day first. Birth: one date. May: 20 and 23 May. Pacific and Galapagos: `date`. Pacific rows with a year only (36, New Zealand 1992) are kept as one date. Pacific `loc` is not used as "collection": the whole file is one collection.
7. **Dominica tags.** The file also holds later tags. Only the 13 listed tags are used.
8. **Dominica duplicates.** The words give no recipe. Tag clocks are aligned by the median start-time offset of calls with equal click count and all gaps within 2 ms. (sw106a/b and sw114a/b show no common event.) Two calls on different tags of a date are one event if starts agree within 0.15 s after alignment, click counts are equal and every gap agrees within 20 ms. One-to-one groups are collapsed to the copy on the alphabetically first tag. "Disputed" is read as: (a) a group with more than one call on the same tag, or (b) two partnerless calls on different tags whose starts agree within 0.05 s but whose click counts or gaps disagree. All calls in a disputed group are left out.
9. **Duplicates elsewhere.** Only the exclusions named in the task are applied (May 140b 19, 21, 26; 143a 8). Exact repeats of gap rows in Pacific and birth are kept.
10. **May sheets.** Gaps are differences of successive numeric arrival times from column five on, up to the first empty cell. Both focal and non-focal calls are used.
11. **Birth.** All `SegmentWhale` values and recordings are used, no de-duplication.
12. **Older years.** 2005 to 2012 inclusive.
