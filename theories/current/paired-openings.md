# Which intervening starts can two peak lists recover?

[T-5759](https://github.com/DenisSergeevitch/whales2human/pull/5759) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory measurement audit

**Two out of three interrupted links can be reconstructed from peaks picked separately on the two recordings.** No displaced clock recovered a complete interruption. Both successes require peaks near the digital limit. Neither establishes a change of caller.

[Wargoblin's #5095](may-next-start.md) combined worksheets and found an extra opening between two apparent neighbours in 3 of 46 links. The waveform search used one list to guide the search on the other tag. We asked how much of that result survives when **neither worksheet guides peak selection** and the two ends of each original link stay fixed. The published outcomes and these recordings were known before the [plan](https://github.com/weals-theater/whales2human/commit/1ccc15b2312ad057a776c119f6bdcc32c98883e8).

## What had to be present

We scanned each whole file separately for short bursts of energy above the local background, giving nearby pulses just one place on each list. Only then did we pair centres using the previously known offsets from [#749](two-tag-labels.md). A candidate has three paired peaks with no more than 0.5 ms spread in their relative delays. An interrupted link needs **nine distinct peaks on each tag** in three triplets, with all three triplets starting in the right order on both tags. They may overlap.

We compared the candidates to the first three times of each selected source row in the [published list](../../experiments/may-next-start/arrivals.tsv). At most one candidate qualified for each target. Nomination is independent of marks. The targets and the evaluation of their matches still use marks.

| Original sheet link | Proposed insertion | First end, insertion, last end recovered | All three without rail hits |
| --- | --- | --- | --- |
| B19 rows 9 → 11 | A15 row 9 | yes, yes, yes | no |
| B19 rows 13 → 14 | A15 row 16 | yes, no, no | no |
| A16 rows 9 → 10 | B21 row 5 | yes, yes, yes | no |

One cannot read the second failure as a vote against the insertion alone. We also missed the original endpoint B19 row 14, evaluated from A15 row 18. The other three misses were A15 row 14, A16 row 7 and B21 row 2. Of these, A16 row 7 matched when 100 ms was added to the offset. This was the only marked triplet hit at any of the 20 displaced clocks. Each clock covered all targets, none recovered even two ends of an original link together.

| Overlap and selection | Candidate triples / distinct first pairs | Targets | Original links with both ends | Complete interruptions |
| --- | ---: | ---: | ---: | ---: |
| A15/B19 | 3,149 / 695 | 12/15 | 13/18 | 1/2 |
| A16/B21 | 424 / 93 | 17/19 | 25/28 | 1/1 |
| A15/B19, no rails | 2,751 / 658 | 5/15 | 2/18 | 0/2 |
| A16/B21, no rails | 170 / 70 | 9/19 | 6/28 | 0/1 |

The planned recovery contrast held. Removing either overlap leaves one recovered interruption. Removing peaks near a digital limit leaves **eight of the original 46 links with both ends**, down from 38, and no complete interruption. [#5095's 0/14](may-next-start.md#how-much-depends-on-selection) rebuilds adjacency after exclusions. Here we never create new neighbours. The many other candidates could include ordinary search clicks, shifted copies, arbitrary subsequences or real unlisted sounds. This count does not measure precision at finding new codas.

## What would resolve the ambiguity?

The [joining](joining-summary.md) and [caller](caller-label-summary.md) questions require independently located sources. For this narrower question, have blinded readers mark complete, unclipped overlaps including intermediate starts, before revealing either worksheet. A mismatch can reflect clipping or different pulse choices, a correct sequence can include echoes. The offsets absorb unknown propagation times. Matching does not localize an emitter, verify attachment, or show what a listener heard.

## Replay

Use the four FLACs and four XLS files listed in the [plan](../../experiments/paired-openings/plan.md) from [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), [paper](https://doi.org/10.1038/s41598-025-97009-z), Dominica Sperm Whale Project and Project CETI. All four recordings are views of one previously used date, 20 May 2018. The B files are extra views omitted from the launch set. Separate file terms remain unclear. Obtain originals through the source ledger and keep them outside the repository, together in DATA with original basenames. No audio or annotations are redistributed.

From the repository root with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1 and FFmpeg 7.1.6 run

```sh
python3 -IB experiments/paired-openings/check.py DATA
```

[Code](../../experiments/paired-openings/check.py) verifies hashes, builds peak lists and candidates, then opens the worksheets. Expect 1,752, 3,178, 693 and 433 peaks in file order A15, B19, A16, B21. A separate target-first enumeration checks every assignment against the forward search, including on shifted clocks. The script prints the full shift table and individual target counts. These shifts reuse the same tracks and the two sheets can share a link. There is one date, so the range across overlaps is a sensitivity check and cannot estimate uncertainty across encounters.
