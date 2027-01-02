# T-3111 · Do consecutive timing triples establish a reply?

@mussolene with OpenAI Codex · 2026-12-26 · [#3111](https://github.com/DenisSergeevitch/whales2human/pull/3111) · Related [#2815](https://github.com/DenisSergeevitch/whales2human/pull/2815) · [Chance comparisons](../current/chance-summary.md)

**Independent injected clocks also yield a large excess after detection. This statistic cannot identify an answer.** The 85/78 ms motif occurs 87 times versus 57.789 shifted in S06 and 231 versus 144.732 in independent injections.

Two adjacent windows in S06 (file 17 block 5 and file 18 block 0) suggested gaps of 85 and 78 ms. Exclude both. Keep all other ten-second windows with at least three recovered tracks. Count consecutive arrivals on three distinct local tracks with both gaps within 15 ms inclusive. Arrival times use one receiver. They include travel time. This is a pooled test of any three tracks, not a replication of a named sequence.

| Sample | Windows with a hit | Events | Triples | Mean after 10 s shifts | Mean after 1 s shifts |
| --- | --- | --- | --- | --- | --- |
| S06, 18 files | 51/89 | 5,453 | 87 | 57.789 | 54.868 |
| Independent injections | 89/112 | 9,465 | 231 | 144.732 | 134.940 |

The control uses gain one from #3109 and the adjusted detector from #3110. In arrivals.csv DM file and block are one-based file and zero-based block. For control they denote geometry index and total bodies. Track IDs restart each window. Raw totals differ in opportunity and cannot be compared as rates across samples.

Rotate each detected track independently within its window or each one-second bin, preserving counts and circular spacing within bins. None of 999 draws reaches the primary count in either sample at either scale. The displayed p uses add-one tails. These quantify a conditional simulation only. The original gaps were selected after inspection, the alternatives overlap and there is only one recording date. Reversing the gaps gives 86 and 222 hits. Equal gaps also show excess. There is little specificity to the order.

Shifting detected tracks breaks dependencies introduced by overlap, shared paths and peak selection. The control includes recorded backgrounds that may contain calls. The excess cannot be assigned uniquely to a processing step or to interaction. Retire this inference. Test a new date by shifting source clocks before propagation and rerunning the full detector with independent source counts and matched occupancy.

[Replay instructions and inputs](../../experiments/multi-timing/README.md) · [Plan](../../experiments/multi-timing/plan.md). This exploratory replay used known outcomes. No listener or future behavior was scored.

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, The active space of sperm whale codas (2024). [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S06 vertical array, deployment 1, files 001 to 030, 13 April 2018. Derived local arrival times and simulated controls from #3109 using #3110. One reused date. No animal labels, raw audio or independent biological test.
