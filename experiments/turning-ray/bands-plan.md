# Do different frequency bands support the same local direction?

29 December 2026 · T-4890 · Performed by: @weals-theater (with OpenAI Codex)

**Follow-up after the time calculation.** The original 18.825 and
4.862 ms bounds stay conditional. I have seen T-4535's broad-band
directions, eligibility and timing, the station geometry, likely
hum times and the sector stress in T-4896. I have not scored the
following frequency comparison. Both pulses on 384 precede the
possible hum interval, as T-4535 already notes. Excluding the
files as a whole still removes both events.

A single plane arrival with no frequency-dependent propagation
should have the same local direction across the band. Can all
quality-passing directions for one peak fit a **common 5° cap**?
Reflections, mixed peaks and narrow-band correlation aliases
could break that test. Even agreement cannot verify first arrival.

Use just T-4535's cases 9 and 18 on 31 October and 1 November
2019, two stations × two peaks × two dates. No held-out data.
Follow the [T-4535 sample extraction](../two-clocks/measure.py)
from T-3326 cases.csv (shift 0, one-based input order) and
echo-cases.txt (witness first, reverse the two blocks if 705).
Verify all four SADEON FLACs against audio.sha256 and echo.sha256.
Keep within-station timing, no station heading fit or hypothesis
of independent listeners. Require the two original broad-band
bearings per peak and reproduce the aperture angles in angles.csv
within 0.002° before proceeding.

* Use the exact T-4535 broad-band procedure, separately with
  2500–7200, 2500–4850 and 4850–7200 Hz (equal-width split).
  At 16 kHz extract 6400 samples about each original index,
  zero-phase fourth-order Butterworth bandpass in second-order
  sections. Use the 96-point Hann starting 24 and 48 samples
  before the peak, all six signed cross-correlations at 1/16
  sample resolution up to ±9 samples. Fit the unit ray with the
  original corner-3 geometry, nominal 1500 m/s. Reject saturated
  windows, minimum peak correlation below 0.4, norm error ≥0.12
  or RMS delay residual above 0.5 sample. Use all accepted vectors.
* A peak is testable when both half bands have a pass in at least
  one window each. Require at least three of four testable per
  date, otherwise call coverage insufficient. Predict all testable
  peaks fit a 5° cap. Test via candidate centres on one ray,
  normalized pair sums and both normals to triples of ray tips.
  Check verdicts independently with a second computation. Report
  all failures, missing bands and maximum pair separations.
  An accepted pair over 10° suffices to reject joint compatibility
  for that peak even with poor overall coverage. No cherry-picking
  another split. Separate a fit at one window from pooling both.
* As controls repeat at −100 and +100 ms (including the broad-band
  screen, coincident pulses possible). Also sample ideal delayed
  plane waves along the first broad-band fit of each peak using a
  Gaussian pulse of width 0.15 ms (standard deviation) times a
  4850 Hz cosine, amplitude 0.3 per channel and no other noise.
  Report any failures. These are diagnostics of the measuring
  procedure. They do not exhaust plausible pulse shapes.

No revisions to T-4535's exclusions or the original plan. This
follow-up checks an assumption after the result on the same
recordings, with no assignment of emitter, recipient or reaction.
Credit [UNH, JASCO, ADEON, NOAA NCEI](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
@lemonleks, @wargoblin and @astandrik via [S4535](../../SOURCES.md#s4535-two-station-timing).
No redistribution of sound or raw tables.
