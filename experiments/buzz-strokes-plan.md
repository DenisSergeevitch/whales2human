# Does one whale's feeding buzz predict more strokes by another?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory

Codex selected the hypothesis, checked source documents, wrote the
analysis and report and verified the results. The independent check
uses a second implementation on the same tags by the same agent.

A whale in pursuit makes a rapid series of clicks called a buzz. If it
marks a feeding opportunity for a second whale already searching, a new
buzz might precede **more tail strokes** by that whale. The alternative
is that each follows its own swimming pattern and both respond to the
same prey layer or disturbance. This extends the [listener question](../theories/current/dive-intention.md)
to submerged whales. It tests a forecast, with no assumption of contact.

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/101)
on these deployments predicted effort *during B's own marked buzz*.
[#95](https://github.com/DenisSergeevitch/whales2human/pull/95) used
2005 minute bins to predict another buzz. Here B need never buzz. Use
a different [minute table](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b)
(Isojunno 2020, CC BY 4.0), `Manuscript_mtab_etab.Rd` SHA-256
`966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
Before committing I read published results, PRs, definitions, deployment
times, availability counts and descriptive statistics on three unpaired
tags (196a, 179a, 180a). No paired stroke values or scores inspected.
These are previously studied deployments. No launch holdouts.

## Lock the clock and the unit

- Train on 18 July 2005 (sw05_199a/b/c, directed A → B cycle a → b → c → a
  so each recipient minute has one assigned partner). Reserve both
  2017 pairs, sw17_182a/b and sw17_186a/b, both directions, entire
  deployments across midnight together. Freeze code before one transfer
  run. Treat each deployment date as one group. No other tags in fits.
- Use mtab Start_UTC, including fractional seconds. Stop before the first
  planned sonar transmission on each 2017 date (2 July 00:54 and 6 July
  08:32 UTC, [Lam et al. Tables 3.7–8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)).
  Also check only time before the no-sonar passes (1 July 22:18 and
  6 July 04:12). Baseline labels alone can disagree across tags.
- At the first depth sample of B minute t predict its fl_rate, detected
  strokes in [t,t+60 s). Require t depth ≥100 m to reduce surface artefacts,
  regular clicking in B's last minute and three consecutive complete prior
  minutes with measured movement and acoustic fields. Never use a state
  fitted to future data. Require valid stroke follow-up and a following
  timestamp 60 s later as a coverage check. Count missing follow-up.
- A's latest full minute ending ≥30 s before t must end <90 s before t,
  with the previous two minutes available. Positive cue if nBUZZ > 0.
  Control if nBUZZ = 0, BUZZ_prop = 0 and RC_prop > 0. Abstain on
  missing or ambiguous bins. Require complete movement and acoustic fields
  for those three A minutes. Distinct tag wearers assigned by the field
  teams, no matching by synchrony. The buffer allows for propagation and
  timing error. No waveform check, proof of hearing or guaranteed proximity.

## Forecast and failure

Fit ridge with intercept, training population standardization, penalty 30
on slopes only. Use B's current depth, previous three stroke counts,
previous minute's pitch and absolute pitch, depth changes over one and
three minutes, previous regular click activity and total buzz starts in
the three minutes. Compare that B-only forecast to a shared baseline C
adding A's cue-minute mean depth, pitch, stroke count, mean depth change
from the preceding minute, absolute depth difference from B, and A's
regular activity and buzz starts summed over the two **preceding** minutes.

Fit the same shared design to the binary cue, clipping its expectation p
to [0,1]. Update C by +0.5 × (cue − p) strokes. Thus a buzz adds half
a stroke relative to a regular minute at identical prior risk and movement.
This modest contrast targets an appreciable change against several strokes
per minute. No clipping of stroke forecasts. Also test the opposite sign
and the best possible reduction for any nonnegative coefficient on this
same residual, even chosen in hindsight on each test day.

- Score mean squared error per wearer, then average wearers within date
  and dates equally. Report observed strokes, wins, ties, losses, misses
  by source row and gains (C minus updated error). Show deletions of
  each direction and each UTC hour. Do not treat minutes as replicates.
- Rotate cue residuals in time order within direction and date, separately
  before and from the no-sonar pass. Use 1,999 independent uniform circular
  shifts including identity, seed 42, add-one upper tail for mean gain.
  This preserves local order around the circle but not full dive context.
  Check ±15 s shifts of A's clock, the stricter period above, and B not
  already increasing strokes (latest ≤ preceding minute). Show whether
  strokes were already increasing before A's cue minute using the last
  two B minutes completed by its start.
- Require both directions, ≥100 scores and ≥15 of each cue class per
  reserved day. Below this call it inconclusive. With support, a nonpositive
  gain on either day retires this specific cross-date prediction.
  A candidate needs ≥1% lower error than C on **each** day, also beating
  B-only and opposite, positive sensitivity and deletion gains and pooled
  rotation tail ≤.05. Otherwise inconclusive. Development fit is descriptive.

## Timing audit and verification

Start_UTC minus sfromtot differs from published attachment by −282 s
for 182a, +5 s for 186b and a common −2 h in 2005
([Teloni et al. Table 1](https://doi.org/10.1016/j.jembe.2007.10.010)).
Compare logged sonar times to received level records. As a separate audit,
bin [Isojunno and Miller 2018](https://doi.org/10.3389/fevo.2018.00200)
Data Sheet 1 btab starts against mtab buzz counts under recording and
attachment origins. Test attachment plus elapsed seconds as an alternate
join, without choosing a clock from stroke outcomes.

From the checkout, using an external input folder D and Python with NumPy,
pandas and pyreadr, run

```sh
python3 -I experiments/buzz_strokes.py "$D/Manuscript_mtab_etab.Rd" --details
python3 -I experiments/buzz_strokes.py "$D/Manuscript_mtab_etab.Rd" --transfer --details
python3 -I experiments/buzz_clock.py "$D/Manuscript_mtab_etab.Rd" "$D/feed1.zip"
```

Rebuild pair selection and errors independently. Preserve failed attempts
and any departures from this plan. Fresh synchronized pairs with received
calls and prey measurements would separate response from common conditions.

## T-148 · Before any stroke score

[PR #148](https://github.com/DenisSergeevitch/whales2human/pull/148).
The clock audit found 141/141 covered starts in the corresponding 182a
bins using recording time and 21/141 using attachment time. First reported
exposure levels agree with the assigned clock at minute resolution.
Keep the original Start_UTC choice. Use half-open minutes and the first
nonmissing SELmax bin from ten minutes before each scheduled transmission
through its end, irrespective of its session label. These may include
modeled levels. This checks internal consistency, not absolute time.

For clock challenges refit nothing. Offset A relative to B for the join
only, keeping B's real coverage and cutoff. The attachment challenge
can even place A in B's future on the recorded clock. Count these cases.
For the pre-cue check compare the proportions with an increase by cue.
At each history gate require finite depth, pitch, strokes, regular and
buzz activity and start count. Use source units and first depths for
B changes. Include only entire forecast minutes ending by each cutoff.
Use both 2017 dates once with all controls in the same pass. Report
the pooled rotation and deletion checks with equal direction and date
weights. Verify using a separate reader and least-squares calculation.

## Development decision · before transfer

At [f6fcab1](https://github.com/Waland2/whales2human/commit/f6fcab1),
2005 gave 608 fitted cases, 116 buzz minutes. C 2.2356844, updated
2.2723316, rotation tail .769. Gain by recipient −.0726385, −.0377178,
+.0004148. Independent forward matching and augmented least squares
agreed on all rows. Keep the rule, cutoff and two test dates unchanged.

Two diagnostics address limited sensitivity and different average effort
between wearers. First, center both the C error and cue residual within
recipient before applying the update. This uses hindsight and checks
within-whale variation only. Second, add exactly half a stroke to every
positive target after fitting, as a synthetic check of responsiveness.
Report the gain on this perturbed set as a check of the pipeline only,
never as evidence from animals or a power estimate. Apply these on 2005
first and include them in the frozen transfer run. Report the rotation
reference interval and show the two exposure classes separately.

## Decision after transfer

Frozen at [7fbcc94](https://github.com/Waland2/whales2human/commit/7fbcc94450efcad3034e0a428fc84ae49cfcaf40).
Both days passed coverage and lost (208 minutes, −.0499187 and 366,
−.0319294). Retire this update. These dates are used. The raw difference
in strokes after buzz versus regular minutes looked similar on both days.
As a descriptive check after scoring, break it down by recipient and
average the two within-wearer differences per date. Add those totals to
the independent checker. No change to any forecast, selection or test.
See the [report](../theories/failed/buzz-strokes.md) for the controls.
