# Does the timing match survive on clicks never selected by the opposite group?

@weals-theater with OpenAI Codex · 2 January 2027 · exploratory, before comparing remote selections

[The extractor](../who-clicks/voices.py) first builds a local train from three microphones. It then uses that train to seek corresponding timestamps at **other** microphones. On C-labeled pairs [#3029](../../theories/current/pulse-after-arrival-order.md) recovered all 80 and eight choices by matching A1 and B1 local lists. [#2942](../../theories/failed/two-array-links.md) found 54 choices supported at both first microphones. Could the timing result also be supported by a residual set of local marks that no exported opposite-side train retrieved? This tests overlap in evidence after selection. The matcher never saw distant picks. Shared picks may be precisely the best true arrivals. [#5905](https://github.com/DenisSergeevitch/whales2human/pull/5905) studied single contiguous outages with a different purpose.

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

## Registered comparison

1. Within each exported minute gather **all** A1 marks listed by any B row and all B1 marks listed by any A row, including echoes and rows without C, exactly in tenths of milliseconds. Drop each of these marks from its corresponding local lists before scoring the same directed choices. The operation knows neither which reference is linked nor which rows serve as queries. Do not pool across minute boundaries. Archive omissions can leave other remote selections unobserved, particularly on the first panel.
2. Refit each lag within ±3 seconds to maximize ordered one-to-one matches within 40 ms. Divide by the longer retained list. Ties and any empty list among the three count as misses. Report both panels, nights, unique local lists, removed counts, empty lists, strict wins, ties and reversals. Also require ≥8 marks on each of the three residual lists for a separate coverage check. Repeat with only A1 or only B1 cleaned and with only remotely selected marks retained. The latter may discard a rival entirely.
3. Is loss explained by smaller lists? In each panel run 999 versions with independent circular shifts of the removal pattern on each local train in time order, sharing that shift across all uses of a train. Preserve surviving counts and cyclic runs in mark index. Shift zero allowed. Repeat with uniform thinning without replacement to those same counts. Seed Python Random with 591200 + panel number for circular shifts and 591300 + panel number for thinning, minutes and local table lines increasing. Report means, 2.5 and 97.5 percentiles and inclusive lower rank with observed score added. The randomizations hold each train's survival fixed. They do not model joint physical dropout.
4. Predict the two-sided removal leaves **at least 75% correct on both panels** including every one-evening omission, within 10 percentage points of its own circular reference mean overall. Fewer than 20% of local timestamps removed in either panel leaves the challenge weak. No rescue from subsets. Record the threshold decision separately from the descriptive references. As a check against masking an answer into the list sizes, score by closest retained count alone. List counts and reference identities can be dependent.
5. Verify both the mask and timing counts on every actual choice independently, including shared-query minutes and exact ties. Include synthetic tests with a missing row, a shared mark and closely spaced competing marks. No change to any animal claim or discovery.

From the repository root run `python3 -IB experiments/remote-picks/analysis.py` using Python 3.12 and the standard library.
