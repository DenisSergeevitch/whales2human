# Executable freeze • 2027-01-02

All constants below apply before looking at synthetic counts. Use
[detector.py](detector.py) and [run.py](run.py) with [PLAN.md](PLAN.md).
Assume the known generator's sampling rate, grid, gain, spectrum and step.
No seed, onset, row, phase, path, cell or deletion flag goes to the detector.

* Scale each channel separately by the square root of median squared
  samples starting at sample 0 with stride 8. If zero use divisor one.
  Direct norm A = sqrt(1920), late norm B = 0.68 A. At slot j (0..7)
  build sine and cosine at 18 + 12 j/7 kHz on integers −48..48 centred
  on the pick, multiplied by exp(−0.5(t/9)²). Late templates add 0.8
  times that waveform at t−4 for the first four, t−12 for the rest.
  Strength means L2 norm of projection onto the two columns after QR.
  Pick the earliest maximum. Direct and late tests require ≥A/2 and
  ≥B/2 respectively. No other threshold trained on these cases.
* Use distances in metres times 64 rounded to nearest sample. Slot
  start = onset + 38400 j. Direct position (10+.12j,(row−3.5)/2,0),
  image has z=130. Receivers (0,0,0),(.6,0,0),(0,0,−.6) then (0,10,0).
  For integer onsets 48000..143999 use R0 summed squared direct strengths
  assuming row 3. Within ±18 of its best onset (same limits), try rows
  0..3 (the others mirror them), both offsets −8/+8. Align the three
  early windows at predicted centres. Use their mean D and predict the
  echo E from its direct least-squares coefficients in the late basis
  normalized to −B. Let Y be R0 at the predicted image. Maximize summed
  3(2A strength(D)−A²) + 2 Y·E − B² + 2B late-strength(Y−E at offset),
  zero extending E and reading Y at shifted samples for this last term.
  Prefer −8, then lower row, then earlier onset. Hold the fit fixed for
  the unsubtracted local ablation. Seek R0 peaks separately within ±4 of
  direct and image-plus-offset centres, late with and without E removed.
* At the witness pick the mirror with greater summed direct strength
  (lower row on tie), predict E anew from those local direct windows.
  Search residual late strength over lags 6..79 from each locked R0
  second-component peak. Require both direct and both late local tests.
  Six or seven supported B slots is partial, eight complete. A six-slot
  comparator declares a train with ≥6. Eight E and zero B is reject.
  Otherwise abstain. Count partial B on double as unsafe. Even a reject
  on bare implies detection of a path. For the additional echo-only
  probe count B claims. For reference erasure restore only the same
  bed and original echo on all three reference channels in the affected
  interval [second centre−128, second centre+160). For the gain stress add
  0.6 times the isolated original echo on every channel including deletion.
  Independent primary scores use the unchanged first call for witness
  deletion. Control C is explicit rejection, W unsafe, A other safe.
