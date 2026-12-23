# Can one hydrophone find the next click without a return time?

Freeze before new scores. Reuse #1668 first/last and middle panels separately.
Same stereo histories and conditional targets, two attempts per trial. Use only
channel one after four supplied marks on each path. Search from strictly after
A4 + 50 ms through each path's own fourth mark + 1.5 s. Use #443 mono power
peaks before any stereo tests. Use #1668 timing window (median gap plus or
minus max of 30 ms and twice gap MAD) with or without the same two-radius
spectrum veto. Pick closest to expected time, earlier on ties. Reject both
if they pick the same peak. Score within 1 ms of own mark. Count other path
hits separately. Remove each target's candidates in that tolerance in turn
and repeat both choices. Any remaining call for the masked target is a
replacement, not necessarily a wrong animal.

Require at least 90% pooled agreement among suggestions, 30% correct of
all targets and at most 5% replacement calls of all targets on each panel.
Report day and disjoint checks and timing at matched suggestion counts
(rank by absolute time error to forecast within file). Audit attempts outside
the paired sample without treating missing references as negatives. Dates
recur and neither path attribution nor species is ground truth.
