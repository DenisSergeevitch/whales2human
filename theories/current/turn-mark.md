# A 0.5 ms move of one click preserves at least 439 of 497 Gulf turns and 239 of 273 Pacific turns

T-5931 · [#5931](https://github.com/DenisSergeevitch/whales2human/pull/5931) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/14000ff602ec9f13cba957416c941450de453c5f/experiments/turn-mark/plan.md) · [Analysis](../../experiments/turn-mark/analysis.py) · [Output](../../experiments/turn-mark/result.txt) · Related [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808), [#5845](https://github.com/DenisSergeevitch/whales2human/pull/5845), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722)

**Moving one mark by up to 0.5 ms can undo 58 of 497 Gulf turns and 34 of 273 Pacific turns. An interior mark suffices for every one of these losses.**

A turn here is the strict narrowing and widening of gaps in #5808. Its longest gap must also be at least a quarter longer than the shortest. #5845 fixed adjacent sign counts. This check asks how reliable those individual signs can be when the shared click moves. A late mark lengthens one gap and shortens the next.

| Six to eight clicks, clear | Rows | Printed turns | Any single move up to 0.5 ms | Up to 1 ms |
| --- | ---: | ---: | ---: | ---: |
| Gulf | 1,117 | 497 | 439–526 | 380–554 |
| Pacific Islands | 1,074 | 273 | 239–291 | 214–311 |

Ranges span every classification count achievable by choosing a separate shift in 0.1 ms steps for each row. The lower bound stays above half in both seas, as proposed. For instance G0079 and P0001 can lose the shape, G0086 and P0092 can gain it, and G0004 and P0080 keep it. At eight clicks in the Gulf, only 20 of 34 turns are guaranteed at 0.5 ms and 11 at 1 ms. The pooled result hides that weakness.

The catalogue supplied 4,999 and 4,132 rows. The length and grade screen removed 3,882 and 3,058. The retained sample covers 66 and 44 date blocks.

## Scope and check

A second calculation moved each timestamp on the click train and read the signs again. The worst retained shares over single-block omissions were 87.23% and 86.21%. A second displaced click, a missing pulse or a different cut can do more. These bounds give no estimate of how often a detector slips.

**Next test.** Use independent annotations of the same continuous recordings to measure simultaneous timestamp discrepancies, then test the bound on other dates.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA Pacific Islands Fisheries Science Center) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Tested the quicken-then-slow classification against displacement of a single click. Related work [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808) · [#5845](https://github.com/DenisSergeevitch/whales2human/pull/5845) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722).

Run `python3 -I experiments/turn-mark/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/turn-mark/result.txt) and [the plan](../../experiments/turn-mark/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
