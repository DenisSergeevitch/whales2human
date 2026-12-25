# T03 · Can the closing-gap clicks of #348 be recovered in stereo?

**No link passed the frozen gate.** The positive control
(clip 1219 → [S01](../SOURCES.md#s01-dominica-dialogues) row 28) also
matched at +25 ms, so its decoy veto failed and **0 of 7** provisional
candidates could be accepted. A duration-blind prefix check did find
each candidate uniquely, but the full timing pattern also matched at
6–13 shifted positions, and the conditional stereo diagnostic left
**1 of 4** usable contrast pairs, below the three required. Of two
four-click trains that passed in both orders, one reused every peak
and one switched both interior peaks on both channels. The
attribution question in
[#348](https://github.com/DenisSergeevitch/whales2human/pull/348)
stays open.

@aumkara · 2026-12-21 · exploratory retrieval and measurement check.
[Plan](closing-audio-plan.md) `e29bbb3` · [contrast plan](closing-audio-contrast.md)
`7ea66aa` · [reversal plan](closing-audio-reversal.md) `a9b31581` ·
[code](closing_audio.py). We knew #348's reported counts,
the [#2](https://github.com/DenisSergeevitch/whales2human/pull/2)
placements, the [#162](https://github.com/DenisSergeevitch/whales2human/pull/162)
inventory and the [#133](../theories/failed/window-timing.md) crop
results before searching. No forecast of a recipient's behavior and no
new encounters; this checks what the public archive can supply.

## Reconstructing the population

Applying #348's own filters to the seven development dates of
[S19A](../SOURCES.md#s19a-retagged-deployment) — focal-first
deduplication (equal length, every gap differing by less than 2 ms on another same-day
tag), the W01 opening screen, and the first gap ≥100 ms from click nine
onward — reproduced their reported roster exactly: **33 focal events,
30 valid (29 from March 2), and 38 non-focal events, 17 valid**.

| Flow over 2,992 calls on the 13 development tags | Count |
| --- | ---: |
| Shorter than nine clicks | 2,784 |
| Longer than 41 clicks | 1 |
| Opening not eligible | 89 |
| Never reached a ≥100 ms gap from click nine | 46 |
| Duplicate view (S19A line 2556, `090b`) | 1 |
| **Kept events** | **71** |
| — focal: valid / outlier | 30 / 3 |
| — non-focal: valid / missing IPI / outlier / spread | 17 / 4 / 15 / 2 |

The one removed duplicate is a `sw090b` view (line 2556) of a train
already kept from `sw090a` (line 2261) on March 31. The 71 events
span seven tags and five of the seven development dates. S19A line
3313 has a zero 18th interval; it stays in the roster but cannot
enter either timing search.

| Date | Tags with events | Focal valid / total | Other valid / total |
| --- | --- | ---: | ---: |
| 2014-04-16 | 106a | 0/0 | 2/9 |
| 2014-04-24 | — | 0/0 | 0/0 |
| 2014-04-29 | — | 0/0 | 0/0 |
| 2015-03-02 | 061b | 29/32 | 2/6 |
| 2015-03-19 | 078a, 078c | 1/1 | 1/3 |
| 2015-03-26 | 085a | 0/0 | 7/10 |
| 2015-03-31 | 090a, 090b | 0/0 | 5/10 |

## What the archive offered

None of #2's 47 indexed placements intersects an intact roster event.
Among 219 public stereo 120 kHz files, **16** sizes match a whole
event's padded span within two frames. All are on 2015-03-02, split
between two recording labels. The row and file lists correspond in order.

| S19A recording | Lines | Candidate clips |
| --- | --- | --- |
| `sw061b001_124` | 2, 3, 38, 39, 42, 45, 46, 48, 50, 51, 52 | 1204, 1205, 1223, 1224, 1225, 1226, 1227, 1228, 1229, 1230, 1257 |
| `sw061b001_3872` | 119, 121, 123, 124, 129 | 1305, 1306, 1307, 1308, 1335 |

Following the frozen priority (valid focal by source line, then valid
non-focal, then invalid; one file per event; budget first), we fetched
**five new WAVs** — 1204, 1223, 1224, 1227, 1228 — for 4,979,904
bytes. With the seven previously held clips this uses 11,441,508 of the
12,000,000-byte cumulative cap. The smallest of the nine remaining
matches (lines 42, 50, 51, 52, 119, 121, 123, 124, 129) costs
968,416 bytes, more than the remaining 558,492. Every fetched file
matched its [#162](lead-runs/clips.sha256) hash and RIFF header.

## The frozen gate and its failure

For each candidate the detector required, on both channels, the largest
absolute first difference within ±1 ms of every annotated click, at
least eight times the channel median, with peak residuals spanning ≤1 ms
— and failure at ±25 and ±50 ms and under time reversal.

Seven events passed the pattern at their length-implied position:
lines 2, 3, 38, 39, 45, 46 and 48 (all focal, valid; 129 marks, of which
16 follow the long gap). But the required positive control — 1219
mapping to S01 row 28, known from the earlier [#173](https://github.com/DenisSergeevitch/whales2human/issues/173)
search — **also passed at +25 ms** on both channels. Under the frozen
rule the control fails, so **none of the seven is accepted**. They
remain provisional links to one recording, `sw061b001_124`. Each of
these seven also matched the same marks in S01. The competing
five-click placement in 1228 (S01 line 374, S19A line 370) failed.
Removing 2015-03-02 leaves 33 roster events and zero length matches.

## How unique is the timing?

Scanning every integer millisecond from −450 to +450 ms (skipping
|shift| < 5 ms) with full-file thresholds, every candidate matched at
6–13 shifted positions — **66 shifted matches in total**, and the
control 1219 matched at 18. Shifts of +7, +10 and +16 ms passed in all
seven files. Adjacent shifts can reuse the same peaks, so this is a
stress count, not a chance probability; but a 1 ms peak window alone
clearly does not pin these placements.

Hiding duration changes the picture. Cutting every clip at exactly
1.300 s and testing the first nine clicks of every intact roster event
at +500 ms with prefix-recomputed thresholds, each of the seven files
matched **exactly one** event — its own — and the other five files
matched none: 7 hits in 840 tests (70 intact events × 12 files). The
links are unique under a duration-blind rule, which is necessary but
not sufficient: the detector still passes shifted full patterns, and
the seven events share one date.

## Can stereo separate another annotated voice?

Conditional on the seven provisional links, we projected every complete
other-role train of ≥4 clicks on the same tag into the assumed windows
with 5 ms margins. Four such trains exist (S19A lines 40, 44, 47 and 49,
all `Whale 2`, four clicks each). Only **one** (line 49 in clip 1228)
passed the original timing gates on both channels with clean marks.
Line 40 failed at the projected position. Lines 44 and 47 passed
both forward and with the intervals reversed. The six flags in each
`contrast` line refer to 0, −50, −25, +25, +50 ms and reversal, in
that order. Both rows read `100001`.

For each projected mark we measured interchannel balance (10·log10 of
the right/left energy ratio in a ±1 ms difference window) and relative
delay (frame offset of each channel's largest difference). Each group's
score is its median distance from the wearer's own regular-click center
(`|Δbalance|/3 dB + |Δdelay|/1 frame`):

| Clip | Wearer line | Other-role line | Timing gate | Placebo | Tail | Other role |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| 1224 | 39 | 40 | failed | 1.1916 | 4.5300 | 3.2215 |
| 1226 | 45 | 44 | reversal also passed | 0.0590 | 0.0709 | 4.8205 |
| 1227 | 46 | 47 | reversal also passed | 0.0217 | 0.0060 | 2.4941 |
| **1228** | **48** | **49** | **clean** | **0.5301** | **0.6641** | **3.8077** |

The diagnostic required the other role to score above the placebo in
**every** clean pair with **at least three** clean pairs. One clean pair
is below the floor, so **no attribution claim is possible**. Leaving
out clip 1228 leaves zero; removing any other single clip leaves one.
Removing the only date leaves no pairs. In that
single pair the post-gap tail (0.6641) stayed close to the wearer's own
regular clicks and far from the other role's train (3.8077) —
consistent with the caller continuing, as #348's spacing analysis
assumed, but one pair cannot establish it. Under the stricter 40 ms
reverberation guard the four trains sit 9.2–16.3 ms from wearer marks,
so **zero** pairs qualify. In the three unclean pairs the other role
also scored far above the placebo; their projections are unreliable,
and in one of them (1224) the tail moved toward the other role's
signature — shown for transparency, not as evidence.

## When reversal tests the same peaks

We expected **both** double passes to pick the same peaks in either
order. Only one did. We reversed the gaps, keeping the first and last
clicks fixed. We compared the exact frames of the largest absolute
first differences, picking the first maximum in a tie. A frame here
is 1/120,000 s. The table counts only the two interior clicks per
channel because the endpoint windows stay identical by construction.

| Clip · S19A line | Detection forward / reversed | Interior window shifts (frames) | Same interior peaks, left / right |
| --- | --- | ---: | ---: |
| 1224 · 40 | fail / fail | −1346, −1346 | 0/2, 0/2 |
| 1226 · 44 | pass / pass | +672, +671 | 0/2, 0/2 |
| 1227 · 47 | pass / pass | +18, +18 | 2/2, 2/2 |
| 1228 · 49 | pass / fail | +2073, +2073 | 0/2, 0/2 |

On line 47 the windows moved by just 0.15 ms. The two orders picked
the **same four frames** on each channel. On line 44 the interior
windows were disjoint from their forward counterparts. The selected
peaks moved by 751 and 758 frames on the left and 764 and 771 on the
right. Different peaks can also satisfy the detector. We cannot
identify their origin. Omitting 1226 leaves 1/1 double passes with
complete reuse; omitting 1227 leaves 0/1. Dropping any other single
clip leaves 1/2. All are on 2015-03-02; removing it leaves no test.

In the seven provisional focal trains, reversal kept both endpoints
in every channel and changed all 115 interior selections per channel.
All seven failed reversal. In the 1219 control, shifting by +25 ms
changed all five selections per channel and still passed. That
failure stands even if reversal sometimes repeats the forward test.

### Can timing alone rule out complete reuse?

For each mark let `d` be the reversed center minus the forward
center, in frames rounded separately. Both endpoints give zero.
With peaks exactly at the forward centers, the reversed residuals
are `−d`. They pass the timing rule exactly when `max(d)−min(d) ≤ 120`.
Allowing **any** one set of peak frames that passes both orders raises
the bound to 240. Necessity follows because `d` is the difference
of two residual series, each with range at most 120. For sufficiency
place each peak `floor(d/2)` frames from its forward center. Both
residual ranges are then at most 120 and both include zero, so all
peaks lie inside the respective ±120-frame windows. This tests
timing feasibility only. The audio may have no peak there.

We checked 2,462 [S19A](../SOURCES.md#s19a-retagged-deployment)
rows on one recorder per development date, starting each pattern
at +500 ms. Exclusions in order: fewer than four clicks, missing
or nonpositive interval, then any interval below 15 ms. Each count
triple gives **eligible / perfect forward peaks pass both orders /
complete reuse is feasible**, with the middle group included in the last.

| Date · tag | Excluded, in order | Four clicks | Five or more |
| --- | ---: | ---: | ---: |
| 2014-04-16 · 106a | 0 / 1 / 1 | 28 / 2 / 2 | 75 / 0 / 1 |
| 2014-04-24 · 114b | 0 / 0 / 1 | 0 / 0 / 0 | 49 / 0 / 0 |
| 2014-04-29 · 119a | 2 / 0 / 0 | 0 / 0 / 0 | 93 / 0 / 0 |
| 2015-03-02 · 061b | 32 / 6 / 20 | 210 / 5 / 13 | 1002 / 0 / 0 |
| 2015-03-19 · 078a | 0 / 0 / 3 | 3 / 0 / 0 | 176 / 0 / 0 |
| 2015-03-26 · 085a | 0 / 4 / 4 | 3 / 0 / 0 | 416 / 0 / 1 |
| 2015-03-31 · 090a | 0 / 0 / 3 | 1 / 0 / 0 | 329 / 0 / 0 |
| **Total** | **34 / 11 / 32** | **245 / 7 / 15** | **2140 / 0 / 2** |

March 2 accounts for 210 of the 245 short trains. Without it,
2/35 four-click and 2/1,138 longer layouts permit reuse. Across all
single-date omissions the possible counts range from 2 to 15 and
1 to 2, respectively. Both longer examples have five clicks (lines
1749 and 3267). No layout with six or more permits complete reuse in
this subset. These are counts of annotations. They do not measure
how often an unrelated signal passes or establish a minimum call
length for identifying a source.

## What this leaves open

- The public S07 archive cannot support #348's attribution question
  under our frozen gate: its own positive control fails the decoy veto,
  and only one date yielded candidate lengths under these assumptions.
- Before quality exclusions, other-role windows scored 2.49–4.82
  against 0.02–1.19 for placebos. Three of the four placements failed
  timing controls. Distinguishing the sources would need a
  mapping from excerpt to recording time, several dates, and more
  clean contrast pairs than we could verify.
- Nine length matches remain untested, including the only valid non-focal
  development case above #348's tail threshold (line 52, clip 1257).
  No other date supplied a candidate for waveform testing. The release
  supplies no verified recording clock for these files.

## Checks against later work, 2026-12-22

These are checks after scoring. The detector and its failed control
are unchanged.

- **One duplicate.** The roster above used the original gap-only
  rule. [The timing review of #348](https://github.com/DenisSergeevitch/whales2human/pull/348#discussion_r4995539131)
  prompted a second requirement. To check it, pair all `090a` and
  `090b` rows with equal click count (at least four) and every gap
  differing by less than 2 ms. Of 179 pairs, 176 start differences
  round to −1,450 s (`090b` minus `090a`). For lines 2556 and 2261
  the difference is −1,449.6488 s, within the 1.5 s tolerance.
  The one exclusion stands. It says nothing about which animal called.
- **Two ways of linking clips.** Following
  [#914](../theories/current/stereo-caller-label.md), order S19A
  lines 2–219 by recording in order of first appearance, numeric
  `Whale` and line. Pair with 1204–1422, skipping 1390. All 16
  length candidates agree. [#1011](s07-join-audit/README.md)
  warns about other sample rates. Its [catalogue](s07-join-audit/clip-rows.csv)
  links control 1219 to `DominicaCodas.csv` line 4945, the ID on
  S19A line 28. None of the 16 candidate rows has a matching ID
  in that catalogue of calls up to ten clicks long. All twelve files
  inspected here are 120 kHz stereo. Agreement on order cannot verify
  a recording clock or rescue the failed control.
- **Shared audio.** Six of the seven provisional clips (1204, 1205,
  1224, 1226, 1227, 1228) are among the 18 forecasts in
  [#619](../theories/current/post-ending-audio.md). That test found
  no qualifying continuation after the annotated **last click**.
  Here we asked about clicks **inside** the annotation, after its
  first long gap from click nine. These analyses reuse one encounter.
  [#1318](https://github.com/DenisSergeevitch/whales2human/pull/1318)
  tests counting with known crop boundaries on 20 different clips
  from the same tag and date.

## Reproduce

Keep data outside the checkout. Use [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues)
`7228c8e` at `$D/S01/sperm-whale-dialogues.csv` and
[Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment) `aab40e2`
at `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` (`S14/` also works).
For [S07, Paradise et al. and DSWP](../SOURCES.md#s07-wham-clips), save the
file inventory for [revision a2e5d6dd](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
as `$D/S07-metadata-a2e5d6d.json` (Hugging Face `dataset_info` with
`files_metadata=True`, serialized as a `siblings` list of objects with
`rfilename`, `size`, `lfs.size` and `lfs.sha256` for each WAV).
The audio stages also need
the 12 WAVs in `$D/S07` (1204, 1205, 1219, 1223,
1224, 1226, 1227, 1228, 1266, 1278, 1302, 1413 — 11,441,508 bytes,
hashes in [#162](lead-runs/clips.sha256)). Python 3.11+, standard
library. From the repository root:

```sh
python3 -I experiments/closing_audio.py "$D"            # screen, no audio
python3 -I experiments/closing_audio.py "$D" --audio    # + frozen gate
python3 -I experiments/closing_audio.py "$D" --contrast # + diagnostics
python3 -I experiments/closing_audio.py "$D" --reversal # gate + peak frames and timing bounds
```

Expected: 114 lines for the screen (71 events, 16 links), 154 with
`--audio` (32 link tests, 7 candidates, `control 0 unique 7 accepted
0`), 345 with `--contrast` (12 prefix lines totalling 7 hits, 8 shift
lines with 66+18 shifted matches, 145 mark lines, 18 scores, 4
contrast and pair lines). SHA-256 of the three outputs:
`1c4fbfcf…1afc2a76`, `84afb39d…36b01e9d`, `6570a540…6b18a798`.
No manual decisions after download. A separate NumPy recount
(`verify_closing_audio.py`, task-local) reproduced every event flag,
link, shift, mark, score and pair from the CSVs and raw PCM, including
the 71-event flow, the 16 length matches, all 840 prefix tests, all
7,136 shift-window checks, and the control failure at +25 ms.

`--reversal` prints 2,590 lines (SHA-256
`346fb7a1ca34f6edf1f5ad01b12de9cfa1bd16bf6c5dbddd5e1f290bb82711af`).
After the 154 gate lines, `centers` gives the six flags and frame
shifts. `reuse` lists clip, line, channel, mark count, same peaks,
same interior peaks and both lists of zero-based peak frames.
`layout` gives line, tag, clicks and range of `d`. The 15 `counts`
lines follow the table columns for all dates, each tag and each
omission. A separate raw-PCM and CSV check reproduced all 300
channel-by-mark comparisons and tested all 2,385 layouts by solving
the window and pairwise residual inequalities directly. It also
checked 11 synthetic cases including both sides of the 240-frame
limit. Both calculations reuse the same recordings.
