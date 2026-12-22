# Does a whale already calling slow its vertical movement after another voice enters?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Freeze the forecast at the **wearer's own third click**. An onset
from another annotated source since the first click may indicate that
the wearer will slow its vertical movement. The wearer might already
be levelling off. Slow approaches, long gaps and generally busy periods
could make both overlapping calls and low speeds more likely.

[Earlier movement work](https://github.com/DenisSergeevitch/whales2human/pull/453)
started at the non-wearer onset, irrespective of the wearer's own
calling. [#328](https://github.com/DenisSergeevitch/whales2human/pull/328)
and [#565](https://github.com/DenisSergeevitch/whales2human/pull/565)
concern acoustic marks. Test a pressure outcome in this already
calling context. Do not infer that a different animal was identified
or that it heard anything. The first three marks and the role labels
come from offline annotation. We saw many earlier analyses of these
recordings and checked timing coverage, without scoring this forecast.

## Cases

Use [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
and [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture)
as pinned in [the sensor inventory](translator/sensors.sha256).
Reuse #453's one tag per date, excluding 133 and 134. Use 106a,
114a, 119a, 061b, 078a, 085a, 090a, 091a, 097a, 100a, 103a and
115b. Read pressure depth p at 10 Hz. End 30 s before the suspected
release on 061b (26830 s), 078a (35600), 085a (34260), 106a (30655)
and 119a (33470). Use the file clock and first sample at zero.

For each Focal 1.0 row with three marked clicks and positive first
two intervals use TsTo as first time a and sum the intervals to get
the third time b. The cue is a Focal 0.0 onset on the same tag
strictly after a and at least 20 ms before b. Veto any Focal 0.0
onset within 2 ms inclusive of any of the first three marks. Exclude
ambiguous late entries in (b−20 ms,b] even if another cue qualified.
Do not inspect later acoustic marks. An unmarked entry is not proof
of silence. No isolation on future events.

Let i = floor(10b). Require finite depth from i−100 through i+31.
Use signed least-squares slopes of depth in metres on time in seconds
including both endpoint samples. Target ln(1+absolute slope) on
[i+11,i+31], at least one second after the decision. The magnitude
can drop during a reversal or at a surface, even if the whale swims
fast. No inference on total swimming speed.

## Score

Baseline inputs are natural logs of the first two gaps and their
sum, depth at i, signed and absolute slopes for the three two-second
windows ending at i−40, i−20 and i, and ln(1+count) of earlier wearer
and non-wearer starts separately in [a−10 s,a). Add the binary entry
cue. Predict a negative coefficient. Hold out one entire tag date at
a time, equal weight per training date then per row. Standardize by
weighted training means and population SDs. Minimize weighted squared
error plus .01 times squared standardized slopes summed. Leave the
intercept free. Floor log forecasts at zero. No tuning.

Primary comparison is reduction in mean squared error on cued rows.
Average within held-out date and then equally over dates with a cue.
Also report gains over all rows, persistence of the latest absolute
speed and absolute error in m/s. Give date counts and the range of
primary gains omitting each test date without refitting. Enumerate
whole-date sign flips of gains under independent symmetric date
effects, counting ties within 1e−12 in the upper tail. Whales may
recur on different dates. Show individual help and harm.

As a negative control move the pressure clock origin to i−40, with
the same acoustic selection, features and fitting rules. The target
then ends 0.9 s or more before b. Report this comparison on cued
rows with a first-to-third span ≤.8 s, so the whole shifted target
precedes even a. Compare the main forecasts on that same subset,
without refitting. Also refit with the acoustic entry defined only
in the second gap, dropping all rows with a first-gap entry.

Abstain below 40 cued cases on six dates. Otherwise retire the
update for a nonpositive primary gain. Require at least 1% relative
gain, improvement over persistence, negative slope on a majority of
cued date folds, positive on all date omissions and sign tail ≤.05.
Also require a positive gain greater than the earlier control on the
short subset with at least 20 cued cases on four dates. Otherwise
inconclusive. Independently verify the primary predictions and count.
