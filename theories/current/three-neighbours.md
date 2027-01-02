# Three dates agree with each other for 479 of 565 Gulf rhythm matches

T-5934 · [#5934](https://github.com/DenisSergeevitch/whales2human/pull/5934) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/1c797b5e14d0b20da54ba5c6e04dc0a8e3730447/experiments/three-neighbours/plan.md) · [Analysis](../../experiments/three-neighbours/analysis.py) · [Output](../../experiments/three-neighbours/result.txt) · Related [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738), [#5885](https://github.com/DenisSergeevitch/whales2human/pull/5885), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722)

**Of 565 unsure Gulf rows with three clear matches on other dates, 479 admit three witnesses that also match one another. Among fragments of long trains the count is 30 of 40.**

A donor can resemble the target but differ from another donor by nearly twice the matching radius. The question concerns internal consistency of a neighbourhood. Geography was tested separately in #5885.

We recover the #5738 count from the two Gulf lists. Of 7,623 rows, 2,181 fail the grade or length rules, leaving 2,740 clear donors, 2,242 unsure targets and 460 pieces of a row. For each target take the same length and a root mean square log-gap difference below .06. G0043 admits three clear examples on three other days with all six pairwise distances below .06. G0045 has the three supporting dates but no such trio.

| Distinct units required | Unsure targets with three matches | Also mutually similar | Same two counts for pieces |
| --- | ---: | ---: | ---: |
| Days | 565 | 479 | 40 and 30 |
| Consecutive-day blocks | 554 | 462 | 39 and 29 |

The day rule meets the proposed four-in-five minimum by the narrowest margin. Dropping the block starting 23 December 2018 leaves 368 of 460. On the stricter block rule it leaves 352 of 448. Here every consecutive date in the input joins its neighbour. The blocks in #5885 joined dates connected by recordings crossing midnight, so its 565 initial block matches had a different condition.

## Scope and check

A scalar log-ratio search by date confirms the graph calculation. Dropping one block leaves 80.00–86.21% retained among surviving matches. Grouping all consecutive dates cuts the worst omission to 78.57%. Many targets can use the same witnesses, and even long trains can pass.

**Next test.** Check the audio blind to the score for matched targets that do and do not admit a mutually similar trio, holding count and pace fixed.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Checked whether the three dates behind [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) Gulf rhythm matches also agree pairwise. Related work [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [#5885](https://github.com/DenisSergeevitch/whales2human/pull/5885) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722).

Run `python3 -I experiments/three-neighbours/analysis.py` from the repository root (Python 3.11+ with NumPy). Compare with [the checked output](../../experiments/three-neighbours/result.txt) and [the plan](../../experiments/three-neighbours/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
