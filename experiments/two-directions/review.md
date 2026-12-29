# Audit requested in [review](https://github.com/DenisSergeevitch/whales2human/pull/2053#pullrequestreview-6490810482)

27 December 2026 · @Nafarion with OpenAI Codex. Reproduction of
[the published run](https://github.com/Nafarion/whales2human/tree/2202deb768ad39bb282a4f65b1dd1175e2907916/experiments/two-directions).
All scores known. Same four S08K dates as [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171),
same 8 and 11 development groups as [the plan](plan.md), no reserved
data or new observations. This can detect transcription, selection
and weighting errors. It cannot resolve hearing or identity, establish
a null effect or change the progress bar. No applicable additional
S08K or ADEON entry found in the known faults list.

## Before the recount

Keep the [original windows, tests and exclusions](pacific/plan.md).
The prose in portable.md mislabels the peer inputs. Check columns
9–12 against the actual fits and the plan (A log gap and retained
fraction, then C log gap and retained fraction). Do not refit with
a different design. Export all 137 real outcomes with the forecast
and track start times and both past delay medians and MADs. Verify
the row identities and features against a second construction on
integer clocks, and compare with already merged tracks where possible.
Report unmatched observations. Check that removing future clicks
from the released detections leaves the histories unchanged. This
does not test the original detector.

Refit both screens from the 19 moments and the exported table alone.
Reproduce date MAEs, date swaps and exact multinomial masses. Check
against the original summaries and direct fits. Investigate any
changed key, feature or loss discrepancy above 1e-8, or change in
mass at published precision. As a sensitivity check, hold each fit
fixed and drop each date and each distinct target track (date and
first detection) in turn. Reweight surviving dates equally. Report
ranges and sign reversals against the scene and against persistence.
Tracks can recur or split. The deletions test leverage, not biological
independence. No new threshold for the scientific claim.

## Repeat the review from the repository alone

From the repository root with Python 3.12 and NumPy 2.3.5, run

```bash
OPENBLAS_NUM_THREADS=1 python -I -B experiments/two-directions/review.py --merged
```

[review.py](review.py) reads [targets.csv](targets.csv) and
[moments.json](moments.json), verifies both digests and applies
[the original fit and enumeration](portable.py). No detector,
audio, contributor fork or network access required. Leave assertions
enabled. Omit `--merged` to skip the additional timing check against
[the three dates on main](../beat-pace-trains.txt).

### Reading a row

One row per observed forecast, in the order of the four dates in
[the manifest](../beat-pace.sha256). Of 347 choices, three failed
the history echo check and 207 had no usable outcome. Nothing is
imputed. The remaining 137 rows include 80 distinct date/time
pairs and 96 distinct B tracks. Key by date, forecast and B start.

- Columns 1–5 give the recording date, cutoff t and first detection
  of each complete track in B, A, C order. Times in seconds from
  that date's S08K origin, **not** UTC seconds of day. Here first means
  track start, even if it precedes the history. Multiply by 100000
  and round to join on the integer first click in beat-pace-trains.
- Columns 6–18, in fit order, give the 13 inputs. For B in [t−20,t)
  take the natural log of the median retained gap in seconds, MAD
  of natural log gaps about their median, fraction of adjacent gaps
  retained and click count after repeat removal. Then subtract
  [t−40,t−20) from [t−20,t) for each of those four. For A then C
  give the newer log median and retained fraction. Last is the
  average of their two changes in log median.
- Columns 19–21 give those changes separately (A then C) and B's
  log median in [t+2,t+22) minus its newer log median. Only the
  last is an outcome. The update adds slope times A minus C change.
- Columns 22–33 give the median and unscaled MAD of projected
  hydrophone delay in ms for each track B, A, C, older then newer.
  Use all clicks after repeat removal in each history window, even
  if an adjacent gap is rejected. These are delay summaries, not
  angles or locations. Precision is five decimals for clocks and
  delays and twelve for inputs and outcome.

### Independent checks and limits

The merged file stores gaps and 10 s direction summaries. Using its
integer click times, all 130 targets from July 16, September 18 and
October 28 matched on the 13 scene columns, both changes and outcome
(maximum absolute discrepancy below 6e−12). The seven July 31
development cases are absent there. The merged file cannot verify
the original 20 s delay MADs or reselect every eligible track.

For the full row check, use the four real S08K tables under the
[versions and terms here](../../theories/failed/two-directions.md#credits-and-access).
Set D as in the [full replay](../../theories/failed/two-directions.md#replay).
Only the four real files are required for these commands.

```bash
set -eu
E=experiments/two-directions
python -I -B "$E/pacific/export.py" "$D/S08K" --prefix > "$D/rebuilt.csv"
cmp "$E/targets.csv" "$D/rebuilt.csv"
python -I -B "$E/pacific/crosscheck.py" "$D/ade" "$D/S08K" "$PWD" --rows-only
```

The [second construction](pacific/crosscheck.py) shares the tracker
but uses integer clocks, separate windows, choices and echo checks.
It matched all 137 keys and all 28 numerical fields after the keys
and start times, including the delay summaries (maximum absolute
difference below 6e−12). The optional prefix test reproduced the track indices for **all 80
cutoffs** (22, 6, 26, 26) using only detections strictly before
the cutoff. Every eligible track already has at least 22 clicks,
above the tracker's 18-click threshold. Unlike the
[10 s pace calculation audited in #3363](../../theories/failed/pace-cutoff.md),
we slice the track **before** differencing and filtering gaps.
The older and newer 20 s windows use only gaps wholly inside each
bin. No feature uses the merged file's precomputed pace or direction. The outcome still
determines which rows can be scored. Neither check validates the
detector on truncated audio or why follow-up was missing.

### Refits and deletions

Rebuilding the [19 summaries](portable.md#rebuild-the-summary)
from the previously verified development cache gave identical bytes.
[A direct fit](pacific/test.py) and the table replay agree on all
daily errors to 1e−8. The reader checks all 24 daily MAEs against
the direct output rounded to eight decimals and checks both exact
counts of improving draws. These reference values enter only the
checks, never the fit. The gain is scene MAE minus updated MAE,
averaged equally over recording dates. See [daily gains and original
scores](../../theories/failed/two-directions.md#same-hawaiian-histories-two-atlantic-training-sets).
The catalogue update beats 1 of 16 date sign patterns and the
past-screened update beats 15. The exact masses improving the scene
are 4,682,939 / 16,777,216 and 198,960,911,783 / 285,311,670,611
(27.91% and 69.73%). These count ordered training group draws,
not independent tests. A second local enumeration using separators
between draws, raw second moments and standardized ridge equations
gave the same integer counts.

| Training screen | Omit one date, gain range | Omit one B track, gain range |
| --- | ---: | ---: |
| Catalogue | −.000903 to −.000390 | −.000906 to −.000104 |
| Past | +.000666 to +.001103 | +.000696 to +.001026 |

Neither comparison to the scene changes sign in any deletion.
Against simply carrying forward B's interval, both updates lose on
the full four dates, but each wins in two of four date deletions.
Deleting one B track flips that comparison in 2 of 96 cases for
catalogue and 7 of 96 for past. A track deletion removes only its
targets, not its appearances as a neighbour. The difference between
training selections persists, whereas the ranking against carrying
forward is sensitive to which Hawaiian records are scored.
