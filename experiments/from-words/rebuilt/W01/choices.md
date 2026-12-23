# Choices, written before any figure was computed

1. **Which peers are "similar calls".** Primary: peers must themselves be *eligible* (rule 1 and the 30-60 ms median test), because a starting pace is defined only through that rule, and must have reached the click at which the forecast is made. Other: any call passing rule 1, whatever its median.
2. **Not yet crossed.** At forecast click k a peer must have a click k and every gap ending at clicks 9..k must be below 100 ms. This includes the gap ending at k itself, since at that moment it is already known. Other: only gaps ending before k.
3. **Starting pace** = the median chosen in rule 2 (with the shift when a leading gap is at least 100 ms).
4. **Elapsed time** = first click to click k. Limits (100 ms, 10 ms) are inclusive.
5. **Peer order.** Score = |elapsed difference| + 4 x |pace difference|, smallest first; ties by file order. Up to three taken; expectation = fraction of those taken with at most two clicks after k. One peer is enough to be matched. The call itself is excluded. Peers need not have made a forecast later.
6. **Same date and collection.** Collection = data file. Primary for Pacific: `date` only. Other: `date` and `loc` together.
7. **Partial Pacific dates** (year only): the string in `date` is used as one date. Other: leave them out.
8. **Gaps.** Values over 5 are read as milliseconds (one Dominica value, 6.95, whose row duration confirms it). A sequence ends at the first 0/empty gap. Three short birth rows have a zero inside; they have under nine clicks either way.
9. **Boundaries** (15, 30, 60, 100, 230 ms) are inclusive as written, with a 1e-9 s tolerance for floating point.
10. **Duplicates.** All sequences of the date and collection, before eligibility, in file order (May: sorted file names). A sequence is dropped if a kept one of equal length from another tag that day has every gap within less than 2 ms. Applied to Dominica and May only. Duplicates are removed from peers too. Other: no duplicate removal.
11. **Median of six** = mean of the two middle gaps (usual definition).
12. **Eligible** counts are after duplicate removal; `no_forecast` = eligible calls with no gap of at least 100 ms from the one ending at click nine onward.
13. **Fewer than nine clicks** = not eligible. Calls that end exactly at click nine count.
14. **Dates for Dominica** come from the tag (sw106a and sw106b are one date); in Dominica each tag is one recorder.
15. **Equal-date figures**: mean over matched dates of each date's correct share, and of each date's mean expectation, times 100. A date favours the forecast if its correct share exceeds its mean expectation (tie within 1e-9).
16. **May**: rows with click times from column five; numbers of `sw140b` 19, 21, 26 left out.
17. **Galapagos** and Pacific are used as given; both focal and non-focal May calls are used.
