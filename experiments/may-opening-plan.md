# Can suspect click assignments explain the failure on the May tags?

@Waland2 with OpenAI Codex · 2026-12-20 · exploratory audit of
[T02](../theories/failed/latest-gap.md), [#5](https://github.com/DenisSergeevitch/whales2human/pull/5).

I know the parent results (61 returns, Context 37.17, Update 44.62,
Last 19.49 ms), its extreme examples including sheet 7 row 23,
[W03](../discoveries/paired-starts.md), [#7](https://github.com/DenisSergeevitch/whales2human/pull/7)
and [#108](../theories/failed/early-entry.md). I checked the file list,
a worksheet header and download availability. No new waveform or forecast
scores inspected. Use only the two reused [S04](../SOURCES.md#s04-may-recordings)
dates, [27 first worksheets](inputs.sha256) and [matching audio](early-audio.sha256).
No S01, no new dates, no fitted quantities.

## Freeze the forecast

Maybe B shifts toward A's newest opening, but erroneous timing or attribution
hides it. Alternatively B persists in its own rhythm during shared activity.
Replay the [parent rule](next-gap-plan.md) unchanged on May. Keep every
original slot and every miss. At the second mark of non-focal A, forecast the
first interval of the next annotated tag-wearer B start in (0, 5] seconds.
Require two recent B and one previous non-focal openings completed before A
starts, no intervening B, and the parent's 2 ms conflicts, first-slot rule
and exclusions (including sheet 27). Keep blank roles out. These are local
labels. The previous non-focal source may differ from A. Missing marks
cannot establish silence.

Compare absolute errors in ms for repeating B's last gap (Last), averaging
B's two gaps (Own), and averaging these two with either the previous other
gap (Context) or A's current gap (Update). Average within date then equally
across dates. Hold each tag and all clips from that day together. Report
wins, date and recording deletions, and 999 within-recording circular cue
shifts including identity (parent seed 42, add-one tail). Report all misses
and reasons for exclusion. No test treating calls as independent.

## Try to break the interpretation

1. Check size vs filled timestamps, increasing order, range, reuse of the
   same audio sample and overlapping calls marked as the **same wearer**.
   Also compare the worksheet's inter-pulse intervals if available.
   An overlap challenges distinct turns. It cannot identify the right
   source or prove either mark wrong.
2. Check both clicks in each of the five openings against the 60 kHz
   mono recording, regardless of who won. Borrow #108's 3–20 kHz filter,
   ±2 ms peak search and 16× local power rule. Test the same detector at
   ±50 ms displaced times. Check whether separate marks pick the same peak.
   Report the score and counts dropping any window with a bad size, time,
   shared mark, overlapping wearer assignment, weak or shared opening peak.
   No replacement. This is the main sensitivity, using later information
   for quality control only. Also report the timing/peak screen alone
   and repeat with gaps remeasured at those peaks on surviving slots.
3. Challenge the two-source premise separately. Use #108's within-opening
   correlation ≥.65 for both cue and return, maximum across them <.55.
   Keep only passing cases from the main sensitivity. Recheck with >100 ms
   lead. Similar signals could be copies, echoes or different animals.
   Recordings cannot establish hearing, direct paths or motion.
4. Require ≥20 returns over both dates combined with both represented for
   a verdict on a screen. A nonpositive Context minus Update fails there.
   A possible reversal requires ≥5 ms gain, beating both own forecasts,
   positive gain on each date and a shift tail ≤.05, surviving the source
   and lead checks. Otherwise inconclusive. No result can confirm a new
   behavior on these reused encounters. Independently reconstruct the
   decisive cases from the inputs. Next seek synchronized tags and separate
   blinded source assignments on fresh dates.

Planned command from the checkout with the S04 files outside it, using
Python 3.14, xlrd, NumPy, SciPy and SoundFile.

```sh
python3 -I experiments/may_opening.py "$D" --details
```

## After checking worksheet structure, before pulse searches or rescoring

Rows 52 and 54 of sw140b_Coda_25 are the sole overlapping pair of
wearer labels. They end within 1 ms. [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
mentions the return from 54 to 56. Check all marks of both rows using
the planned detector. Compare their last three peaks, repeating with
±1 and ±5 ms searches and shifting the second row by each nonzero
multiple of 10 ms up to ±100 ms. Shared peaks challenge counting
independent evidence, without establishing the number of animals.
Show the parent score dropping only the overlapping pair's windows.

Use nearest sample (round seconds × 60,000), no interpolation. Check
opening peaks against **all** marks on that clip, including later ones,
and require both clicks of all five openings for the timing screen.
The lead check is cumulative after the correlation check. Rows and
click positions start at 1, counting the header. No altered thresholds
for the main test.

## After the first replay at b2cbbb4

The overlapping rows selected two common peaks (±2 ms) and affected
one forecast. After screening, 59 remained, with errors of 33.9896 ms
for Context and 41.9390 for Update. Only six passed the source check.
A shifted mark cannot select a shared peak when the search windows
are disjoint. Check the last three pairs with largest absolute raw
sample within ±1 ms and **disjoint** nearest-mark windows (±1 ms,
split at the midpoint). Report the weaker/stronger amplitude ratio,
without claiming that a second peak identifies a second source.

A few remaining assignment errors could still drive the loss. In a
post hoc stress test let an adversary see all errors, then remove up
to three more **worksheet rows** from the screened sample. Remove every
forecast using any such row in any of its five positions, without
replacement. For each budget maximize equal-date gains separately over
Context and Last. Show the worst deletions and whether the sign survives.
Also bound the minimum number of individual forecast exclusions for
Update to beat Last by letting the adversary remove arbitrary slots per
date, retaining both dates and ≥20 total. This only addresses discarding
data. It cannot bound the effect of relabeling.
Do not change the forecast or promote a selected improvement.

## Final checks on the same slots, after c445353

Even deleting three worksheet rows optimally left a loss of 0.63 ms
against Context and 10.34 ms against Last. This does not test systematic
measurement errors. [#3](https://github.com/DenisSergeevitch/whales2human/pull/3)
mentions recording limits, [#48](https://github.com/DenisSergeevitch/whales2human/pull/48)
uses alternate May tags and #5 checked cross-tag matches on S01. Check
the following, still exploratory and without changing the main screen.

- Flag any opening with a PCM16 endpoint (−32768 or 32767) within ±2 ms
  of either mark. This is a risk of clipping. Also compare all 140a/140b
  rows in the 27 files by equal length and every gap within 2 ms, ignoring
  labels and clock offset. This may flag chance matches. No pooling of
  matched views. Show the screened score excluding all windows touched by
  either flag. Check the two May 20 tag choices separately with May 23.
- As a specificity check, apply exactly the same correlation thresholds
  to the last B and returning B, in place of A and returning B. A pass
  for this nominal same-source comparison cautions against reading a
  pass as proof of two animals. Also tabulate passes without the two
  flags above. This cannot provide a true false-positive rate.

The endpoint check at 9cdd5eb flags 52/59 windows. Describe this
post hoc by position (A, returning B, any history), consecutive identical
endpoint samples and the same ±50 ms offsets. Check with an independent
PCM decoder. No new exclusions or change to any score.
