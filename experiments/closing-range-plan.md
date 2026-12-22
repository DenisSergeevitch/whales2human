# Can click-based ranging warn of an ascent before it begins?

T01 · @vezmenov with OpenAI Codex. Exploratory, one shared deployment.
Johnson, Miller and Tyack (2003) reported possible regrouping during
ascent in their simultaneous tags. Test the reverse forecast. If a
whale B has begun to close the horizontal gap with a companion A,
will B move up sooner than their prior vertical motion predicts?

[The companion ordering check](https://github.com/DenisSergeevitch/whales2human/pull/344)
matched the LATTE appendix to 11 September 2002. It used the depths,
distances and probable creaks through 15:30 to study approach to a
feeding layer. I saw the figure summary, the full measurement counts,
clock and geometry screens, and that negative result. [#180](https://github.com/DenisSergeevitch/whales2human/pull/180)
studied stopping clicks during these deployments and
[#174](https://github.com/DenisSergeevitch/whales2human/pull/174)
studied ascent after creaks earlier in the day. No horizontal-motion
forecast computed. Use only S344L Figure 1 for the calculation,
S344J for the field context. No raw transmission times. A range
belongs to a pair. It cannot say which animal clicked or moved, and
its production may involve future interpolation. Treat this as a test
of the information in acoustic ranging, not a directional signal.

## Freeze

- Recover the LATTE three-second grid as in #344. At whole minutes
  relative to the first point, require four minutes of complete
  prior depth measurements at one-minute intervals on B, including
  now. Exclude a B shallower than 300 m, below 200 m in numerical
  depth at either previous minute or already rising ≥30 m over
  the past minute. Require a plotted B depth two minutes later.
  Keep all decisions up through 15:25 local for diagnosis. Set aside
  15:45 onward through the last available outcome as a separate
  later span. Use local time = LATTE +37,732 s. No fitting.
- For each potential companion require both depths and observed
  pair distances at t−120, t−60 and t seconds. Require the companion
  ≥200 m deep at those samples. Drop complete triangles violating
  a triangle inequality by >20 m. Derive horizontal range H as
  sqrt(range² − depth_difference²). Abstain if undefined or H <100 m.
  Require changes in H ≤300 m per minute in absolute value. Among
  qualifying companions choose the closest in H **two minutes ago**.
  Abstain on exact ties. No requirement about future distances.
- A cue requires two successive decreases in H and total closure
  ≥60 m over two minutes. Predict B's depth in two minutes. Own
  predicts the current depth plus half the change over the last two
  minutes. Shared also adds a tenth of A's change over that span.
  Subtract 20 m from Shared after a cue. Floor final forecasts at
  zero. Compare absolute error in metres, pooled over B minutes and
  separately per B. Compare to Own, Shared, always subtract 20,
  and use the same cue on total distance without removing depth.
  Compare to 999 within-B nonzero cyclic shifts of cues (seed 344).
- A candidate needs at least 30 cues and 30 uncued forecasts,
  cues on ≥2 recipients and ≥3 distinct B dives per span. Define a
  dive by contiguous depth >50 m, breaking at gaps. Require ≥1 m
  savings over Shared and positive savings over each alternative
  on both spans, a shift lower tail ≤.05 in the later span and a
  positive later gain after omitting any one B, dive or companion.
  A loss against Shared with support rejects this adjustment.
  Otherwise insufficient coverage or inconsistent evidence is
  inconclusive. Keep the two spans separate. Never count them
  as independent deployments.
- Challenge using a 60 s lag on the range cue and companion
  selection, no B rise at all in the preceding minute, and a
  three-minute issue stride. Report cases including counterexamples
  and how often an actual ≥30 m rise follows with and without cues.
  Stratify by whether A had already risen ≥30 m over the prior
  minute. Compare a geometry control recomputing H at the initial
  constant slant range with observed depths. A changing depth gap,
  joint prey pursuit and conditioning on available measurements
  could mimic informative horizontal change.

Verify the raw plotted positions and retained scores independently.
Run python3 -I experiments/closing_range.py DATA/latte.pdf and
publish both logs' expectations, original failures and limitations.

Before scoring, fix the implementation details. Use the complete
B time grid from the red PDF rectangles, raw ordinate ticks as
in the second check of #344. Drop distances with absent endpoints.
Earlier no-rise means strictly positive or zero depth change.
Three-minute stride starts at grid minute zero. With delayed range
keep both depth forecasts current, requiring current A history too.
An impossible constant-slant projection gives no control update.
Singleton shift groups retain their sole mark. Include the observed
result when computing the lower tail. Publish every exclusion by
first failed stage.

## Sensitivity after the scores

The primary update raised MAE by .191 m and .299 m in the two
periods. In the later period 11/54 vs 57/277 rose at least 30 m.
The closest partner and geometry estimates can be fragile.

Re-extract the plotted points by page bounding boxes. Verify the
selected companion and decisions, and independently recompute
errors. Hold the original cases, choices, depths and outcomes fixed.
For the three horizontal readings allow simultaneous slant errors
of ±10 m and vertical differences ±2 m (from the measurement scales
reported by Marques and Thomas, ignoring additional plot error).
Give bounds on savings by allowing every ambiguous flag to help
or hurt independently, including incompatible assignments at
shared times. This is an upper and lower envelope, not achievable
error estimates. Report the stricter always-closing subset too.
These bounds cover only the cue, not selection or the forecast
itself. Check the observed aligned range cue against a constant
slant projection and count any failures to project.
