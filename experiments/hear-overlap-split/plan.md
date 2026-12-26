# Plan: splitting interleaved codas on the S62R remote recordings

Owner: @aklto (contributor of this run; correct at submission if different). Agent: Claude Opus 5.5 in Claude Code. Branch `hear-overlap-split`. Plan written 2026-12-25 before any splitting rule or audio feature was run.

## Stage and check

**Stage 1, Hear, check "settled"** (now 3 of 4), the part that reads "split the clicks into calls when two whales call at once". The strongest simple rival for splitting is a **gap threshold**: start a new call whenever the silence between two clicks exceeds a fixed value. This study passes the splitting half of "settled" only if **both** results below hold:

- **(A) Splitting.** On the held-out file groups, a rhythm-continuation tracker reproduces more published rows exactly than the best gap threshold, with the 95% file-group bootstrap interval of the difference in exact-row recall above 0.
- **(B) Audio support.** Among interleaved row pairs, the share whose two rows the mono audio separates (rule below) exceeds the share of single rows whose odd and even clicks the same rule separates, with the 95% file-group bootstrap interval of the difference above 0.

Even if both pass, the stage goal also needs "who made each call", which stays disputed. I will therefore not change `assets/progress.json`; a pass is reported as the splitting half of the check, for the maintainer to judge.

## Question

The Haifa sheets of the S62R remote recordings list 1,184 codas in 33 files. In 348 pairs of rows, one row's clicks fall between the first and last click of another row: the annotators split two calls that sound at once. (I counted these pairs before writing this plan, with `peek` code that reads only the sheets; no rule or audio was scored.) How often does the audio back such a split, how often does a single listed row look like two merged calls, and does a simple tracker beat a gap threshold at reproducing the split?

## Data

[S62R](../../SOURCES.md#s62r-remote-codas): 33 WAV files (mono, 96 kHz, signed 16 bit) and 33 first-sheet XLS worksheets, checked against [paired-opening.sha256](../paired-opening.sha256) before scoring. Kept outside the repository. No new download.

### Reading a sheet

Every row of the first sheet; keep the numeric cells; a row with fewer than 2 numeric cells is dropped. Clicks are sorted within a row. Rows are sorted by first click. There is no header. Per file the pooled click list is the union of all rows' clicks with times closer than 0.5 ms merged into one (**shared click**). A row sharing a click with another row is counted and kept; it can be reproduced exactly only if the other row cannot.

### Overlap definitions

- **Interleaved pair:** rows a, b in one file with a's first click < b's first click < a's last click (a click of b lies strictly inside a's span). This was found to equal "overlapping" for all 348 pairs.
- **Overlap row:** a row in at least one interleaved pair. **Single row:** every other row.

### File groups and split

Dates are not in the sheets. Consecutive recording numbers probably come from one day, so file groups join files whose number (CETI23-NNN, letter suffix ignored) differs by 3 or less from the previous file in the group: {022-027}, {037, 038}, {070}, {086}, {093, 093b}, {104}, {109}, {116}, {131}, {157}, {163, 163b, 163c, 164}, {181, 184}, {190, 192}, {203, 203b, 203c, 205}, {213, 213b}, {221, 222, 223, 224, 225}, {232}, {239}: 18 groups. Sorted by first number, odd positions (1st, 3rd, ...) are **development** (027, 070, 093+b, 109, 131, 163-164, 190-192, 213+b, 232; 50 interleaved pairs) and even positions are **test** (037-038, 086, 104, 116, 157, 181-184, 203-205, 221-225, 239; 298 pairs). Development groups choose the two constants of each rule; test groups score them once.

## Rules

Both rules partition the pooled, de-duplicated, sorted click list of one file into calls.

**R0, gap threshold (rival).** A new call starts after any gap greater than g. g is chosen on development groups from 0.10 to 1.50 s in 0.05 s steps, maximizing exact-row recall (ties: smallest g).

**R1, rhythm tracker.** Process clicks in time order with a list of open tracks.
1. Close every track whose last click is more than C seconds before the current click t.
2. For each open track with 2 or more clicks: ratio = (t − last) / (last − second last); cost = |ln ratio|; eligible if cost ≤ ln r.
3. Each open track with 1 click is eligible with cost ln r (an established rhythm wins ties against a lone click).
4. Add t to the eligible track with the lowest cost (ties: most recent last click); if none is eligible, start a new track.
r is chosen from {1.5, 2, 3, 4, 6} and C from {0.6, 0.8, 1.0, 1.2, 1.5} s on development groups, maximizing exact-row recall (ties: smaller r, then smaller C).

**Score.** A published row is **reproduced** if one output call contains exactly its de-duplicated clicks. Exact-row recall = reproduced rows / all rows. Reported separately for overlap rows and single rows, with precision = output calls of 2+ clicks that equal a row / output calls of 2+ clicks.

**(A) passes** if test recall(R1) − recall(R0) > 0 with 95% bootstrap interval (2,000 resamples of the 9 test groups with replacement, seed 1, percentile) above 0. Qualification: if R1 loses more than 5 points of recall on test single rows, the pass is reported as "wins on overlaps only by breaking single calls".

## Audio audit

Each WAV is band-passed 2–24 kHz (4th-order Butterworth, zero-phase `sosfiltfilt`) over the whole file. For each annotated click at time t:
- **level** = 20·log10 of the maximum |x| in [t − 1.5 ms, t + 1.5 ms];
- **centroid** = spectral centroid (2–24 kHz) of a Hann-windowed 2 ms segment (192 samples) starting 0.5 ms before that maximum.

