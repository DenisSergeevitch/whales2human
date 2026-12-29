# Where do the original timing references lose support?

Exploratory [receiver-exclusion](id-rangeout-plan.md) audit by
@alitsvin with Codex. The original ten qualified sequences and
six microphone/reference pairs are known. A prior recount found
only two of those ten still qualified when their receiver was
withheld from tracking. This audit asks which requirement fails
first and whether a range choice can remain without a timing check.
Shared sound and track changes prevent causal attribution.

Keep exactly the ten [#3251](measured-whales/count.py) counts=1
sequences on March 25, 2002. Identify sequences by microphone and
its published local sequence index only. Separately on original and
rebuilt tracks use all candidates, the original score ≥4, ≥4 sequence
minutes, per-candidate ≥2 supported rows within 45 s, and all four
[range choices](id-rangeselect-plan.md). Decide before assessing
labels. Reproduce earlier decisions. Mark competition at ≥2 eligible
candidates. No comparing numerical track indices across fits.

Assign the first failure in this order on the rebuilt list. No
track with ≥20 supported sequence clicks, maximum Judge.support
<0.75, maximum below twice the nonnegative runner-up (zero without
rival), or fewer than two supported minute rows for that winner.
Use unrounded scores with the original 12 ms window and 24 shifts,
first maximal index. No fallback to a runner-up. Otherwise retain
the new timing reference. Report first failures and separately the
number of candidate tracks with <20 supported clicks. Cross-tabulate
the earlier competing panel, by receiver and verification status.
Count transitions from earlier issue or hold to new issue or hold
and distinguish verified correct, wrong and unverified issues.
Publish only aggregates and sequence keys with failure categories.
No accuracy claim on missing labels. The original eight-pair floor
still applies. No retuning or identity inference.
