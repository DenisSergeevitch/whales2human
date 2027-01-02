# The printed cut favors quickening then slowing by 11.79 and 4.57 extra points over longer trains

T-5933 · [#5933](https://github.com/DenisSergeevitch/whales2human/pull/5933) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/b28097b2fdf730257b8e1cf5621a88fe2e229068/experiments/rhythm-seam/plan.md) · [Analysis](../../experiments/rhythm-seam/analysis.py) · [Output](../../experiments/rhythm-seam/result.txt) · Related [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808), [#5845](https://github.com/DenisSergeevitch/whales2human/pull/5845), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722)

**After preserving the circular order of every gap sequence, the excess of turns over the control rows is 11.79 percentage points in the Gulf and 4.57 at the Pacific Islands.**

What if a smooth sequence already puts the shortest gap between longer gaps? A shuffle like the one in #5808 breaks up that smoothness. Moving the starting position around a circle retains the sequence apart from the one edge cut. We compared every possible start with the printed one. The question concerns orientation relative to the cut, independently of how often a bend is possible.

| Group | Rows | Actual turns | Expected across cuts | Expected across permutations |
| --- | ---: | ---: | ---: | ---: |
| Gulf clear | 1,117 | 497 | 241.35 | 83.04 |
| Gulf pieces | 242 | 52 | 26.99 | 10.35 |
| Pacific clear | 1,074 | 273 | 160.26 | 55.62 |
| Pacific pieces | 254 | 40 | 25.33 | 8.53 |

For example, six-click Gulf pieces have 29 turns versus 15.8 at arbitrary cuts. Some of the excess is thus present even in rows classed as fragments of long trains. Clear six-click rows give 354 versus 178.8. Each sea's contrast subtracts the pieces' excess from that of clear rows at the same length before averaging by the clear length distribution. All lengths from six to eight have both grades. The two files per sea contributed 7,623 and 6,653 rows, of which 6,264 and 5,325 fell outside these groups.

## Scope and check

A sign check recounted every successful cut. The standardized contrast stayed positive in every block omission, ranging from 10.36 to 12.92 and 2.69 to 5.77 points. A detector can prefer cuts next to long intervals. The circular sequence has an artificial closing edge and the two grades differ in how their ends were judged.

**Next test.** Use a continuous stream marked without reference to local acceleration. Compare human cuts against plausible alternative starts on the same recording.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA Pacific Islands Fisheries Science Center) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Compared observed gap sequences with every cyclic origin and the same contrast in longer trains. Related work [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808) · [#5845](https://github.com/DenisSergeevitch/whales2human/pull/5845) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722).

Run `python3 -I experiments/rhythm-seam/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/rhythm-seam/result.txt) and [the plan](../../experiments/rhythm-seam/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