For two click sets X and Y, **separation** = 2·max(|AUC_level − 0.5|, |AUC_centroid − 0.5|), where AUC is the Mann-Whitney probability that a value from X exceeds one from Y (ties count half). Sets are **separated** if separation ≥ 0.8 (AUC ≥ 0.9 or ≤ 0.1 on either feature).

- **Eligible interleaved pairs:** both rows keep 3 or more clicks after removing their shared clicks. Separated pairs are "audio supports two sources".
- **Control (false split and merge bound):** every single row with 6 or more clicks, split into odd and even clicks (1st, 3rd, 5th... vs 2nd, 4th...). A separated control row is either chance or two interleaved calls merged into one row; the control share is therefore both the false-split rate of the rule and an upper bound on alternating merges among single rows.
- Clicks within 3 ms of a click of another row are left out of level and centroid (their windows mix). Recorded as a count.

**(B) passes** if share(separated, eligible pairs) − share(separated, control rows) > 0 with the 95% file-group bootstrap interval (all 18 groups, 2,000 resamples, seed 2) above 0. No constant of the audit is tuned; it is reported on all groups and on test groups.

## What would make it fail

(A) fails if R1 does not beat R0 on the test groups as stated. (B) fails if interleaved pairs are separated no more often than odd/even halves of single rows: then the audio does not show that the published splits are two sources, and a split could be one call cut in two.

## Strongest rival explanations and what they leave open

- **The rows were made with a similar rule.** The Haifa annotations come from the CETI detector with manual checks (Gubnitsky et al. 2025). If that detector tracks rhythm, R1 reproducing the rows measures agreement with the detector, not truth. (B) is the check against the audio, and it uses no timing.
- **Level difference is not identity.** Two whales at similar range and size can sound alike ([T-2524](../../theories/current/second-voice.md)); one whale turning can change level. A non-separated pair is not shown to be one whale, and a separated pair is not proven to be two. Mono audio gives no direction.
- **Gap threshold structurally cannot reproduce both rows of an interleaved pair.** So R0 fails on overlap rows by construction; the contest is decided by how often R1 breaks single rows. Recall on single rows is reported for that reason.
- **Dropped calls** (whole codas not listed) are not measured here; see #1592 and #1647 for missed codas and clicks.
- **7-click ceiling** ([#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941)): longer calls are cut at 7 listed clicks. R1 may continue a call beyond the listed clicks only if the next clicks are listed in another row; scores are against the published rows.

## Independence and reuse

The S62R files were used by T02, T-126, T-1056, T-1068 and the S62R studies [#1058](https://github.com/DenisSergeevitch/whales2human/pull/1058), [#1178](https://github.com/DenisSergeevitch/whales2human/pull/1178), [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592), [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) (seven-click rows, missed clicks, annotation ceiling). None of them split interleaved rows. "Held-out" here means file groups not used to choose this rule; the recordings themselves are reused and from one population (Dominica), so a pass is "held", not "transferred". Dates are unknown, so file groups may still share a day across groups.

## Closest open PRs (searched in open-prs.tsv for overlap, merge, split, simultaneous, interleaved, gap threshold, S62R, Remote)

- [#2922](https://github.com/DenisSergeevitch/whales2human/pull/2922), [#2920](https://github.com/DenisSergeevitch/whales2human/pull/2920), [#2925](https://github.com/DenisSergeevitch/whales2human/pull/2925), [#2912](https://github.com/DenisSergeevitch/whales2human/pull/2912), [#2909](https://github.com/DenisSergeevitch/whales2human/pull/2909) (@eugeneasib): count sources and spans in constructed mixtures and 2005-table windows (seven clicks flag 33/36 multi-row windows; replica filter span F1 0.451). Those use planted or constructed mixtures; this study uses the real interleaved rows of S62R and a gap-threshold rival.
- [#2192](https://github.com/DenisSergeevitch/whales2human/pull/2192), [#2190](https://github.com/DenisSergeevitch/whales2human/pull/2190) (@alitsvin): a single intruding click split out of a Remote or S04 coda. This study splits whole interleaved calls.
- [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033): S62R loudness asymmetry for joining direction; uses level, not splitting.
- [#494](https://github.com/DenisSergeevitch/whales2human/pull/494): overlap-aware fourth-click boundary audit (W04); boundaries, not splitting.
- [#1564](https://github.com/DenisSergeevitch/whales2human/pull/1564): blind raw-audio detector merged dense one-channel overlaps; no gap-threshold comparison on annotated overlaps.
- [#1293](https://github.com/DenisSergeevitch/whales2human/pull/1293): pulse shift for one April overlap on two tags (S19A).
- In the tree: [T-587 pulse partition](../../theories/current/pulse-partition.md) (ten interleaved clicks, withheld channel) and [T-2524](../../theories/current/second-voice.md).

## Dated notes while coding (2026-12-25, after (A) was scored, before any audio was scored)

1. **Pair count.** The written definition (a's first click < b's first click < a's last click, strict) gives **265** interleaved pairs, not the 348 of my pre-plan count. The pre-plan count used "some click of b strictly inside a's span", which also takes pairs that start on the same (shared) click. The written definition stays primary; the result page reports (A) and (B) under the 348 reading too.
2. **One stereo file.** CETI22-027 has two channels (all others mono, all 96 kHz). The audit uses channel 1 of that file, as T02 did. Its two channels are not used for (A) or (B).
3. Shared clicks: 464 pooled clicks belong to two or more rows, in 191 rows. These rows stay in the score as the plan says.

## Commands (after the plan commit)

```sh
python3 -I experiments/hear-overlap-split/split.py <S62R folder>
python3 -I experiments/hear-overlap-split/recount.py <S62R folder>
```

`recount.py` is written separately and recomputes both rules' test recall and the (A) verdict from the sheets alone.
