# T01 · Fast opening vs the listener's own prior movement

**Question.** When another whale's first five clicks arrive in under 0.500 s,
does a shallow tag wearer become at least 3 m deeper 20 s later more often than
its own depth, speed and pitch before the first arrival already predict?

**Closest result.** [F05](../theories/failed/fast-listener.md): 0/9 fast and
2/28 slower cases on the seven S01 development dates; Brier gain −.00001585
against a +.01 target. The same dates and S06 pressure files are reused here.

**Shared encounters.** The seven S01 development dates and the same S06 tag
views used by the earlier listener plan. The six later dates are not scored.

**What would distinguish the explanations.** A positive Brier gain with a
positive fast slope on dates where the wearer was not already turning down,
and a day-order rotation tail at or below .05, would keep the sound in the
model. A nonpositive gain, a negative fast slope, or a tail above .05 leaves
the movement-only explanation in place.

**Plan.** Hold out each whole date in turn. Fit a ridge linear-probability
history model (depth, 5 s speed, 1 s mean pitch, pitch change, time shallow,
recent wearer and other starts) on the other dates, then add only the fast
flag. Report the mean Brier gain, the per-date fast/slow outcome table, every
forecast at 0.5, and a descriptive rotation of the fast labels within each
tag's time order. No fitting decision uses the held-out date.

**Frozen script.** `experiments/t01_listener_opening_vs_movement.py` reads the
S01 dialogue CSV and the S06 10 Hz files named in
`experiments/inputs.sha256`. It abstains when the wearer was already descending
≥0.2 m/s or had mean pitch ≤−5° at onset or decision, and when coverage fails.

**Result.** Not yet run: the S06 `.mat` inputs are absent from this machine.
The patch records the frozen comparison and the missing-input report so the
run can be reproduced when the files are available.

**Next step.** Place the seven S06 files under `S06/`, run the script, and
report the gain beside the F05 baseline. If the gain is nonpositive or the
rotation tail is above .05, the finding is a documented negative result.
