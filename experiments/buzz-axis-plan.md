# Does a longer buzz precede relatively more heading variation?

Exploratory, @Oyshoboy with Codex. Same spent S101B deployments as #119
and #377 (peaks to pitch and rate order to heading), #555 (later peaks)
and #523 (rare long cues to duration). Saw related reports, clocks,
headers and definitions, no new balance scores. Shared prey geometry
could drive both long chases and lateral searching without communication.

At each recorded B onset forecast sqrt(head_var) minus sqrt(pitch_var)
over that buzz. A larger value means relatively more heading dispersion
on these scales. Deployment-specific pitch filtering makes prior B
balance important. No current B fields beyond ID and start for selection
or prediction. Score finite targets separately. Use S101B ZIP and #119
recording origins and pair cutoffs for July 18 2005 and July 1 and 5
2017. Require B's last start to have ended 30–600 s earlier (filter
margin), and latest other-tag completion A in that same window, across
both alternatives in 2005. Require its preceding same-tag buzz P to
end in the 600 s before A starts. Abstain on tied donors or missing
inputs. This forecasts the pursuit now starting, allowing A reuse.
Also test only the first B after A by requiring previous B end before
A completion and no newer A-tag start through forecast.

Leave one deployment group out in turn. Compare copying previous B
and ridge (training population z scores, unpenalized intercept,
sum squared loss plus 10 times squared slopes) on previous B root
dispersions and difference, log duration, depth, vertical speed,
activity, same features for A except duration, absolute depth gap,
both log end lags and P log duration. Add a fixed +0.02 per doubling
of A duration relative to P (small shift on a two-unit scale).
No clipping. Compare adding the opposite shift and 999 independent
circular shifts of log ratios across distinct used A within tag in
time order (seed 6154, preserve reuse). Also require B history over
before A starts to check ongoing response.

Use python3 -I experiments/buzz_axis.py ZIP --details to print all
forecasts and squared errors. Require 30 targets and 10 distinct cues
per deployment or inconclusive. Retire if any supported deployment
fails to save 1% MSE vs ridge or fails to beat copying. Candidate only
if also beating reversal each time, fewer than 50 rotations match
equal-date mean absolute MSE saving (baseline minus adjusted), and
positive pooled gains on both restricted samples, else inconclusive.
Report date range and leave-one-date means as uncertainty, no independent
event inference. Rebuild matches directly from CSV and verify scores
by augmented least squares. No threshold search.
