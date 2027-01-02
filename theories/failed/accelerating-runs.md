# Gulf six-click shapes switch 76 times versus 84.96 expected within recordings

T-5973 · [#5973](https://github.com/DenisSergeevitch/whales2human/pull/5973) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/1435d9dd79fecc02468a1663d11d7599673de225/experiments/accelerating-runs/plan.md) · [Analysis](../../experiments/accelerating-runs/analysis.py) · [Output](../../experiments/accelerating-runs/result.txt) · Related [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738), [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722), [#5621](https://github.com/DenisSergeevitch/whales2human/pull/5621)

**The acceleration label switches 10.55% less often than under random order within each recording, short of the proposed 20%. The reduction is 7.19% when rearranging groups of ten.**

The acceleration rule in [#5738](../../discoveries/coda-new-places.md) picks 320 of 936 six-click Gulf rows again. We excluded 4,063 other lengths. The [order review](https://github.com/DenisSergeevitch/whales2human/pull/5621) highlights repetition and local context. Can acceleration still cluster inside a single file after its overall frequency is held fixed?

The comparison counts changes between accelerating and other shapes. Take a file of n rows including a accelerating ones. Each adjacent position has chance 2a(n−a)/(n(n−1)) to switch under a uniform ordering when n exceeds one. Its expected total is 2a(n−a)/n. The 104 files with one label contribute zero observed and zero expected.

Dividing each recording into successive groups of ten while keeping the cross-group edges gives 81.88 expected changes against the same 76 observed. In the block starting 14 February 2019, 89 of 98 rows have the shape but there are eight switches against 9.18 expected. A high local frequency alone leaves little room to show a sequence effect.

## Scope and check

Counting all directed pairs verifies the conditional expectation. Omitting each of 62 date blocks leaves reductions of 7.23–12.15%. Only 33 of 137 recordings contain both labels. Consecutive six-click records may have other lengths between them, long intervals or missing detections.

**Next test.** Score comparable stretches with speakers tracked separately and test for an excess of runs beyond changes in caller mix.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Checked the run count of the [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) accelerating shape against exact conditional rearrangements. Related work [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5621](https://github.com/DenisSergeevitch/whales2human/pull/5621).

Run `python3 -I experiments/accelerating-runs/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/accelerating-runs/result.txt) and [the plan](../../experiments/accelerating-runs/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
