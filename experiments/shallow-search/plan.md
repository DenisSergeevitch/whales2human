# Will a shallow whale leave sooner when its companion clicks fast?

@Waland2 with OpenAI Codex · 2026-12-21 · exploratory [T01](../../theories/current/dive-intention.md)

[Earlier warnings](../../theories/current/one-minute-departure.md) sometimes
came after the wearer was already tilting down. Use regular search clicks
on another tag here, not five-click codas. A whale still at the surface
might follow an active forager sooner when its search pace is fast.
The strongest rival is their shared dive cycle. A's movement and earlier
clicking and B's time shallow may already carry that information.

**Already seen.** I read [#429](https://github.com/DenisSergeevitch/whales2human/pull/429),
[#472](https://github.com/DenisSergeevitch/whales2human/pull/472),
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480) and
[#496](https://github.com/DenisSergeevitch/whales2human/pull/496) on
overlapping records, including warnings about shared detections. I
checked input structure and development eligibility using past data only.
Of 658 shallow minute marks after a current motion check, 83 had eight
regular gaps. I chose 0.50 s from the observed spread. No departure
scores or future depths for these forecasts seen. No new encounters.

## Freeze before scoring

- Use [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
  pressure and pitch at 10 Hz with Marques and colleagues' S429C
  `clall.txt` at the [#496 pins](https://github.com/Waland2/whales2human/blob/301583bd9141ce2130fd991de3feacb45c39c387/experiments/search-return/files.sha256).
  Add the following seconds to the second tag's time to obtain the first
  (#429). Use both directions and just one pair per date.

| Pair | Seconds | Use |
| --- | ---: | --- |
| 2014 119a/b | 1870.17 | development |
| 2015 061b/c | 3833.84 | development |
| 2015 078a/c | 2466.84 | development |
| 2015 090a/b | 1449.72 | development |
| 2015 091a/b | 2011.47 | [spent](../README.md#which-recordings-count), replay once after freezing code, also ±11.27 s per [#488](https://github.com/DenisSergeevitch/whales2human/pull/488) |

- Issue at each whole minute on B's tag with ≥600 s on both clocks.
  Stop 30 s before [W02 flags](../dive.py) or file end. Floor times
  to sensor samples. B must stay at ≤10 m for the past 30 s. Both now
  and 25 s ago require one-second mean pitch ≥−5° and descent <0.2 m/s
  over five seconds using trailing one-second median depths. Require
  A ≥30 m at cutoff five seconds before issue. Require B coverage
  through +190 s. These are offline labels with time of availability
  approximated from recorded marks. Five seconds allows travel over
  7.5 km at 1,500 m/s, with unknown actual range and clock error.
- On A take unique marked clicks in the 20 s ending at cutoff (left
  open). Require ≥8 adjacent gaps of 0.25–1.50 s, taking their median.
  Fast means <0.50 s. Skip possible copies if five consecutive marks
  on A in this window match five on B through issue within 2.5 s at
  the start and 2 ms per gap. Wearer credits come from the source,
  independently of this forecast. Check click depths against pressure.
  Missing marks cannot establish silence. Direct paths, attachment
  throughout and hearing by B are uncertain.
- Outcome is B reaching ≥30 m in the next 180 s and remaining >20 m
  for the following ten seconds. Report distinct first crossing times
  as well as overlapping forecasts. Require finite data, no imputation.
- Hold out one whole development date at a time. From each other date
  take up to five nearest eligible minutes in Euclidean distance.
  Use B's depth, speed, pitch, time shallow capped at 600 s and last
  minute's mark count. Use A's depth, speed and pitch at cutoff and
  count and typical regular gap in the preceding 20 s before this
  window. Fix scales and missing-pace coding in code before scoring.
  With n neighbors set p = (departures + 1)/(n + 2) and q = (fast + 1)/(n + 2).
  Multiply p's odds by 2 raised to (fast indicator − q). Thus fast vs
  slower doubles the odds with the same history. Compare these two
  forecasts on exactly the same cases. Train April on all development.
- Score mean squared probability error (Brier), equal dates. Below
  30 forecasts, eight of each pace or three mixed dates, abstain.
  Otherwise retire this adjustment here for no saving or a loss.
  A promising effect needs ≥.005 saving, gains on ≥3 dates, positive
  after each date deletion with refit, ≥6 distinct departures across ≥2
  dates, and better than 95% of 999 circular shifts of fast labels
  within date and direction, recomputing q. Also require gain on the
  spent replay with both tempos and no loss under either clock shift.
  Otherwise inconclusive. Shifts test timing imperfectly as dive stage
  changes. Report the deletion range, losses and counterexamples.
- Challenge with the first eligible opportunity per nonoverlapping
  190 s on each B and check B's movement before A's window. Compare
  to a simple surface-duration forecast. Rebuild counts and forecasts
  separately from originals. No tuning on later data.

Planned replay from the root with Python, NumPy and SciPy

```sh
python3 -I experiments/shallow-search/score.py "$D" "$D/dev.csv"
python3 -I experiments/shallow-search/score.py "$D" "$D/april.csv" --april
```

Keep the local table with tag, minute, cue locators, outcome, both
probabilities and loss difference for every decision outside the tree.

## Implementation decisions before scoring

Use the [scorer](score.py) feature scales and stable distance ties in
pair, direction then second order. A's depth is the trailing one-second
median. Use the earlier window's median of qualifying gaps when at least
one exists, otherwise set the centered value to zero and flag missingness.
The simpler forecast uses only B's time shallow with the same neighbors
rule. For the prior check compare B's depth changes during the 20 s ending
25 s before issue. Sample rotations uniformly including zero shifts.
Count every test row once per scoring pass.

Add an attachment sensitivity using [T-210's key](../recipient-sex-plan.md#before-scoring)
and [S196T Table 1](../../SOURCES.md#s196t-tag-inventory). Drop 061 as
the table does not identify both wearers here. Cut off the others 30 s
before reported durations measured conservatively from file zero. Those
durations need not be release times. Keep W02 cutoffs in the primary test.
The study reports the same individual on 078/090 and another on 119/091.
Exclude the other date with a known repeat from training as a second sensitivity.
No changes to the decision rule.

## Development decision and further challenges

[Frozen code](https://github.com/Waland2/whales2human/commit/617a70e93ebf75c3a7bcbded5deee0a340421968)
gave 14/37 versus 9/31 on four dates. Brier .196688 → .194972,
saving .001716, below .005. Deleting a date gave −.003782 to +.005326.
77/999 rotations did as well. The 29 spaced forecasts lost .008697.
Inconclusive even before April. Keep all forecasts and the original rule.

Three adjacent forecasts on 078c before the same 24,465.4 s crossing
look unusually influential. Post hoc on development only, remove each
distinct departure in turn, excluding all its successful windows from
training and evaluation, and report separately the result with other
forecasts held fixed. This tests influence, with outcome-dependent
selection. Also refit at all 60 whole-second origins of the minute
grid, applied to all dates together. Check the full and spaced samples.
These reuse the same dives. Do not choose a preferred grid.
Score April only by the frozen replay protocol.

## Replay decision

Removing the three warnings reversed the development gain (−.003553
with refitting). Half of the minute origins gained. April at the
original offset gave 1/16 versus 10/50 and .222702 → .196896 despite
the lower fast rate. Both clock changes gained too. The shallow-time
comparison alone scored .175933. The primary verdict stays inconclusive.

After seeing this, split the April saving by fast and slower calls.
From the saved probabilities, compare forcing the slower update everywhere
and enumerate all paired circular shifts of the actual flags within each
direction, leaving the development estimates fixed. This distinguishes
good timing from a general reduction of overpredicted risks and a change
in the proportion of fast windows. These are diagnostics on the spent
replay. No new forecasts on the raw data.

## Coverage concern found during verification

The [April check](influence.py) found that even forcing the slower
update everywhere reduced loss to .164946. 853/1,040 timing rotations
matched or beat the observed score. The independent recount matched.

I inspected the ends of the records after scoring. All seven 061c
recipient decisions came after its last depth over 30 m, with almost
flat negative pressure. Suspect a loose tag. Treat these as uncertain
and refit without this recipient, keeping the other direction. Also
check every development tag for a trailing 30 s depth range ≤0.25 m
at issue and refit excluding those windows. This second screen uses
no future pressure but its threshold was chosen after inspection.
Repeat the single-crossing challenge on the rescore without 061c as
recipient. Keep the original scores, the separate field screen and
the April replay intact.

Without those seven cases, Brier was .197501 → .198863 across 61.
The low-range exclusion removed 17 cases and lost .008992. I looked
at the final ascents in 600 s blocks, then measured the last 300 s
ending at the last >30 m sample on every tag, including after possible
release. This is a descriptive check on the 061c concern. It does
not establish a release time or affect any forecast.

## Can changing the odds multiplier alone rescue this rule?

After the observed errors, bound the best possible development saving
for any common odds multiplier ≥1 in place of 2. Hold the baseline,
fast cutoff, neighbors and expected fast proportion fixed. Do this on
the original grid with and without 061c as recipient. Use monotonicity
of each individual loss between successive settings to cover the entire
range, including the limit at infinity. Check the original .005 minimum.
This deliberately allows hindsight and only measures what could fit
these decisions. Keep the April replay and the primary verdict fixed.

The best possible savings are below .002009 and .000279 respectively.
A separate log-odds grid and slope bound in [check.py](check.py) check
that both must fall short of .005. No additional test dates used.
