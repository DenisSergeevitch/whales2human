# Does a larger set of wearer codes help forecast another role?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Seven [preliminary questions](https://github.com/weals-theater/whales2human/tree/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/islands)
lacked support. All earlier scores are known, including seven short
returns in 161 examples and only 28 eligible mixed-code examples.
No new scores have been inspected. Keep all seven and the original
thresholds. Do additional credited calls supply enough information
for the five-letter pattern to beat timing and simple controls?

Use [S58B](../SOURCES.md#s58b-spectral-labels) linked to
[S19A](../SOURCES.md#s19a-retagged-deployment). Keep the screen's
eligibility on every tag that date, including its veto of another
wearer's claim within 2 ms in every gap. Dates remain whole. At
the end of a five-click wearer coda A condition on the next marked
role 2 call B beginning 50 ms to 10 s later. Include the previous
role 2 series P ending 50 ms to 60 s earlier. No listener identity,
hearing, silence or online access to automatic or manual codes is
established. Different tags can record the same encounter.

Maintain the exact screen cues, directions, conditional populations
and targets. Disagreement predicts log wait, central isolation
predicts the change in log opening asymmetry, late switches predict
a three-click B. For mixed A, later minority position predicts change
in first-gap fraction, minority adjacency in 3:2 strings predicts
both first gaps lengthening, later first change predicts log duration
growth and time after the last change predicts log range growth.

Add to the original baseline P log range, first-gap fraction,
three-click indicator, log count of other-role starts in REC within
60 s before A plus one (log of one plus count), and P-vs-A log
span difference in absolute value. Hold out dates, fit ridge 10 with
training standardization and free intercept. Average absolute loss
or clipped Brier within date then equally across dates. Compare the
added cue to history alone, training median or frequency and every
other eligible A's spectral string that day substituted into the cue
only, keeping A times and manual code fixed. Average losses over
donors. Same-day replacement is a specificity check, not a forecast.

Keep ≥2 rows per date. Require ≥30 rows, ≥5 dates with cue variation,
≥8 nonmodal cue values and ≥8 events and non-events for binary tests.
Otherwise open. Retire a supported cue for nonpositive mean slope or
failure to beat any rival. Advance only for ≥1% lower loss than each,
positive gains over all in each scored-date omission, and positive
gains after refitting without row reuse. For the latter keep the
earliest eligible A per tag greedily, skipping triples sharing any
row already retained, then drop singleton dates. Otherwise open.
Also show results on previously unselected tags only where possible,
training on original tags excluding the test date. Score donors only
in the main and nonreuse comparisons. Check counts and scores by
separate arithmetic. Report missing coverage and counterexamples.
