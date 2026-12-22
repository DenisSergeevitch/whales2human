# Can pressure alone reproduce the shared-click offset in Norway?

21 December 2026 UTC · @weals-theater with OpenAI Codex · exploratory

[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
adds **4230.11 s** to tag B to express search click times on A's
clock. On these tags the delay of shared runs reportedly varies by
about 2.5 s. A relative offset inferred from shared clicks may include
propagation, source switching or drift. A separate pressure lookup
could check the offset without choosing which whale made a sound.
Other possibilities include resampling, depth bias and differences
between UTC labels and actual sensor time.

## Evidence and prior access

One 3S experiment, two animals, sw19_241a and sw19_241b, 29 August
2019, already studied in [#164](https://github.com/DenisSergeevitch/whales2human/pull/164),
[#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
and #429. Use only S160W mtab ind, datetime and depth_first and the
cue-rate supplement S429C (also called S300T) sss, tag and z, pinned
in pressure-time.sha256. Wensveen et al. Tables 1–2 give tag-on
minutes and depth at the start of each minute. We know these reports,
the public offset, headings of both files, S160W schema and tag list,
and prior results on other deployments. No new offset or joined
pressure scores examined. Independent of matching clicks across tags,
but both products may share the same sensors and processing. An
end-of-record measurement check. No listener, call attribution,
behavioral outcome or forecast horizon.

## One test

Fit the UTC origin O of each click list separately. The lookup for
an S160W time T is the linearly interpolated click-table depth at
elapsed time T−O. Require consecutive finite clicks bracketing that
time at most 3 s apart. Use the exact value on an exact hit. Drop
nonfinite rows and replace duplicate times by their median depth.
Use seconds from midnight UTC on the stated date. Require a strictly
increasing 60 s minute grid per tag. Count missing values separately.

Use only minutes before 15:00 UTC for fitting and minutes at or after
19:30 UTC for scoring. The gap exceeds the full origin search width.
For each tag search ±5400 s in whole seconds around the published
08:32 (A) or 09:43 (B) UTC. Then search ±1 s by 0.01 s around the
winner within the original limits. Minimize median absolute depth
error on supported minutes, requiring at least 60. Break ties at
nine decimals by more supported minutes, then earlier origin. No
pressure correction. Only after fitting, form O_B−O_A.

On each tag compare held minutes with coverage at the chosen origin
and at all four alternatives O±1 and O±11.27 s. For each origin use
the median absolute depth error. As a control use the other tag's
depth at the same UTC time using its own fitted origin. Compare both
tags on that common subset. Abstain if training fails, a winner is
at the search boundary, either test tag has fewer than 60 common
minutes or fewer than four distinct UTC hours, or the other-tag
control lacks 20 rows per direction.

Prediction: the two origins reproduce 4230.11 s within **0.50 s**.
Also require each held median below 1 m, strictly better than every
local decoy and the tag swap on its own support, and a positive margin
against the best local decoy after removing any one UTC test hour.
Any miss defeats this joint claim. Report the largest miss with row
locator and all per-hour counts and scores. One pair cannot provide
population uncertainty. Treat 0.50 s as a coarse check only. Even
that difference can correspond to hundreds of metres.

Also report early fit variation on deleting one UTC training hour
per tag and holding the other origin fixed, and results at maximum
brackets 1.5 and 5 s (refit both). Report residual sign and the same
scores on first and second test halves split at midnight. Sensitivity
only, no tuning. Never select on agreement with 4230.11. Missing
click support cannot be taken for silence. Run
`python3 -I experiments/pressure_time.py D`. Independently verify
offset choices and held scores before interpretation.
