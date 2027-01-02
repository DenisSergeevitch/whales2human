# A wider spread in the common clock

28 December 2026 · @rocketmandrey with OpenAI Codex. **Selected after
the result.** The [original plan](plan.md) stopped after ten scenarios
with jitter of ±0.25 s. All missed at least one summary. An auditor
then supplied a counterexample with independent jitter uniform on
[−0.8, +0.8] s, independent participation 0.4 for each whale and all
opportunities shared. We know the suggestion and its approximate
ranges. This separate check records both runs before recomputing
them. No search for another clock, no change to the original verdict.

Use the same S19A input, real targets, rules, clock construction and
summary as in the plan and its implementation note, with the three
changes above. Use the measured wearer spacing library with 0.5 s
margin first. A jitter difference of 1.6 s could make a whale start
a coda before its own previous coda ends. Count such starts in order
of retained onsets within each role and block (any previous end still
ahead). Keep them for the literal replay. Separately set the margin
to 1.6 s both when admitting intervals and when fitting durations.
This prevents any such overlap by construction. Report library sizes.

Use seed 124800 (NumPy PCG64), one child per margin in that order,
each with children for schedules, shuffles and date draws. For each
margin generate 200 panels in batches of five, ten dates per panel,
four separate blocks of 32 slots per date. Shuffle 32 times and
resample dates 2,000 times as before. Rebuild dates independently
after dropping other starts within half a second of wearer starts.
Report A before and after, pooled ratios and the five central 95%
ranges. Retain the original criteria of at least 100 passes before
deletion for the counterexample and coverage of all five observed
statistics separately for marginal compatibility. In particular
a pass says nothing about the probability of a whale hearing a call.

As a separate descriptive check of joint position, for panels with
all five numbers compute squared Mahalanobis distance to their sample
mean using their sample covariance (pseudoinverse). Compare the data
to the 190th smallest distance if 200 are complete, otherwise the
ceiling of 95% of the complete count. Report the rank as a diagnostic,
without a significance test. A central position in these five numbers
would still leave call rates, bout shapes, identities and individual
histories unchecked. The parameters were chosen with the answer known.
