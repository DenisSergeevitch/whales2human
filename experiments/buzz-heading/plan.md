# Does a recent feeding buzz help predict which way another whale will turn?

27 December 2026 · @dshvedov with OpenAI Codex · exploratory

When A ends a burst of fast hunting clicks, predict that B will turn
further toward **the direction A was pointing** in the next minute.
The rival is that two hunters already share a course or a patch of prey.
The outcome is body heading. The bearing of A's location is unknown.

**Closest comparison.** [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847)
found uncertain heading agreement on the same Norwegian 199, 255 and
259 deployments and stronger agreement on 241, but a turn toward A
that is better predicted by a recent buzz than by the same adjustment
three minutes out of time would distinguish timing from a persistent
common course.

[#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404)
tested acceleration on all six main groups. [#300](https://github.com/DenisSergeevitch/whales2human/pull/300)
tested vertical reversals. [#3748](https://github.com/DenisSergeevitch/whales2human/pull/3748)
used estimated sites of chases on 182 and 186. The concurrent
[#3941](https://github.com/DenisSergeevitch/whales2human/pull/3941)
uses overlapping 2019 records to forecast stroke rate from the
spacing of buzz starts. [#3073](https://github.com/DenisSergeevitch/whales2human/pull/3073)
tested an earlier turn on two Dominica dates, neither used here.
We have seen these results, the [listener guide](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/listener-summary.md),
earlier Norwegian buzz and motion scores including our #1279, schemas,
single-tag coverage, counts and plot axes. No new heading forecast
scored. Checked LOG, SOURCES, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## What goes together

Use Burslem, Miller and Isojunno's [S2648R v1](https://doi.org/10.17605/osf.io/g698z)
and the Andenes and 3S teams' deployments and sound audits.
Verify SHA-256 of `experiment_clean.RData`
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Read primitive vectors of mtab_all and the event frame only, as in
[#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375).

| UTC dates on the archive clock | A → B, both ways unless shown | Limits |
| --- | --- | --- |
| 18–19 Jul 2005 | sw05_199a → b → c → a, three directions as in #3404 | Unchecked compasses, one reported a/b meeting |
| 1–2 Jul 2017 | sw17_182a/b | Likely common north error |
| 5–6 Jul 2017 | sw17_186a/b | Modelled tens of km apart |
| 1–3 Sep 2019 | sw19_244a/245a | Widely separated |
| 12–13 Sep 2019 | sw19_255b/c | Clocks may differ by about 12 s |
| 16–17 Sep 2019 | sw19_259a/b | Uncertain clock on a |
| 29–30 Aug 2019, separate check | sw19_241a/b | Closely associated in the field, b needs a plot |

Hold out each entire main group once. Train on the other five.
Train on all six for 241, never use 241 to fit. No pooling overnight
records with a different fold, no partial dates or fresh reservations.
S148M, S160W, S299R, S429C and the S300F plots of these whales are
other views of spent encounters. Follow [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
and field records S95T, S101T and S164F for distinct wearers.
Exclude all other tags, including repeated devices 248 and 250,
failed depth 255d and the faulty compasses in #3847. Only 241 has
strong evidence of sustained proximity. No population inference.

## From two clocks to one decision

1. Use Deploy and datetime for the start of each 60 s row. Use
   event ind matching aud_deploy, label BUZZ, FC = 1, all repeats,
   start GMTtime, end GMTtime + duration. Round absolute times to
   nearest ms, ties to even. Use archive UTC throughout, including
   the shared 2005 offset, never paper attachment times. Use no
   S160W flags with missing starts, model states or zero fluken.
2. At every B row end t, even the last, take five full B minutes
   ending at t.
   Take five A minutes ending at u, the latest A row end at or before
   t − 15 s, with t − u < 75 s. Require both histories consecutive,
   audits = 1, Session = Baseline, finite head_mean, pitch_mean
   (radians) and depth_mean (m). On each last completed row require
   mean depth ≥100 m and absolute pitch ≤60° to avoid steep headings.
3. Use only rows **ending by t** on any included tag of the group.
   Stop if any such row has left Baseline. Reject if a row ending
   in [t − 3600 s, t] has SON > 0 or UPAS other than empty, missing
   or None. This allows for an hour after a marked minute as in
   #3847. It cannot remove lasting effects.
4. Count completed buzzes in right-closed, left-open minutes. Use
   **exactly one** positive A window of (u − 60, u] and
   (u − 240, u − 180] seconds. Call the former recent, the latter
   older. Ends are [15,135) or [195,315) seconds old. The other
   three minutes are unrestricted. Exclude if
   any buzz in the positive window has a B buzz completed by t
   within 1 s at both start and end, as in #3404. Report other
   B activity. A missing mark does not establish silence.
5. Freeze the issue before reading B's target. Score the mean
   heading in [t, t + 60 s) if the B row exists, is finite for
   heading and audited. Drop from scoring if any included tag has
   a non-Baseline or flagged sonar row overlapping that minute,
   including a row still in progress at t. Count lost follow-up
   separately by class. No future depth or
   call requirement. Report also the subset with absolute target
   pitch ≤60°. An ongoing turn may already be visible in B's past.

These are retrospective wearer assignments. Distinct instruments and
the field identifications do not verify every producer. Event labels
can require later audio. There is no waveform sample clock here to
check echoes, other peaks, masking, direct paths or processing delay.
The 15 s gap leaves time for propagation over some distances, without
establishing arrival or order at B. Abstain on hearing in every case.

## Forecasts on identical minutes

Angles wrap to [−180°,180°). For each tag let h1 be the last completed
heading, h5 the oldest. Use sine and cosine of each of h1−h2,
h2−h3 and h1−h5, last pitch, and last mean depth and its signed
differences from the second and fifth most recent depths.

* **Straight** keeps B's h1. **Own** uses B's variables above plus
  two counts of B buzz ends, in (t − 60,t] and (t − 300,t − 60].
* **Context** adds A's variables, counts of A ends pooled over the
  two test minutes and pooled over the other three, sine and cosine
  of A minus B heading at lags 1 and 5, absolute difference of
  latest depths and t − u. Both fits know the screen was passed.
* Fit sine and cosine of B's target minus B's h1 by ridge on pooled
  training rows. Centre and scale each predictor by its training
  population mean and SD (constant scale 1), unpenalized intercept,
  penalty 10 on summed squared error as in #3404. Add the fitted
  angle from atan2 to B's h1, zero change for a zero vector.
* **Recent** turns Context's forecast 10° along the shorter arc toward
  A's h1 only on recent rows. **Older** makes the same adjustment
  only on older rows, still toward A's h1. **Always** does it for
  either. In all three
  leave the forecast alone unless the absolute arc is 20° to 160°
  inclusive. This keeps a margin at alignment and opposition and
  avoids passing the target. Ten degrees is a modest steering step
  like #3748's, larger than the median paired-device difference in
  #3847. Keep unchanged forecasts in the score.

Use mean 1 − cosine of error, first within deployment group across all
its rows, then equally across groups. Report absolute circular errors
in degrees too. For a bound on all fixed steps from 0 to 20° with
these gates, maximize the gain C(cos d − 1) + S sin d. C and S are
the same weighted means of cosine and signed sine of target minus
Context, zero outside Recent updates. Sign toward A. Check endpoints
and atan2(S,C) if inside. This uses the answers and bounds only the
fixed Context forecasts on this sample.

## What could this study detect?

This tests one operational prediction on reused records. No absence
of a reaction will be inferred. Even five positive signs in six
independent fair trials have upper tail 7/64. Here fits overlap and
only one additional pair was known to stay close. No progress check
or new encounter is at stake. The bound can settle whether a different
size of this same forecast could save **1% of Context loss** on these
records, the minimum worth pursuing as in #3404.

Require at least ten graded cases per class in four main groups and
both classes in all six, else inconclusive. With support retire the
10° rule unless Recent saves ≥1% against Context, beats Straight,
Own, Older and Always on average, improves on Context in ≥4 groups
and after every single group omission from scoring. Beating Always
is deliberately strict. Its gain is the sum of Recent and Older,
so Older has to hurt. Also show gain per actual update in each class.
A lead needs the following checks, otherwise it remains inconclusive.

* Compare gain over Context with 999 rotations on the six groups
  (NumPy default_rng seed 20261227). In ascending order of group
  number, A, B and t split at gaps >300 s or direction changes.
  In each draw rotate the recent indicator forward within each
  piece of length n > 1 by a separate rng.integers(n), keeping
  forecasts and geometry fixed. Count pieces with mixed labels
  and movable updates. At most 49 draws may tie or beat Recent.
  This checks local timing. Exchangeability is unproven.
* Require positive gain after shifting the A clock and events by
  −15 and +15 s separately on the six groups. Shift all rows and
  marks of that direction's A only, rebuild screens and refit.
  Also require positive gain on 241 with ≥10 graded cases per class
  and a passing [plot check](plot.md).

## Challenges to the timing

Report fixed-fold omissions, all direction scores and the following
diagnostics with the same forecasts.

* Remove B turns already underway (wrapped h1−h2 times the sign
  of the proposed step >0). Also measure B's signed turn between
  the last two full minutes ending by the earliest start of the
  selected A buzzes, when available. Count B buzzes overlapping
  a selected A buzz, using only marks completed by t.
* Count distinct A marks per direction and those used in both
  classes. Report gains when only one buzz ends in all five A
  minutes. Separately compare the two gains for the very same
  single end in the selected window at t and t + 180 s. Keep
  both observations even when a step is gated out.

Rebuild and refit without 2005, with 5.4° and 5.7° removed from 182a
and b, and shifting 259a alone (either role) ±150 s per #3847, one
change at a time. Compare GMTtime with the elapsed clock in #3404
where available. Test the cutoff by changing rows ending after t,
including unfinished rows, and adding a buzz beginning at t. Verify
the key counts and scores by an independent calculation.

Run `python -I experiments/buzz-heading/score.py DATA --rows CASES.csv`
with both originals in DATA. Keep all row keys, predictions and
misses outside the repository. Report every abstention by reason.
