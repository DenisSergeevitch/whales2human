# T-1205 · Finding the same click sequence on a second recorder

@alitsvin with Codex · [#1205](https://github.com/DenisSergeevitch/whales2human/pull/1205) · [Frozen plan](id-tracks-plan.md) at `ced33b685` · [Replay](id_tracks.py)

**Exploratory result.** Searching raw audio for three peaks and requiring other
sequences to support a similar time offset recovered 12 worksheet matches
in 16 proposals. At equal coverage, choosing by peak strength alone recovered
10. The gain was one match in each window of one previously inspected day.
With unrestricted coverage the simpler rule recovered **more** matches, 14
in 25. This is a way to prioritize manual review of possible duplicate events.
A post hoc blind offset alone recovered 14/39 against 12/39 joint.
The swaps could never pass the vote threshold. No individual was identified.

## What was hidden

Use [S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
Gruber and Diamant (2025), CETI and DSWP. The two simultaneous views on
20 May 2018 belong to one deployment pair. The overlapping b19 and b21
excerpts were deliberately omitted from the launch selection. We use them
as second views only. The other local May 20 clips lack established paired
windows and May 23 lacks a second local receiver. No date was reserved.

[Sensor shape](../theories/failed/sensor-shape.md) and a local timing audit
with the same [link inventory as #1185](caller-anchor.md)
already exposed the windows, offsets, focal conflicts, peak counts and 9
and 13 full links under a different gap rule. Here no training takes place.
The code locks the original search and blind controls before loading B worksheets. The search
receives only three A timestamps per eligible row and the complete B waveform.
The remaining A marks and all B marks are withheld from selection.
The B recording can contain the suffix and other calls, so this is offline
retrieval. It gives no online prediction of the next click. Worksheet support
depends partly on the prefix used for search. It is not independent truth.

[#919](../theories/current/first-mark-history.md) found 15/16 first marks
within 1 ms using three earlier calibrated calls per window and a ±10 ms
search. Its 16 known matches differ from our 16 selected proposals.
Here no calibration pairs are supplied. We scan the entire B clip for
each eligible A prefix and test all marks within 2 ms. Access to later
audio makes this an offline task. The scores cannot rank the two methods.

[Two-tag timing](https://github.com/DenisSergeevitch/whales2human/pull/749)
and [array geometry](https://github.com/DenisSergeevitch/whales2human/pull/750)
leave the source unresolved. [T-729](../theories/current/interclick-floor.md)
examined background between known marks and [T-1140](../theories/failed/coda-1140.md)
tested planted paths in stereo clips. Here the task is to find an unknown
offset in another real mono recording without using that recorder's marks.

## Rule and checks

Round worksheet seconds to nearest samples at 60 kHz. Keep increasing series
with at least four clicks. Exclude a16 row 8 (three clicks). All 32 B series
qualify. At each local absolute peak in B with complete windows (no spacing constraint, flat maxima taken at
the midpoint rounded down), take its
height and the maximum absolute heights within ±60 samples at the two
subsequent A-relative times. Reject triples with any height ≥.999 or below
four times whole-clip RMS. Rank by minimum height divided by RMS, earliest
peak first on ties. The solo rule takes the best triple for each A row.

For each triple, subtract A onset from B peak time. Keep it if two other
distinct A rows each have any viable triple within 900 samples of that
offset. Take the strongest survivor if at least 1.25 times the strongest
remaining survivor more than 120 samples away. Otherwise abstain. A missing
rival counts as zero. Votes need not represent distinct B events. The margin
screens competing offsets without providing a probability. The matched
baseline takes the highest solo scores up to the number of joint decisions
in each window, earlier row first on ties.

Require exactly one equal-length B row with every mark within 120 samples
(2 ms) of the shifted A marks. No adjustment of offset after selection.
Counts below are supported / proposed. Each A row contributes at most once
per method. No supported joint links reused a B row within a window.

| Window | Eligible A | B rows | Solo | Matched solo | Joint | Joint abstentions |
|---|---:|---:|---:|---:|---:|---:|
| a15/b19 | 17 | 13 | 5/9 | 4/7 | 5/7 | 10 |
| a16/b21 | 22 | 19 | 9/16 | 6/9 | 7/9 | 13 |
| Both | 39 | 32 | 14/25 | 10/16 | 12/16 | 23 |

Joint coverage was 41.0%. Omitting either window leaves a gain of 11.1
or 14.3 percentage points over matched solo. One lost hit would erase
the advantage in that window. Shared votes and a single date preclude a
day-level uncertainty estimate. Reversing the two query gaps produced
zero proposals from either rule. Swapping the B clips produced zero joint
and two unsupported solo proposals (a16 rows 6 and 12). Both controls
passed the frozen count threshold. Neither tests dense, near-identical
rhythms at a plausible offset within the correct clip.

| Window | Unsupported solo A rows | Unsupported matched A rows | Unsupported joint A rows and smallest worst residual in samples |
|---|---|---|---|
| a15/b19 | 4, 8, 13, 17 | 4, 8, 17 | 4 (206), 17 (296) |
| a16/b21 | 2, 4, 6, 11, 17, 23, 24 | 6, 17, 24 | 11 (426), 23 (192) |

For a16 rows 17 and 24, consensus replaced unsupported solo offsets with
supported ones. It also discarded supported solo rows 12, 14, 20 and 22.
The four unsupported joint proposals exceed tolerance even against the
closest equal-length annotation. Missing marks, overlapping calls, multipath
and a wrong peak remain possible. No common absolute clock, drift bound,
direct path or independent wearer labels are available. The 15 ms agreement
band is an empirical search constraint. It cannot measure distance or
establish who called, heard a signal or responded.

## Review diagnostics, 22 December 2026

We read the review **after scoring**. [Addendum](id-tracks-plan.md) at
`430bac0e1` predates the following calculations. The review supplied the
calibrated counts, coverage warning and a swap estimate in advance.

### Is a common offset enough?

For the worksheet check, match equal counts with every corresponding
gap within 120 samples and unique partners both ways within the window.
Use the median B minus A onset of the other links, excluding the query.
This uses other annotations and no audio. On known links it reproduces
the review's 5/9 and 9/13. The full-series labels used to construct this
reference make it a calibration diagnostic.

For the blind check, remove each query before recomputing **all** votes
and rankings. Take the median of at least two remaining joint offsets,
retaining half samples. Never move this estimate to a peak of the query.
For a stricter check first remove each donor triple with any center within
120 samples of any center of any viable query triple. Thus even ±60 sample
windows cannot share a sample across those triples. The mask itself uses
query locations for exclusion. Neither blind check isolates the recording
RMS, unmarked echoes or sounds outside the three centers. The calibrated
check avoids audio entirely.

| Rule | a15 hits / all | a16 hits / all | a15 hits on joint rows | a16 hits on joint rows |
|---|---:|---:|---:|---:|
| Worksheet median | 5/17 | 9/22 | 4/7 | 6/9 |
| Blind median | 5/17 | 9/22 | 4/7 | 6/9 |
| Blind median with peak exclusion | 6/17 | 7/22 | 4/7 | 4/9 |
| Original joint | 5/17 | 7/22 | 5/7 | 7/9 |

Every median issued all 39 estimates. The last two columns condition on
the original screen, which itself uses query peaks. They compare placement
at fixed rows, not independent retrieval performance. Relative to the
unmasked median, joint gained a15 rows 2 and 6 but lost 4, and gained
a16 row 24. Across **all** queries the blind median recovered 14 versus
12 joint. Even the masked median recovered 13. Shared timing accounts for
much of the recovery. There is no overall retrieval advantage here.

### What can be covered?

At the worksheet median excluding each row, a16 rows 2–6 start before b21.
All other projected series fit the recording. This bounds full coverage
at 17/17 and 17/22 under that alignment. Joint proposed 7/17 and 9/17
in bounds. Even allowing any separate constant offset per row, the
spread of B minus A differences must be ≤240 samples to fit all marks.
Only 10 and 14 rows admit such a partner, including a15 row 8 and a16
row 23 beyond the 9 and 13 gap links. These are optimistic upper bounds,
without requiring a common offset or distinct partners. No rows were
dropped retroactively.

### How difficult were the swaps?

| Query → substituted audio | Eligible | Viable | Joint | Viable with three ±1 ms windows |
|---|---:|---:|---:|---:|
| a15 → b21 | 17 | 0 | 0 | 0 |
| a16 → b19 | 22 | 2 (6, 12) | 0 | 3 (6, 12, 22) |

We could not reproduce two viable a15 rows. The two were in the reverse
direction. A separate direct search allowing any first sample ≥4 RMS
and ignoring clipping still found no a15 candidate. The last column
lets the first peak move within ±1 ms of any sample center too. Neither
original swap supplied the three viable rows required to vote. The zero
joint counts are therefore **forced by the input** and offer no evidence
for specificity of the consensus step. Reversing gaps likewise supplied
no viable rows. A decisive control needs a dense rival recording with
many viable triples and independently checked nonmatches.

## Replay

Keep originals outside Git. From the S04 ledger links obtain worksheets
for sw140a_Coda_15, sw140a_Coda_16, sw140b_Coda_19 and sw140b_Coda_21
and FLACs for the latter two. The script checks six SHA-256 digests before
analysis. From the repository root with NumPy, SciPy, xlrd and soundfile run

```sh
python3 -IB experiments/id_tracks.py ../inputs/S04
```

Rows give method, one-based A worksheet row, B minus A offset in samples,
strength and compatible B rows. Summaries give supported, proposed, eligible
and abstained rows. A separate local recount enumerating strict peak
neighbors and directly checking all other offsets recovered every joint
decision in all six runs. Scalar worksheet comparisons reproduced all
support flags. These checks reuse the same data.

The original numerical margins passed on this date, with uninformative controls. Next test the unchanged search on
independent synchronized days with competing callers, blind event labels
from a separate array and verified tracks. Count duplicate B assignments,
misses and false links by date before using any proposed link for identity.
