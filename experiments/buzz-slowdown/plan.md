# Can a slowdown in one hunt forecast the end of another?

@9yocat-rgb with OpenAI Codex. Exploratory, new forecast on used
encounters. Before opening the outcome tables I read the project
records and open PRs, especially [T-246](../../theories/current/buzz-ends.md),
[#330](https://github.com/DenisSergeevitch/whales2human/pull/330),
[#385](https://github.com/DenisSergeevitch/whales2human/pull/385)
and [T-236](../../theories/failed/mid-buzz.md). I know the six
discordant T-246 comparisons, the clock problems and prior scores.
I checked source methods, headers, file inventories, tag clocks and
position coverage. I have not paired click slowdowns with endings.

An annotated ending can depend on later clicks. Instead try a change
audible within the first five seconds of a rapid click train (buzz).
If A slows, raise the forecast that a different wearer B ends its
own buzz by age ten, given B is still buzzing at age five. Same prey
layer and pursuit phase, including B already slowing or turning, are
the main alternatives. A's sound might never reach B.

## Freeze before scoring

* Use the seven [S101B](../../SOURCES.md#s101b-buzz-tables) tags and
  [T-246 clocks and joint windows](../buzz_ends.py), one decision per
  B mark. Fit only on the 18 July 2005 trio. Reserve both 2017 pairs
  (July 1 and 5, through midnight, both directions) for one evaluation
  after the implementation and checks are frozen. No new field data.
* Keep all audited marks, including unclassified ones. Require B onset
  through B+10 inside joint coverage, duration >5 s, and use only
  detections before B+5. Target 1 for duration in (5,10] s. Take the
  latest A onset on a different tag still active at A+5 with that
  five-second prefix inside coverage and **ending 60–600 s before
  B onset**, inclusive. This is a fixed landmark, not A's buzz end.
  Abstain on ties, no donor, ambiguous timing, missing history
  measurements or follow-up. Never look back for a cleaner donor.
* Use individual detected click times (Isojunno and Miller, 2018,
  [Data Sheets 2 and 3](https://doi.org/10.3389/fevo.2018.00200),
  S243C as in [#243](https://github.com/DenisSergeevitch/whales2human/pull/243)).
  In each of [1,3) and [3,5) s use consecutive detections both in
  the interval and 2–200 ms apart. Require ≥5 such gaps per interval
  and a detection within the last 250 ms of the prefix for both whales.
  Slowdown x = log2(late median gap / early median gap), clipped to
  [−1,1]. Zero is stable. Count clipped pulses and gaps rejected.
* Compare B alone with context and context plus x of A. Use both
  wearers' preceding buzz history, pooled gap and click activity,
  early depth and vertical changes from full half-second bins, B's
  own slowdown, relative depth and lag. Context knows A's duration
  censored at B onset minus 60 s. Specify feature arithmetic in the
  code before scoring. Use standardized ridge logistic fits with
  unpenalized intercept (penalty 10 on summed loss, gradient 10 times
  coefficient). Regress A's x on context by ridge with the same penalty,
  clip the prediction q to [−1,1]. Add log(1.5) times (x−q) to context
  log odds. At fixed context doubling rather than holding spacing
  steady raises odds by half. Also remove B's slowdown alone as a check.
* Primary score is mean negative log probability (nats), averaged
  equally over B wearers then pairs. Count ending marks / scored B,
  distinct A, losses and ties, show every miss. Require both wearers,
  ≥20 decisions, ≥3 of each outcome, ≥8 different A and both signs
  of x on a test pair. A tie or loss against context on either
  supported pair retires the rule. For a lead require ≥1% saving over
  context and a win over B alone on each pair, surviving each single
  donor deletion and ±1 s relative clock shifts. Otherwise inconclusive.
  Report hour omissions, and compare with 1,999 shifts cycling A
  slowdowns within caller and date, keeping repeated uses together.
  A lead must beat 95% of these controls. Check the log-loss slope
  at zero to distinguish a bad weight from a wrong direction.
* Also reproduce T-246 decisions and discordant pairs. For those
  positives ask whether even the final A click could arrive by the
  decision or B ending. Use S299R estimated train-start positions
  ([#299](https://github.com/DenisSergeevitch/whales2human/pull/299),
  MaskingIndicators e454459), matched by tag and exact elapsed start.
  Use 1,500 m/s nominally, then favor arrival at 1,600 m/s with 2 s
  extra lead, 1 km error per endpoint and 10 m/s motion since each
  start. Verify 2017 positions and clocks against deployment records.
  Audit A+5 timing for the new forecast too. Never use retrospective
  positions for selection or fitting. Count missing geometry as
  unresolved, especially 2005. No direct arrivals, raw waveforms,
  independent echoes, identities beyond field assignments or evidence
  of hearing assumed.

From the root run `python -I experiments/buzz-slowdown/score.py INPUT --dev`
then the same command without `--dev` for transfer. Pin hashes and
list downloads, exclusions, diagnostics, individual counterexamples
and a separate calculation from original locators in this directory.
Any changed rule, error or post-score check goes in the decision record.
