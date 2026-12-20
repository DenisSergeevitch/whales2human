# Does a familiar Caribbean rhythm predict less vertical displacement?

@Waland2 with OpenAI Codex. Exploratory follow-up to
[F05](../theories/failed/fast-listener.md) and
[#227](https://github.com/DenisSergeevitch/whales2human/pull/227).
The [turn test](https://github.com/DenisSergeevitch/whales2human/pull/329)
compares regions. Here compare **two dialects in the same region** and
ask about the magnitude of the wearer's next depth change. Shared dive
phase could explain both the sound and the movement.

Before scoring I read prior results on these deployments, including
[#204](https://github.com/DenisSergeevitch/whales2human/pull/204), and
the published unit contrasts. I inspected archive headers, file metadata
and year/unit counts. I have not computed these cue or movement scores.
No spent S01 dates. No new biological sample claimed.

## One feature, fixed outside the movement data

Use FULL in [Vachon et al. S28V](https://doi.org/10.6084/m9.figshare.19732274.v1)
via [#28](https://github.com/DenisSergeevitch/whales2human/pull/28).
In 2005–12 take SGUnit A D F J N R T U V versus K P per
[Gero et al.](https://doi.org/10.1098/rsos.150372) and
[clan comparison](https://doi.org/10.1098/rsos.160061).
Use the four positive opening gaps in every call reaching click five.
For a query vector x, average exp(−||x−g||²/(2 × .025²)) over reference
openings g in seconds per unit. Average units equally per clan. Cue =
log((.001 + EC1 mean)/(.001 + EC2 mean)). Neutral for distant openings.
This measures resemblance, without classifying a visitor or a listener.

Check separation with the query unit left out, excluding its recording
dates from training too. Expect higher mean scores for EC1, including
in a separate 2019–20 check using single FVUnit names from the same
list against the full historical reference. Report support by unit.
These labels themselves depend on repertoire. To test specificity, score
the movement rule with each of the **54 other** two-unit groups as EC2.
These correlated rivals form a ranking, not a randomization p-value.

## Forecast

- At click five of a nonwearer A on B's tag, predict **smaller absolute
  depth change over the next ten seconds** for a higher score. No later
  click, final type or duration. B's movement is continuous, including
  during calls. This measures net displacement, even if B reverses.
- Use the [T-37](../theories/current/entry-motion.md) views, one per date.
  S01 development 106a 114b 119b 061b 078a 085a 090b, holding out whole
  dates. Reserve S19A 103a for a single transfer trained on all seven.
  S01 role >1 with a unique agreeing nonfocal S19A opening on that tag
  (onset and four gaps within 1 ms). On 103a use S19A nonfocal only.
  Pool other voices. Reject rival marks within 2 ms and prior possible
  copies per [F05](listener.py), using arrivals through click five.
  Check stricter isolation and corroboration by a focal tag. No inference
  of silence, direct path, individual identity or hearing.
- S06, file seconds, 10 Hz, sample at or immediately before click five.
  Trailing five-sample median pressure. Require finite histories and
  endpoint with T-37 release buffers. Take the first eligible fifth
  click, then wait ≥10 s between forecasts. Count missing follow-up,
  conflicts and every exclusion. Log each retained row, both forecasts,
  observation and gain. Rows count header as 1.
- History knows depth, signed and absolute depth changes over 2, 5
  and 10 s, signed change in the preceding 10 s, mean last-second
  pitch, its five-second change, counts of wearer and other starts in
  30 s before onset, span and coefficient of variation of A's four
  gaps. Add only the dialect score. Standardize on training rows,
  unpenalized intercept, ridge penalty 5 on summed squared loss,
  floor forecasts at zero. Compare also repeating the last ten-second
  magnitude. Primary gain = history minus augmented mean absolute
  error in metres, averaging dates equally.

## Attempts to break it

Show gains by day, refit omitting each development day and rotate
scores within recording in time order (999 draws, seed 52, refit).
Check for pre-existing slowing by comparing prior 5 s magnitude with
the preceding 5 s, and repeat without already slowing cases. Check
a forecast of the ten seconds ending before A starts as a negative
control with appropriately earlier sensor history. Report assignment
and dominant-recording sensitivity. Recount the main comparison from
source locators independently.

Need ≥100 development forecasts over ≥5 dates with varying scores and
≥10 transfer forecasts for the respective stages. With support, a
nonpositive gain in either stage or a nonnegative full-development
coefficient retires the directional update. A candidate needs ≥.02 m
saved against both rivals in both stages, positive date deletions,
rotation upper tail ≤.05 in development, fewer than three partitions
tying or beating the real one in development, both repertoire checks
and robustness to prior movement and assignment. Otherwise inconclusive.
No threshold search. Even a win needs independently localized calls
and additional encounters from both clans.

Planned replay from the repository root, external inputs only.

```sh
python3 -I experiments/clan_depth.py "$D" --details
python3 -I experiments/clan_depth.py "$D" --transfer --details
```

Use the [pinned files](../SOURCES.md) and S28V v1, file 35056751,
SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`.

## Implementation decisions before movement scoring

The acoustic check at `f47f87b` gave unit means +2.897 / −3.723
historically and +2.719 / −3.911 later (three vs one units).
A shared-date exclusion leaves all ten other units represented each
time. No cue tuning. Freeze the following implementation choices.

- Count starts on the selected tag, across REC boundaries. Shift
  both motion history and start counts for the placebo to the start
  of the past window. Give both models the future opening's span
  and variation in that deliberately backwards comparison.
- For sensitivity subsets, retain original positions then subset
  and refit. For the two-tag audit only, retain the primary fits
  and inspect errors. Apply [T-132's clock search](pitch_delay.py)
  on four-gap matches within 2 ms, ≥5 offsets in the densest two
  seconds, ±1 s around their median and a +30 s decoy. Require
  a one-to-one match and agreement of S01 and S19A on the other
  wearer's focal label. These retrospective matches cannot prove identity.
- Use population SD. Rotations include zero, refitting development
  folds. On transfer rotate only the new recording scores.

## After development, before transfer

The first movement run stopped on a Windows CSV decoding error
before scoring. Explicit UTF-8 in `f2b8207` fixed that. On 437 forecasts
MAE rose from .6352075 to .6383004 m. Three of seven dates improved,
21 of 54 alternative splits did at least as well, 703/999 rotations
matched or beat the gain. All day deletions lost. Retire the update
regardless of transfer.

Only five printed scores were nonpositive, all on 061b. S19A Unit
is constant per selected development tag but A and U recur across
dates. Add these descriptive challenges before 103a.

1. Report signs by date and repeat on strictly positive scores
   only. This diagnoses whether the few opposite or neutral cases
   alone explain the failure.
2. Hold whole S19A Unit labels out of motion training. Separately
   strip all development units from the historical EC1 reference,
   retaining the date folds. Neither assumes a particular caller
   belongs to the group on the annotation.
3. Could we just scale the forecast change? Compute a hindsight
   upper bound on MAE savings by multiplying (cue forecast minus
   history forecast) by any one nonnegative number shared by all
   predictions, allowing even negative predicted distances on this
   line. Minimize absolute error at zero or at a residual crossing.
   Keep the original nonnegative forecasts as the only scored rule.
   This diagnostic addresses a wrong update size, not other models.

Keep the same primary forecasts and thresholds. Score 103a once,
including those diagnostics, and independently check the arithmetic.

Development checks at `cedac7e` all retained a loss. Holding out Unit
cost .003080 m and removing A, J and U from the reference cost .003636 m.
The best multiplier was zero. One positive score rounded to zero in
the nine-decimal display (row 1087), leaving four strictly negative
scores. Positive-only loss increase .002622 m. Print cue scores in
significant digits to expose tiny values. The transfer label ZZZ is
unresolved, so no social-group independence is assumed on transfer.

## After 103a, explanation only

The reserved run at `bffebd4` gave .7043332 → .7317267 m on 27
forecasts. All 27 predictions moved upward. Zero was again the best
common multiplier. In an independent recount 23/27 cues fell below
the training minimum. No reserve remains.

To explain the shift I inspected [Vachon et al. Figure 1](https://doi.org/10.1098/rsos.211737)
and S28V metadata after scoring. On 12 April 2016, FULL has 135
sw103a records with SGUnit ZZZ and FVUnit EE, group 84. EE appears
in the red EC2 cluster. The coda numbers in S19A differ. Check each
selected 103a prefix for a unique same-recording, same-count match
within 1 µs per gap, and check whether the same reference contrast
occurs among calls assigned to the wearer. Never add these views to
the training set or infer a particular animal's clan from its call.

As retrospective diagnostics keep the coefficients fixed. Compare
the original test with truncating transfer scores to the development
range. Separately reverse their sign to ask what the same forecast
would do if EE's own repertoire were the reference instead. This
last contrast uses a retrospective group assignment and cannot
validate a new forecast. No other model search.

## Final credit guard after upstream #19

At `33faa9b` all 27 test prefixes had one match to EE and all 42
eligible wearer openings scored negative. Capping cost .012516 m.
Reversing saved .000480 m in hindsight. Neither changes the failure.

After syncing [#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
I noticed that my two-tag screen checked A but left possible double
credits in the 30-second activity counts. B's pressure never needs a
vocal label. Its count does. Apply #19's same-date double-credit flag
to all development views (focal, equal length ≥4 clicks, every gap
within 2 ms). Exclude fixed forecasts with any such start counted,
without replacement, and refit all comparisons. Exclude disputed
focal links from the secondary attribution check too. Screen the
placebo's own count interval separately. Keep the original results
reproducible. This is a retrospective correction on used outcomes.

At `e31ab17` the guard removed three prior histories on 090b.
The [final comparison](../theories/failed/clan-depth.md) still failed
in both samples. The [replay](README.md#t-358-caribbean-dialect-and-depth)
keeps the earlier version under `--original`. No unused test day remains
in this design.
