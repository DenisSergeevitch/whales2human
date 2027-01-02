# Turn judgements differ at 5 of 261 shared Gulf starts and 3 of 143 Pacific starts

T-5976 · [#5976](https://github.com/DenisSergeevitch/whales2human/pull/5976) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/55a3a80df8add6c87be2202ab3d0a584641da460/experiments/reader-intersection/plan.md) · [Analysis](../../experiments/reader-intersection/analysis.py) · [Output](../../experiments/reader-intersection/result.txt) · Related [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722), [#5801](https://github.com/DenisSergeevitch/whales2human/pull/5801)

**Two readers disagree on turn presence for 5/261 Gulf pairs and 3/143 Pacific pairs. With equal click counts, the discrepancies fall to 1/251 and 0/119.**

[#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808) found weaker evidence for a turn in the Pacific under an ungraded reader. Here we compare raw turn frequencies directly. The question is whether the readers give the same answer on a shared start. The excess over mixed gaps is a separate statistic.

| Sea | Clear catalogue | Ungraded list | Common, catalogue | Common, ungraded |
| --- | ---: | ---: | ---: | ---: |
| Gulf | 497/1,117 | 629/2,356 | 128/261 | 129/261 |
| Pacific Islands | 273/1,074 | 247/1,540 | 35/143 | 34/143 |

Using a unique match each way within 2 ms, the raw catalogue advantage falls from 17.80 points in the Gulf to −0.38 on shared starts and from 9.38 to 0.70 in the Pacific. The 10% disagreement ceiling holds on linked rows. Seven of eight disagreements involve unequal lengths. Gulf G0199 and line 220 in the other list illustrate the remaining disagreement despite equal counts.

The grade and length screen removed 3,882 and 3,058 catalogue rows. Among unmatched Gulf rows the rates are 369/856 and 500/2,095, and in the Pacific 238/931 and 213/1,397. Those sets include different coverage. The contrast thus cannot be attributed to timing errors on shared starts alone.

## Scope and check

Searching file times twice gives the same links. A one-second shift gives none in either sea. Single-block omissions leave disagreement at 1.55–2.13% and 1.44–2.54%. Most rows have no common start. The ungraded list omits recorder names. Coincident starts, sampling differences and selection for clear calls constrain the interpretation.

**Next test.** Draw complete shared files, run both readers without grading filters and adjudicate all unmatched and differing boundaries blind to the shape.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA Pacific Islands Fisheries Science Center) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Compared the two [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808) readers on common starts with the selection gap between their full lists. Related work [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5801](https://github.com/DenisSergeevitch/whales2human/pull/5801).

Run `python3 -I experiments/reader-intersection/analysis.py other-reader.csv` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/reader-intersection/result.txt) and [the plan](../../experiments/reader-intersection/plan.md). Supply the [pinned other-reader.csv](https://github.com/Tenischev/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/other-reader.csv) from #5808 as the single argument. All three checksums are verified. Adjacent calendar dates are joined within each sea. These selected recordings were previously analyzed and cannot identify callers or responses.
