# Does measured sonar exposure improve the next depth forecast?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory.
[Isojunno et al.](https://doi.org/10.1242/jeb.219741) studied sound
exposure and behaviour. [#449](https://github.com/DenisSergeevitch/whales2human/pull/449)
and [#478](https://github.com/DenisSergeevitch/whales2human/pull/478)
tested buzz rates. [#878](https://github.com/DenisSergeevitch/whales2human/pull/878)
tested depth outside exposures using another whale's feeding marks.
Here the emitter is known, the experimental sonar. Can the level at a
particular whale's tag improve a **signed change in depth** forecast
beyond the schedule, prior movement and clicking? A methodological
control. No claim about whale signals, hearing or new field work.

## Prior knowledge and split

Use the [S148M](../SOURCES.md#s148m-norwegian-minute-records) minute
and exposure frames, Rd 966fe648 and README 8606fbf6. We know earlier
depth analyses, the article, session times, field types, level coverage
and ranges. We have not scored these forecasts. In the distributed
file SLmax is a treatment label here. Control the programmed ramp by
elapsed time and mode. The README distinguishes per-minute SELmax
and SPLmax from running peaks ending in _incr. Check this distinction
by counting decreases. Never use states, coordinates, running or post
terms. SEL is the maximum exposure level of a transmission assigned to
that minute. SPL uses pressure. Neither measures perception.

Train once on the first Focal=true session per tag and type CAS, MPAS,
HPAS in 2016. Evaluate identically in 2017. Restrict to the approached
animal to avoid counting a pass twice. Keep paired observers for a
separate swap only. Exclude CAS2, other protocols and repeats. Keep
all sessions on one deployment together across midnight. Expect five
training and seven evaluation deployments. Do not select by depth.

## Clocks and comparisons

Use integer milliseconds rounded from UTC. For each minute i labelled
with the session on that tag require full containment in its etab
interval. At t = i + 2 minutes, predict depth_first(t+1) minus
depth_first(t) in metres. Positive means deeper. Leave a full minute
after the cue for integration at the boundary. Require t+1 no later
than session end, consecutive rows from i−6 through i+3 at 60 s,
finite data used in both directions below, and both level measures
in i. Earlier history can precede the pass. No future sound needed.
Report row loss by reason. Do not replace absent levels with zero.

- Compare persistence of the last depth change, zero change, and
  ridge corrections to persistence. For a clock k use depth_first
  at k, differences back 1, 3 and 5 minutes, absolute one-minute
  difference, latest completed minute's depth_mean minus current
  depth, pitch_mean, fl_rate, nBUZZ, RC_prop and BUZZ_prop. Call this
  History. Add indicator columns for each of three types, elapsed
  minutes at cue start and min(elapsed,20) for Schedule. Add one
  continuous column SELmax to Schedule for Energy or SPLmax for
  Pressure. Standardize on training rows only (population SD, use
  one if zero). Least squares on change minus persistence, equal row
  weights, unpenalized intercept, plus 20 times squared slope norm.
  No tuning. Compare with identical rows.
- Rival explanations include ongoing movement changing the received
  level and schedule alone. Separately refit at k=i−1 for the change
  ending at i, **before** the measured minute. Use the same cue and
  schedule, deliberately later, as a reverse-time diagnostic.
- Make a schedule-matched control by replacing only the level with
  each available 2016 training Energy value of the same mode and
  floor(elapsed minute), averaging absolute errors, not predictions.
  Report matched support. On paired passes also substitute the
  nonfocal tag's nearest fully contained minute of that session
  within 30 s of i (earlier on tie), if finite. No refitting.

## Decision before scoring

Use average absolute error in m per deployment, then weight deployments
equally. Primary gain Schedule minus Energy. Require ≥.25 m and
positive gain on at least six deployments, positive after dropping
each deployment, and ≥.25 m over persistence, zero and History.
Require positive mean advantage over Pressure and the matched control
(on its own subset), larger gain than the reverse-time diagnostic,
and lower error than the observer substitution on both paired groups.
One joint gate. Inconclusive with fewer than five training or seven
test deployments with ≥30 rows each, matched support <80% of test rows
or <20 matches on either paired group. Otherwise any gate failure
retires the prediction. Report an exact sign-flip reference for the
primary gain (all deployment sign combinations), individual losses,
mode breakdown and every sixth eligible row starting at the first
per session to thin repeated histories. These checks cannot promote a
failed result. Independent reconstruction required. Exposure is partly
determined by geometry and movement. Actual ping times, propagation
and the source output at each transmission are unavailable here.
