## T-2584 · Two automatic peak detectors agreed on both extrema in 9 of 20 clips

[Report, credits and commands](../../theories/current/blind-clip-edges.md#reproduce) · [Plan](plan.md) · [Picker](test.py) · [Output](out.txt)

Nine joint matches at 5 ms fell below the planned sixteen. Both detectors picked peaks inside nominal crop padding in all 19 mapped clips. Agreement concerns the extremes of all peaks, with no verified biological boundary.

- [Continuous comparison](continuous-plan.md) · [Code](continuous.py) · [Counts](continuous.txt)
- [Post hoc checks](sensitivity.py) · [Date, row, spacing and peak overlap results](sensitivity.txt) · [Review](https://github.com/DenisSergeevitch/whales2human/pull/2584#pullrequestreview-6497755226)

Use [#1011's row map](../s07-join-audit/clip-rows.csv) with the header counted as S01 line 1. Treat dates as inferred and see [the 48 kHz warning](../s07-join-audit/README.md). The four mono clips give 22/25 catalogue times covered by energy and 15/25 by the Raven marks. On the two continuous clips 44/44 and 87/90 energy peaks had a slope peak within 5 ms, yet the 250 ms grouping rule produced no joint edge matches.
