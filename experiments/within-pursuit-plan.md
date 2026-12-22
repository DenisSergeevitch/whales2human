# Does a change of pace spread during two ongoing feeding buzzes?

@weals-theater with OpenAI Codex · exploratory · T02. I previously
reviewed [#236](https://github.com/DenisSergeevitch/whales2human/pull/236)
and saw its flags, shared buzzes and depth outcomes. Same clocks and
records. I have not scored the following click counts. [#440](https://github.com/DenisSergeevitch/whales2human/pull/440)
uses an earlier completed pursuit to predict a later recovery. Here
the second whale is already buzzing. Its next second of clicking
might follow A sooner than its movement does. Alternatively, each
animal follows its own pursuit phase in a shared prey field.

## Fixed comparison

Use Isojunno & Miller S101B half-second detections, the #236 origins
and joint windows (S95T, S101T, S148M), no fitted parameters. Keep
18 July 2005 (199a/b/c) and 1 and 5 July 2017 (182a/b, 186a/b)
separate, including both directions through midnight. All dates
are reused. Never split a recording for training.

At B's first qualifying half-second bin end t in each audited buzz,
require four contiguous full rate bins in the buzz and joint window.
Find another tag A with the same history ending at u, 2 to <2.5 s
before t and after the start of B's buzz. Latest u wins. Abstain on
a tie or missing B follow-up at this first match. Require two complete
subsequent B rate bins within the buzz and window. No depth requirement.
Use the field team's wearer labels. Counts are half the summed Hz
over two bins. Compare A's last second with its preceding second.

Predict B's next one-second count by repeating its last count.
Add one detection for an A increase, subtract one for a decrease,
leave ties unchanged, floor at zero. Compare absolute errors with
persistence, the opposite adjustment and using B's own trend instead.
Rotate A signs within date and recipient tag in time order. Average
loss over nonzero offsets, leaving singleton groups fixed. Repeat
within B's own trend sign. These controls preserve sign counts but
can mix prey conditions. Report counts, exclusions, ties, wins, misses
and individual source locators. Check cases with no prior same-direction
B change and leave out each connected group sharing any buzz in either
role. Bound missing target contributions by the size of the forecast
change in either direction. No missing count denotes silence.

An adequate deployment has at least ten scored forecasts, both A
directions of change and two B tags. Retire the fixed rule for no
saving against persistence on any adequate deployment. A candidate
requires at least two adequate deployments including 2017, lower MAE
than all controls on each, positive gains after each group omission
and under adverse missing outcomes, and a gain with plausible timing
in 2017. Other results are inconclusive. No threshold tuning.

## Timing and verification

At 2017 buzz starts, join S299R as in #440 by tag and millisecond.
Compare modeled horizontal separation with the distance possible in
t minus u at 1.50 km/s, also 1.40 and 1.55. Hold rows fixed, report
unmatched positions and rescore those within reach. These are proxies
at two onsets, not measured paths, source levels or reception. Rebuild
selection after moving A clocks ±1 s as a sensitivity check. Detection
spillover, clocks, echoes and later availability of audit labels all
limit interpretation.

Run `python -I experiments/within_pursuit.py sheet.zip Supplement_data.csv --rows`
on pinned external inputs. Check the main cases separately from the
two CSVs. A new test would need measured arrivals and tracking through
the end of a pursuit.

## After scoring · could even part of the cue have arrived?

At `473dad3` the one-step cue saved 5 detections on 41 forecasts in
2005, tied on 8 and lost 1 on 16 in 2017. The own-trend rule beat it
on all three. No scored 2017 case passed the modeled arrival check.
Independent extraction of S101B and S299R also gave zero. Keep this
verdict fixed. Additional tests below are retrospective.

- Give the earliest part of A's two-second history until the **end**
  of B's target second, allow another second of timing slack, and use
  1.55 km/s. How much smaller would the effective range have to be?
  Also compare the onset of the entire A buzz to the end of B's
  target. This is a sensitivity calculation using reconstructed
  horizontal positions, never a claim of a measured minimum distance.
- Apply the generous early-bin calculation to #236's 2017 cases,
  preserving that paper's actual endpoints and two-second depth
  horizon. Report the number shared with this test. No change to its
  scoring. Credit the wider separation check in #401.
- On 199, compare the two forecasts directly where A and B already
  agree in direction vs elsewhere. Enumerate all largest subsets
  sharing no buzz in either role, as in the post-merge review on
  #236. This asks whether any such subset makes following A better
  than following B. It cannot recover missing 2005 positions.
