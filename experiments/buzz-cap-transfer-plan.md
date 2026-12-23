# T-742 follow-up · How much multiplicity survives minute binning?

@weals-theater with Codex. Exploratory calibration on separate
annotated deployments using **two simulated grids per event list**.
A real paired-instrument replication requires another independently
documented same-wearer pair and both sets of annotated times. No
such pair has yet been verified. [T-742](../theories/failed/buzz-cap.md)
already established a minimum of 33 multi-start bins on 250, zero on
248, and the corresponding edit counts. Those are lower bounds.
This checks how informative that minimum is when the starts are known.

## Before scoring

Use Isojunno and Miller's [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables),
SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
Read only IsojunnoMiller_2018_btab.csv in memory. Before this test
we checked fields and support, 3,715 named rows on 28 tags among
103,294 rows. Previous movement studies used these annotations.
No onset multiplicity scores inspected. Take all named finite
`sfromtot` starts on their own deployment clock, counting coincident
times on one tag once. Exclude unnamed rows. Do not fill gaps with
assumed acoustic silence. All counts refer to the listed events.

Use half-open 60-second bins anchored at recording zero and 35.2 s
after it, matching the relative clock phase on 250. Include every
event, with one blank padding minute on each side of the list on
both grids. Blank padding denotes absence from this finite list.
Count the bins containing ≥2 starts across the two grids. Then hide
the counts and keep only positive flags. Recover the smallest possible
number of multi-start bins consistent with the flags. Compare that
minimum to the known number, not to a claimed biological truth.

## Decision and challenges

We predict that the lower bound recovers ≥50% of known multi-start bins
in aggregate and reaches 50% on at least half of informative tags.
A tag with no multi-start bin abstains from ratio scoring. Require
at least ten informative tags, otherwise unresolved. A failure on
either criterion retires this sensitivity claim. A minimum above
the known count anywhere is a coding or input error. Stop and trace it.

Repeat at zero phase (expect zero minimum), 10, 20 and 30 s, then
at the primary phase with only `filtBool1` true. Show pooled,
per-deployment and leave-one-year-out ratios. Tags may share days.
No fitting or holdout. Independently recount using a second interval
algorithm and a separate time parser. This comparison cannot evaluate
detector dependence, clock drift or actual unmarked buzzes.
Run `python3 -I experiments/buzz_cap_replay.py "$ZIP" --details`
and `python3 -I experiments/buzz_cap_replay_check.py "$ZIP"`.
