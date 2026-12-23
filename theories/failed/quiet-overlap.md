# T-579 · Does overlap explain missing quiet trains?

[PR #579](https://github.com/DenisSergeevitch/whales2human/pull/579) · [Source use](../../SOURCES.md#use-log) · [Experiment log](../../LOG.md#contributions)

**The predicted ten-point excess failed its test.** We still cannot infer that a whale stayed silent from a gap in a worksheet. This is an exploratory check on [shared rhythm](../current/shared-rhythm.md) and [paired openings](../current/paired-opening.md) by @storozhukkk with OpenAI Codex.

[Plan](../../experiments/quiet-plan.md) · [Results for 33 files](../../experiments/quiet-results.md#all-33-files) · [Replay](../../experiments/quiet-results.md#reproduce)

## A gap that changes size

In [S62R](../../SOURCES.md#s62r-remote-codas) recording CETI22-027, the next marked train matching a local pulse pattern began 4.180 s after its expected onset. A five-click candidate with that pattern appears earlier in the audio, overlapping another train. No click in it has a worksheet mark within 1 ms. Counting it conditionally changes the apparent delay to 0.285 s. [Both values still count as late](../../experiments/quiet-results.md#three-motivating-cases). Neither the caller nor a reply is established. That candidate was actually louder than its neighbour.

## What failed

We searched the first channel of all 33 [Project CETI and Dominica Sperm Whale Project recordings with Haifa worksheets](../../SOURCES.md#s62r-remote-codas) before comparing candidates with the marks. A train at least 6 dB below an overlapping neighbour was compared with one of similar received level, click count and duration in the same file without overlap.

* The primary search found 85 unmarked overlaps and 75 unmarked controls in 107 pairs. Equal weight across ten files gave +2.64 percentage points (95% bootstrap −5.81 to +11.38, one-sided p = 0.3125). Omitting one file reversed the sign. A second search gave +8.25 points across 14 files and +1.13 after dropping pairs with possible short echoes.
* With a loud neighbour within one second of the isolated control, the difference dropped to one case for both searches (46 vs 45 of 55 and 53 vs 52 of 59). These small comparisons leave meaningful effects possible.
* In [controlled mixtures](../../experiments/quiet-results.md#can-our-own-searches-miss-an-overlap), separated clicks within overlapping trains gave the same recovery as isolated trains. Putting the first loud click 5 ms before the weak one caused both searches to lose targets. Their own peak selection can hide precisely the cases we want to count.

## How this adds to earlier work

[#283](https://github.com/DenisSergeevitch/whales2human/pull/283) tested recovery of marked continuations during overlap. [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) searched 2018 tag audio for unmarked loud wearer codas after another call. [#490](https://github.com/DenisSergeevitch/whales2human/pull/490) showed how hiding a train could change an apparent three-role order. Here we look for **whole unmarked candidates** in remote audio and compare quiet overlaps to similar isolated trains. We reuse recordings also studied in [#62](https://github.com/DenisSergeevitch/whales2human/pull/62) and [#126](https://github.com/DenisSergeevitch/whales2human/pull/126). As [#129](https://github.com/DenisSergeevitch/whales2human/pull/129) illustrates, timing alone is unsafe for assigning tracks.

## What would resolve it

Select continuous excerpts independently of both detector output and sheet coverage. Have a second team annotate them blind, ideally with a synchronized receiver at a different position. Separate isolated trains, close neighbours without overlap, overlaps with well-separated clicks and near-coincident clicks. Estimate both search recall and annotation coverage by encounter before using a gap as a return time.
