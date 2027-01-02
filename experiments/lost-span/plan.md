# Can one missing interval erase the perfect arrival-order score?

@weals-theater with OpenAI Codex · 2 January 2027 · exploratory, before interval searches

[#3029](../../theories/current/pulse-after-arrival-order.md) recovered 80/80 and 8/8 two-reference links from local click times. [#3440](../../theories/current/lag-aliases.md) removed one click to study the best offset of a known pair. [#3288](../../theories/failed/gap-order-links.md) shuffled short gaps. Here remove a **contiguous interval on one channel**, shared by every query and reference using it in that minute. Can a short loss switch which train wins? Do not change the original roster or recompute the detector. These are counterfactual missing timestamps in an export. The detector itself might lose an entire train.

## Fixed roster and materials

Reuse the complete [#3029 eligibility and order rules](../recheck-pulse-after-arrival-order/plan.md) from @SeiOkami, following @Serouce’s [#2942](../two-array-links/plan.md) and [#2956](../pace-on-new-nights/plan.md). [S09](../../SOURCES.md#s09-whalesonic), Rychen et al., ETH Zürich WhaleSonic v1.0, CC BY 4.0, derived exports by @gulldan and @Serouce. SHA256 under experiments/ below.

- who-clicks/voices.csv.gz eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1
- who-clicks/decisive-A.csv.gz bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1
- who-clicks/decisive-B.csv.gz 821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33
- who-clicks/delays.csv.gz c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5
- who-clicks/development.csv.gz 18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5
- pace-on-new-nights/arrivals.csv 5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57

First panel covers 38 screened evenings from 21 November through 15 December 2023 and 29 December through 10 January 2024. Second uses 30 selected minutes from 17–28 December 2023. Group by UTC evening with midnight joined. Shared season, devices and possibly animals. No claim about identity, location, absence or a listener. B3 moved, the original bearing filter is part of selection only.

For a non-echo train A and B (share <0.3) require ≥8 equal timestamps on central C, at least half of each list, and no other opposite row sharing ≥3 with either. In each direction the reference and its closest eligible same-site rival need local quality ≥2, pulse spacing >5.75 ms and ≥0.100 ms apart, bearings ≥3° apart and ≤2 common C timestamps. Require C on all three. Break rival ties by table line. No C time or spacing used to rank. Reproduce the directed choices and their perfect scores, or stop for audit.

## Frozen challenge

1. Use only A1 and B1 lists, in exact tenths of milliseconds. Rank by the largest ordered one-to-one match count over lags ±3 s within ±40 ms, divided by the larger current list size. A tie or any of three empty lists counts as a miss. Include exported times slightly outside the minute.
2. For each minute choose A1 **or** B1 and any closed time interval of width ≤10 s, or none. Remove all timestamps in that interval on the selected side across all its local lists. This is one common choice for both directions, maximizing lost decisions with full knowledge of labels. Enumerate every nonempty deletion by its first and last deleted timestamp in the union. Distinct minute exports are separate. Reoptimize lags and denominators after every cut. Compare the worst total with the intact scores and with separately targeted cuts for each directed choice. Report a minimizing interval and misses per affected minute, plus the shortest possible loss causing any miss.
3. The published pace rule scored 68/80 and 8/8. Predict the minimum with one shared 10 s cut per minute keeps **at least 75%** on both panels, including after dropping each contributing evening separately. Show margins against the intact pace counts for context. Repeat at 1, 5 and 20 s, distinguish strict rival wins, ties and empty lists in the chosen worst cases, and show a limit of one 10 s cut per evening. These sensitivities cannot rescue a failed expectation.
4. Precompute possible match edges at lag interval entry points. Check order and one-use constraints even on close detections. Verify each selected loss with a separate direct lag search. Check the interval optimization by independent enumeration on toy panels with shared timestamps, ties, a beneficial deletion and a competition for one possible partner. A single outage per minute is a stress test, no estimate of how often reception fails.

Run `python3 -IB experiments/lost-span/analysis.py` with Python 3.12 and the standard library.
