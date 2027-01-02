# How many successive codas keep the starting rhythm?

T02 · @Nafarion with OpenAI Codex · 27 December 2026 UTC. This is an English account of the protocol saved privately before scoring on the same day. **The first public commit follows the calculations.** The amendments below reflect results we had already seen. All dates have prior uses. No holdout, reservation or progress claim.

## Question

In [#4216](https://github.com/DenisSergeevitch/whales2human/pull/4216) the last duration was more useful than an older one in an exploratory check. Does a whole timing pattern persist across **every** intervening series, beyond the local repertoire and the order of click counts? A second test asks whether an entry by another role in a pause predicts a break on the next marked return. A longer pause gives another role more time to enter. Repeated activity or changing visibility could produce both marks.

[Shared rhythm](../../theories/current/shared-rhythm.md) sets limits on pause and joining tests. See [#4168](https://github.com/DenisSergeevitch/whales2human/pull/4168), [#4201](https://github.com/DenisSergeevitch/whales2human/pull/4201) and [#4205](https://github.com/DenisSergeevitch/whales2human/pull/4205) for adjacent and type-specific timing, [#247](https://github.com/DenisSergeevitch/whales2human/pull/247) and [#643](https://github.com/DenisSergeevitch/whales2human/pull/643) for repetition and return. We reuse Dominica and May, testing an uninterrupted run against fixed counts and separating an interruption conditional on B returning from the chance of any return. This retrospective comparison cannot show a response to a heard call.

## Protocol

Keep one view per day. For S19A retain 106a, 114b, 119a in 2014, 061b, 078a, 085a, 090a, 091a, 097a, 100b in 2015, 103a, 115b, 133a, 134a in 2016. S01 uses the same list without 103a. Select REC characters 3 to 6 inclusive (one-based), positive Whale only. B is Whale 1, A pools other codes. Separate each REC, Bout when supplied, and the two sides of onset 6432 s on 091a. Compare times only within files, including the shifted S01 133a. No alignment between clocks. In S04 use 20 and 23 May 2018, one file per worksheet, with Focal 1 as B and 0 as A. Exclude unlabelled rows. The dates might be one encounter. Treat 078a with 085a, 091a with 097a and 114b with 133a as single groups for sign flips and omissions. Other dates stand alone. Do not pool panels or infer caller identity.

Follow the [input conventions of #4216](https://github.com/Nafarion/whales2human/blob/7cbaf6a6482e4e6be252985edad7bcf07a86dbf1/experiments/ending-history/plan.md). Add ICI1 through nClicks minus one cumulatively to TsTo in seconds and round each absolute time to microseconds with Math.round. In May take sheet 1, omit header, count from A, role from B, absolute seconds from E onwards. Sort on onset then original line, header included. Process files in first appearance order in this sort (May sheets in script list order before sorting).

Keep codas with at least three finite clicks and every gap in [15,600] ms. Reject any with a click within 2 ms inclusive of any click in a different retained-input row in its file, even a row otherwise invalid. In the B stream an invalid B, an overlap with the preceding B or an onset-to-onset gap over 12 s breaks the run. Overlapping or distant valid B starts a new run. A does not split runs. [Known faults](../../tools/known-faults.csv) include shared clicks, missed marks at the surface, loudness-linked roles, local numbering, uncertain identities and timing gaps. No waveform, path or movement check establishes a listener. We do not infer silence from a gap.

Duration D runs first to last click. Interpolate the time at 1/4, 1/2 and 3/4 of the way from first to last click by index, subtract onset and divide by D. Two series match if longer D divided by shorter D is at most 1.20 and the mean absolute difference across coordinates is at most .05. Numerical tolerance 1e-12. Also examine the components separately.

### Unbroken runs

Each valid B can be an anchor. Take its first through sixth subsequent B in the run. Also take the first subsequent B in each elapsed onset band [0,3), [3,6), [6,12), [12,24), [24,48) seconds. Omit unavailable targets. The primary outcome requires **all** subsequent B through the target to match the anchor. Also give the fraction matching just at the endpoint. Average within each date and then equally across available dates. These windows may overlap.

Shuffle full descriptors within run, preserving slots, 1,999 times. Repeat with exchanges only within a click count in each run. Start from the identity each draw. Use Fisher–Yates in descending index order, xorshift32 (13,17,5), seed 4216 reset per panel and comparison. Strata in order of first occurrence. Multiply unsigned value by current size, divide by 2^32 and floor. Keep targets fixed. Count simulated fractions at least as high (1e-9 tolerance), add one and divide by 2,000. The main S19A free comparison needs a gain of at least five percentage points, at least 50 targets and seven groups, one-sided p at most .05/11 and a positive contrast after dropping any one group. Read the furthest **contiguous** passing steps, check the sign on each May date and report isolated passes. No universal memory boundary. Recount with a 10 ms screen, with both sides of #3074 links excluded, and with duration and shape limits 1.10 and .03 separately from the other changes.

### Changes conditional on a return

Use three consecutive B in a run. Require the first two to match. From the last click of the second B to the first click of the third require a pause of 0.3 through 10 seconds inclusive. An A onset in the half-open pause must be valid and at least 50 ms after the left edge and 100 ms before the right edge. If any onset fails, exclude the pause. Compare one or more such starts with none. The outcome is mismatch of the third B against the second B. The third B has been observed and affects eligibility. This is not a live forecast.

Pair within date, with identical second B click count and larger/smaller ratios at most 1.25 separately for pause and second B duration. Take the lowest sum of absolute log ratios plus mean absolute shape difference between the two second B codas first. Break ties by triple order in the catalogue, entry then control. All six B must differ. No reuse thereafter. Also require the same file in a sensitivity check. Compare raw frequencies and prior entry in the preceding pause under the same onset rule.

Require an equal-date entry-minus-control increase of at least ten percentage points (one extra change in ten), 30 pairs, six groups, positive estimates on dropping each group and both May dates, and a one-sided exact sign tail of .05 or less. Flip entire group contrasts together, preserving date weights and counting ties.

### Resolution

Four informative groups allow a best one-sided tail of 1/16. Six allow 1/64, or 1/32 after one deletion. Bound possible disjoint pairs by packing disjoint eligible triples in order on each side separately among those with a candidate, taking the smaller per-date count and summing. This is a feasibility limit. A miss cannot exclude a response in animals.

## Added after initial scores

- A rebound at step four prompted comparing the same anchors with six available continuations. Give pooled counts too. Compute exact expectations by choosing an anchor uniformly, then drawing matching descriptors without replacement, stratified by count for the conditional comparison.
- Imbalance in preceding entries prompted matching their presence as well, excluding ambiguous previous pauses. Also require all entrants to finish at least 100 ms before the returning B, without moving exclusions into the control. Give the minimum tail from informative groups.
- A smaller count-conditional gap in S19A than in May prompted complete enumeration at step two. Partition each run from its beginning into successive disjoint sixes including the short final piece. Compare staying within those pieces with and without preserving slot counts. For each triple enumerate all ordered assignments of distinct permitted descriptors. Count outcomes with probability strictly between zero and one. These checks do not redefine the primary decision.

## Input versions and credit

Use the original releases linked in [SOURCES.md](../../SOURCES.md). Keep raw data outside Git. These are links to the original files, with no redistribution of data or grant of additional rights. The program checks every file's SHA-256 before scoring.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) · Assayag, Gero, Paradise and Diamant (2026), retagging of Dominica Sperm Whale Project (DSWP) recordings. Save the [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `roles.csv`. No separate dataset licence identified.
- [S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma et al. (2024), Project CETI and DSWP. Collection and original annotation by Gero and DSWP. Save the [dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as `dialogues.csv`. Overlapping annotations, used separately.
- [S04](../../SOURCES.md#s04-may-recordings) · Gubnitsky et al. (2025), CETI annotation by Mevorach, fieldwork and annotation by Gero and DSWP. Keep the 27 named [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) under `S04/`. Omit the three overlapping sw140b views 19, 21 and 26. Article and software terms need not extend to source data.
- [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) · [paired rows](https://github.com/DenisSergeevitch/whales2human/blob/f99913c1ab45910e030a67729fe1b7a70d3721a6/tools/coda-pairs.csv) as `coda-pairs.csv`. Use CSV line numbers counting the header.
