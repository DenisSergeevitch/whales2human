# Does stricter peak detection improve held-group filtering?

Exploratory review follow-up to [#1480](id-clutter.md) by @alitsvin
with Codex. Thanks to @yesetsissenov for testing stronger detection
in #1477. We already know the reviewer's findings, the #1477 settings
audit, the original filter result (131 hits in 426 alerts), and the
#1508 forward suppression result (135 in 428 on Remote). The new
comparison refits the event filter on strict detections. No scores
from that refit have been inspected. The settings were informed by
these recordings. Group holdout cannot make this independent validation.

## Four fixed searches

Use all 33 [S62R](../SOURCES.md#s62r-remote-codas) Remote files,
5,820 marks and 592 eligible ABAB or ABBA windows. Preserve the
[original plan](id-clutter-plan.md) and its pinned #1472 and #1477
scripts. Keep id_clutter.py unchanged at 1bd77d724. Channel one,
96 kHz, offline filtering, 100 ms robust noise scale and absolute
local maxima are common to all arms.

* **Original.** Detect at eight times the noise scale. Suppress within
  ±6 ms by descending amplitude, earlier first on ties. Apply the
  original learned filter.
* **Strict alone.** Copy the #1477 review script's stricter function
  (id_detector_settings.py SHA-256
  4d3460ae851c158250174bd77ec30b5c47603bec3b558a394222059a5ba0b9ae).
  Require at least 24 times the scale and suppress within ±10 ms
  by descending amplitude. Keep every surviving detection.
* **Strict refit.** On those same strict detections recompute all
  #1480 features, including neighbor context, and training labels.
  Fit the identical event filter anew within each fold.
* **Forward.** On original learned survivors keep the earliest and
  remove followers through 10 ms after the last kept peak, as in
  #1508. Skipped peaks do not extend the exclusion interval.

For each learned filter hold out each of the 14 recording groups in
turn. Match training peaks one-to-one within ±2 ms on the remaining
13 groups. Repeat the original standardized logistic fit and retain
scores at least the ceil(0.80 × training matches)-th highest among
training matches. No held-group labels inform the cutoff or features.
No parameter search or matched-count resampling.

Repeat matching for scoring each arm. Reassemble consecutive four-peak
windows from scratch under #1477 duration, edge, feature and duplicate
checks. Use one fixed #1472 timing, level and shape classifier trained
only on the 2,062 S04 windows. Emit ABAB or ABBA at winning probability
≥0.80. Exact hits require four consecutive eligible reference marks and
the correct partition.

## Decision and losses

The primary comparison is exact F1 of strict refit against original.
Require strictly higher pooled F1 and a strict advantage after each
single recording-group deletion with predictions fixed. Also require
pooled exact precision ≥50% and recall ≥20%. Any failed condition
rules out recommending this change. Show both controls and their
deletion comparisons separately. Never switch the primary arm.

Report peak counts, aligned marks, event precision and recall, reachable
positives, hits, alerts, exact precision, recall, F1, nonmatching alerts
per recorded minute and hits gained or lost against original. Include
each file and group, accounting for losses from missing marks, intervening
peaks, ineligible windows, abstentions and wrong partitions. A wrong
partition incurs both a miss and an incorrect alert. Include files
with no positives or alerts. Overlapping windows reuse peaks and
recording groups approximate encounters. Nonmatches could be genuine
unlisted calls. This evaluates worksheet agreement only.
