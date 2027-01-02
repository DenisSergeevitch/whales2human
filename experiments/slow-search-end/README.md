# T-3649 replay

[Result](../../theories/failed/slow-search-end.md) · [Plan](plan.md) ·
[Full flow and cases](output.txt) · [Recount](check.txt)

Use Python 3.11+ with NumPy. FILE is experiment_clean.RData from
[Burslem, Miller and Isojunno, OSF v1](../../SOURCES.md#s2648r-norwegian-sound-intervals)
(CC BY 4.0, 3S field and acoustic audit teams). Keep it outside the tree.
[archive.py](archive.py) adapts @gulldan's [#2648 reader](../click-imprint/intervals.py)
to return tag names. Both commands check SHA-256
22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9
and read primitive XDR columns only. No manual step after download.

```
python -I experiments/slow-search-end/score.py FILE
python -I experiments/slow-search-end/check.py FILE
```

The first command prints output.txt. The second uses GMTtime directly,
sweeps start and end boundaries for each tag, finds cues by receiver run
and checks every primary case against output.txt. It prints check.txt.
It shares the primitive reader and independently reconstructs the
primary matches. The BUZZ check is post hoc. Ranks start at one in
time order for slow marks and merged regular runs separately.

## Definition and flow

Use the seven groups in the plan following the [paired inventory](../norway_pair_separation.py).
Keep dates, both directions and simultaneous views together. No model
training, holdout or inferred non-detections. Predict an annotated RC end
within (0,15] seconds from an SC mark on another tag. Times use sfromtot
plus each tag's median GMT origin rounded to milliseconds. All origins
pass the one-second consistency screen. This does not measure between-tag
clock drift. No propagation adjustment. Travel delay and the detection
of a close sound on both tags can put a supposed response out of order.

Fifteen tags supply 1,047 SC starts and 10,847 positive RC intervals
(10,805 after union). Considering both companions in the trio gives
1,205 directed opportunities. Exclude 974 with a previous SC at most
60 seconds earlier on A, 63 outside common list spans with the required
history and follow-up, and 112 without a B run at least 15 seconds old.
Of 56 candidates remove one later cue in the same run and one with no
control. No sender ties. The span runs from first to last annotated
start. It is a support screen only. Positive RC intervals include their
start and exclude their end. Merge touching and overlapping intervals.

Use the latest earlier run on B still active at the same age, requiring
the whole comparison window to precede issue and both lists to span
the control from -60 through +15 seconds. Reject controls with any
listed SC in that window on either side. This is a retrospective
comparison of archived annotations. Nearby activity, shared exposure,
clock error and switching annotation types can all alter the contrast.
Shifts move the sender list and its span together. The -15 second check
uses future cue knowledge solely as a control. Screen removes near copies
before picking the first cue. See the [plan](plan.md) for the decision.

For the illustrated subset use only the rank mapping in
[#2648](../click-imprint/attribution.md) from Oliveira et al.
[S378O](../../SOURCES.md#s378o-male-slow-clicks) and Oliveira's thesis
[S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins).
No new reading of figures or sound. The original direction evidence
concerns the sender and cannot establish what another animal heard.
