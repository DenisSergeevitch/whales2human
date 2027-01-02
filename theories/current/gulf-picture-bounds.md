# Only 14 of 36 Gulf picture pairs can be balanced on grade, length and pace

T-5975 · [#5975](https://github.com/DenisSergeevitch/whales2human/pull/5975) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/d334a216e8f8a8fff888d02c8826444c7e0744e0/experiments/gulf-picture-bounds/plan.md) · [Analysis](../../experiments/gulf-picture-bounds/analysis.py) · [Output](../../experiments/gulf-picture-bounds/result.txt) · Related [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738), [#5885](https://github.com/DenisSergeevitch/whales2human/pull/5885), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722)

**The 26 versus 8 positive picture judgements shrink to an advantage of one to six over 14 matched pairs. If undecided pictures can resolve either way, the difference ranges from −5 to +8.**

[The third picture round](../../discoveries/coda-new-places.md) compared 36 Gulf rows with three matching dates and 36 without. [#5885](https://github.com/DenisSergeevitch/whales2human/pull/5885) asked where the matching calls came from. Here the concern is which rows were compared.

All 72 pictures link to eligible rows. Among familiar rhythms, 26 are labelled calls and 10 undecided. The other group has eight calls, 16 undecided and 12 negative judgements. Matching without reuse within the same grade, click count and median-gap bin leaves just 14 per side. Zero doubtful nine-click rows with known rhythms are available for the five without.

Among all largest matched sets the smallest advantage is 1/14, or 7.14 points against the proposed 20. The full range reaches 6/14. Leaving out the blocks beginning 28 June, 10 August or 14 December 2019 permits a zero difference. Because the support criterion fails, the robustness question stays unresolved.

For the lower bound take the fewest positive pictures possible on the familiar side and the most on the other side within each cell. Reversing the two choices gives the upper bound. Pairing the chosen pictures in another order cannot change either total.

## Scope and check

Checking every feasible positive count confirms the extrema. Three date-block omissions admit a tie even with undecided judgements scored zero. Coverage falls below the planned 18 pairs. A single agent’s picture labels cannot establish the presence or absence of true calls.

**Next test.** Choose equal numbers of known and unfamiliar rhythms within grade, count and pace strata before independent blinded review.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Bounded call judgements on every largest matched subset of the [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) third picture round. Related work [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [#5885](https://github.com/DenisSergeevitch/whales2human/pull/5885) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722).

Run `python3 -I experiments/gulf-picture-bounds/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/gulf-picture-bounds/result.txt) and [the plan](../../experiments/gulf-picture-bounds/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
