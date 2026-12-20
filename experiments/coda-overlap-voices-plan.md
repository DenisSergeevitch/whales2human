# Plan: do overlapping starts survive voices assigned without timing?

Owner @vdor · [T-104](../theories/current/overlapping-starts.md) · [PR #104](https://github.com/DenisSergeevitch/whales2human/pull/104). Agent: Claude Opus 5.5 (Claude Code) following the bundled autoresearch skill. Committed before any cross-voice timing in S19A was computed.

## Why

T-104 found that another role started inside a coda 1.77 times as often as a role-preserving rotation predicts (663 vs 374.6 on the seven S01 development dates). The roles in [S01](../SOURCES.md#s01-dominica-dialogues) are annotator labels. Two explanations predict the same S01 ratio:

- **Two voices (chorus).** Different whales really start during each other's codas.
- **Labelling (rival).** One sound credited to two roles, or roles allocated by timing. [#129](https://github.com/DenisSergeevitch/whales2human/pull/129) showed a lowest-free-track rule can produce 1.77 from independent starts.

They differ when the voice is assigned by something other than timing. [S19A](../SOURCES.md#s19a-retagged-deployment) (Assayag et al. 2026, same DSWP recordings) flags the tag wearer (`Focal`) and gives each click's inter-pulse interval (IPI), a body-size marker measured from the click itself. If the excess survives among pairs whose voices differ by IPI, labelling cannot explain it. If it vanishes, or lives only in pairs with the wearer's IPI, T-104 should be withdrawn or narrowed.

This is a re-annotation check of the same codas, not a biological replication. Only 2016-04-12 (sw103a) is absent from S01.

## Data

`dswp-2014-2016-retagged-maor-2025.csv` at revision `aab40e2`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns used: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Date`, `IPI1`–`IPI40`. `65535` and `0` IPIs are missing. Hebrew month names in `Date` are March and May.

## Definitions (fixed before scoring)

- **Coda IPI**: median of the click IPIs present. **Wearer signature**: median coda IPI of `Focal = 1` codas on that tag. **Tolerance**: 0.10 ms, taken from #71/#124, not tuned here.
- **W (wearer)**: `Focal = 1` and coda IPI within tolerance of the signature. Other focal codas are dropped as off-voice. Rows with blank `Focal` are dropped.
- **O (other)**: `Focal = 0`. **Two-voice O**: coda IPI differs from the signature by more than the tolerance. **Ambiguous O**: within tolerance, or no IPI.
- **Copies**: an O coda is dropped if it starts within 1 s of a W coda with the same click count and every ICI within 2 ms (T-104's `is_copy`).
- **Coda span**: sum of the first `nClicks − 1` ICIs. **Start**: `TsTo`.
- **View**: one tag per date. Eligible tags have ≥ 10 W codas after the voice check. Choose the eligible tag with the most W + O codas. A date with no eligible tag is not scored. The second eligible tag is a sensitivity view only.
- **Recording unit**: `REC` on the chosen tag, kept if it has ≥ 1 W and ≥ 1 O coda. Span = earliest start to latest end over all kept codas in that REC.
- **Windows** (as T-104): for a reference coda starting at a0 with span d, a start counts as *pre* in [a0 − d, a0), *in* in (a0, a0 + d), *post* in [a0 + d, a0 + 2d).
- **Directions**: W→O counts O starts relative to W codas. O→W counts W starts relative to O codas.

## Null

For each REC and draw, shift every O start in that REC by one uniform circular shift within the REC span. W stays fixed, and so do every coda's span, IPI class and copy status. The same shift serves both directions. 1,000 draws, seed 0. Expected = mean over draws. Two-sided Monte Carlo p as in T-104.

## Primary score and decision

Development dates are T-104's seven (2014-04-16, 04-24, 04-29, 2015-03-02, 03-19, 03-26, 03-31). Primary: *in*, both directions pooled, **two-voice O only**. Uncertainty: date-block bootstrap (2,000 resamples, seed 1) of ΣO/ΣE.

- **Survives (chorus supported)**: O/E ≥ 1.30, p < .05 and bootstrap 2.5th percentile > 1.0.
- **Falsified (labelling explains T-104)**: O/E ≤ 1.10.
- **Inconclusive**: anything else, including O/E ≥ 1.30 with an interval that includes 1.

## Secondary, reported without changing the decision

1. Ambiguous O, same score.
2. *pre* and *post* windows (T-104 found pre 1.80, in 1.77, post 0.70).
3. Each direction separately.
4. Leave-one-date-out and without 2015-03-02 (sw061b, the largest tag).
5. Later dates (2015-04-01, 04-07, 04-10, 2016-04-24, 05-12, 05-13). These dates are spent; this is a re-annotation check only. 2016-04-12 (sw103a) is reported alone.
6. Alternate view on dates with a second eligible tag.
7. Lag: of observed *in* overlaps, how many start within 50 ms of the reference start.
8. Tolerance 0.20 ms.
9. IPI corruption: overlapping clicks could garble the IPI and make an overlapped coda look like a different voice. Repeat the primary score keeping only O codas whose click-level IPI median absolute deviation is ≤ 0.02 ms and that have ≥ 3 IPIs.
10. Bridge to S01: join S19A rows to S01 rows by `REC` and |ΔTsTo| < 5 ms. Report the join rate. Classify T-104's development *in* pairs on the matched tag by S19A class: W/two-voice O, W/ambiguous O, O/O, W/W or unmatched.

## Already seen before this plan

- All of T-104 on S01, including its post hoc near-duplicate filter and local shifts.
- #124 (S19A, 10 dates, a different within-bout interval-permutation null): overlaps about 1.7 in both W/other directions; 446 other codas start within 0.5 s of a wearer start.
- In S19A: per-tag counts, the REC map to S01 and the IPI spread. For example, 266/862 O codas on sw061b are within 0.10 ms of the wearer signature. No cross-voice timing was computed.

## What this cannot show

Focal flags and IPIs come from one annotation team. Similar-sized whales share IPIs, so the two-voice class misses some real second voices. That makes the test conservative, but it also selects pairs from whales of different sizes. Overlap in time is not a response, a meaning or an intent.

## Command

```sh
python3 -I experiments/coda_overlap_voices.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
    --dialogues "$D/S01/sperm-whale-dialogues.csv"
```
