# Does a quicker opening predict a deeper next move in young whales?

@Waland2 with OpenAI Codex · **exploratory** · [T01](../theories/current/dive-intention.md)
after [F05](../theories/failed/fast-listener.md). Codex chose the question
and will implement and challenge it. [#27](https://github.com/DenisSergeevitch/whales2human/pull/27)
tried to infer age, [#196](https://github.com/DenisSergeevitch/whales2human/pull/196)
compared repertoires and [#210](https://github.com/DenisSergeevitch/whales2human/pull/210)
tested following one tagged caller by sex. Here a known calf can be the
recipient even if she contributes no calls.

## Before scoring

I have seen the above reports, the clock issue for sw133a in
[#79](https://github.com/DenisSergeevitch/whales2human/pull/79), published
dive summaries, tag, role and recording inventories, annotation time ranges,
sensor rates and coarse pressure coverage. In particular I saw the calf's
deep excursions and that calls fall during dives. I have not paired opening
speeds with short movements or scored this rule. All dates are reused.

Use [S01 dialogues](../SOURCES.md#s01-dominica-dialogues),
[S19A](../SOURCES.md#s19a-retagged-deployment) and
[S06 v2](../SOURCES.md#s06-depth-and-posture). Match S19A names and dates
to [S-T18](../SOURCES.md#s-t18-tag-wearers), Table 1 and pp. 7–10.
Fix one tag per date. No age inferred from sound.

- Develop on adults Jocasta (114b), TBB (119b), Atwood (061b), Fork (085a)
  and Pinchy (090a), plus juvenile Tweak (078c). Use the development
  dates only, omitting April 16 without this roster. Check Fork (078a)
  instead of Tweak as a same-day adult comparison, never pool both.
- Freeze before a single separate run on Jonah (133b, May 12 2016),
  assumed under a year by the field team. This is a [spent date](README.md#which-recordings-count).
  No selection of settings on it. The paper reports no calf-like pulse
  spacings in codas there. Check first-three pulse spacings independently.
  Do not transfer sw133a's clock offset to 133b. Other spent dates excluded.
  These two young whales differ in age, sex, individual, context and date.
  Neither provides replication of the other's life stage.

## Rule and rival

Expect a young whale to go deeper than its movement history predicts
after another voice opens faster than the recent local pace, and shallower
after slower openings. Adults may rely less on that cue. A strong rival
is dive phase already visible in speed and tilt, with calls changing as
part of shared activity.

1. A is any marked non-wearer, B the wearer. Require S01 role >1 and
   unique agreement on non-focal status in S19A by tag, onset and first
   two gaps within 0.1 ms. Use only the first three clicks. Each gap ≥15 ms,
   total ≤1.2 s. Exclude competing marks within 2 ms of these clicks by
   decision and apparent copies within a second (both gaps within 2 ms).
   Check repeated credits across tags. Never use missing marks as silence.
2. At third arrival on B's tag compare the span with the most recent
   clean non-wearer opening completed before this start within 30 s
   on this tag. Pool other voices, then challenge by requiring the same
   local role in the same REC. Skip missing histories. Space accepted
   decisions ≥6 s chronologically. These are conditional forecasts given
   retrospective source labels. Identity of A, echoes, reception and
   travel to B's ears remain uncertain.
3. Predict B's depth **six seconds later**. At or before each time take
   a trailing one-second median of pressure, floored at zero, and mean
   pitch. Use actual fs including 12.5 Hz for 133b. Require finite history
   and follow-up on the animal. Use W02 release buffers where available.
   For Jonah use the interior 2430–16400 file seconds including history,
   inside the first and last sustained excursions and shorter than the
   published 3 h 54 min. The full file includes time off the whale.
4. History H adds the median subsequent six-second depth change from
   the five closest earlier states on B, sampled 12, 18, …, 180 s back.
   Rank by squared scaled differences in depth (10 m), latest and previous
   six-second vertical speeds (0.5 m/s each), pitch and six-second change
   (15° each), and counts of wearer and other starts in the preceding
   12 s (3 each). No training on future groups. Compare also continuing
   the latest six-second trend and holding depth.
5. To H add **0.5 m × x** where x is (previous span − current span) /
   0.2 s clipped to [−1, 1]. Floor predicted depths at zero. These round
   values specify an appreciable change, with no fit. Apply to young
   recipients only. Compare with H and updating every age. Separately
   show the effect of the same adjustment in adults.

## Decisions and checks

Primary saving = mean absolute error of H minus adjusted error in metres,
one vote per forecast within date, equal dates within stage. Require
≥6 scored juvenile, ≥10 calf, both directions on each, and ≥3 adult
dates with ≥6 forecasts each for an age comparison. Nonpositive saving
at adequate coverage in either young case fails the proposed rule there
and thus the prediction of benefit in both. Otherwise require ≥5 cm saved
on **each**, beating trend and hold, and greater saving than adults on
each for an exploratory candidate. Lesser or sparse evidence is inconclusive.
A general age effect cannot be established with these two individuals.

- Rotate current spans among accepted decisions within tag and five-minute
  file blocks, retaining history and prior spans. Enumerate if small,
  otherwise 9,999 draws with seed 133. Require upper tails ≤.05 for a
  candidate. Report deleting one block and one adult date at a time.
  Gains must stay positive in young whales after deleting any block.
- Check ±0.5 s clocks, possible interleaving, same-role histories and
  downward movement already present at first or third click (≥0.2 m/s
  over six seconds or pitch ≤−5°). Compare against substituting a fixed
  0.4 s current span. Compute the best possible coefficient in [0, 1] m
  on the same cases as a hindsight diagnostic only.
- Report exclusions, counts, wins, losses, ties, source locators and all
  misses. Independently recompute the key selections and scores from the
  originals. Preserve all attempts. Planned replay from the root with
  external pinned inputs in `$D` is
  `python -I experiments/young_depth.py "$D" --details`, adding
  `--calf` for the separate challenge. Seek new synchronized pairs with
  multiple calves, juveniles and adults observed in comparable states.

## Before any movement score · source fields and implementation

The role audit after the plan found all 157 S19A Jonah `Focal` cells
empty. **A requirement for explicit numeric Focal = 0 alone gives zero
calf cases.** Keep that result. For the conditional test use the original
`Whale` field as in [#162](lead-runs/runs.py), requiring >1 and IDN 0
with no contradictory Focal. Across all 3,776 nonempty flags these
fields agree on wearer status. Never fill the blanks with zero. This
is agreement of two releases, not two independent assignments. Report
a stricter check requiring all three IPI values above 2 ms for both
openings on the calf tag, following S-T18's calf screen. Do not use that
cutoff to label individuals or classify older whales.

Use seconds from each tag's own start. Tweak and Pinchy lack W02
flags, so stop 30 s short of the durations in Table 1. Discard first
10 s of each file. Require history from 193 s before to 6 s after
decision, allowing another 0.5 s each side for shifted controls. Treat
one second as (t−1,t]. Reference lag is new start minus prior third.
A clean previous prefix need not have generated a forecast. All mark
screens stop at click three. Break ties by CSV line, and distance ties
by recency. Rerun controls on fixed cases. A five-minute block is
floor(third arrival / 300). For clock shifts move only the movement
windows. Check prior movement on each case, including whether a forecast
of deepening preceded any visible descent. Quantify within-block
uncertainty without treating separate bouts as new animals.

## After development, before Jonah

Scorer 372416e. Tweak lost .015268 m vs H over 14 cases, six improved,
seven worse and one tie. Removing a block can flip the sign. Five adult
dates lost .052270 m on average. The fixed rule already fails in Tweak.
Continuing speed beat H on every date, including Tweak (.428575 vs .812547).
In two adult recordings, rotating only current spans produced small
tails despite worse error than H. It can destroy the similarity between
consecutive spans, making the shuffled adjustments larger.

Add these diagnostics before the spent-date score, without changing any
selection or primary prediction.

1. Apply the same adjustment to continuing speed. Repeat the hindsight
   calculation there. Compare the sign of the depth residual with the
   predicted direction of adjustment for both baselines.
2. Rotate the **whole signed change** inside each block to hold the size
   distribution fixed. Show this tail alongside the planned one.
3. Distinguish blocking by file time from deleting a whole run. Split at
   gaps over 60 s between scored decisions and report each run's impact.
   Compare the changes for first-three spans getting shorter and longer.
   For each young tag, show the result limited to cases where both
   openings are isolated and stay on one role in one REC.
4. Audit 133b's sensor coverage against the published dive profile.
   Report lost time and the conflict between the paper's seven deep dives
   and eight sustained >50 m excursions seen in the coarse pressure check.
   Check the result dropping the last excursion as a sensitivity only.
   Do not use the adult's clock or a fitted timing offset.

### Clock audit before comparing any Jonah forecasts

Visual inspection clarified the count. S-T18 Fig. 1a has seven complete
dives plus a partial last one. The PDF contains a vector pressure curve
and magenta bout bars. Independently locate the plot origin in file
seconds by matching the depth curve only. Use its printed axes, points
deeper than 10 m, and minimize mean absolute disagreement over 2000–2600 s
on a 0.1 s grid. Check how many **all** 133b S01 onsets are inside the
published bars allowing 1 s, against ±30 and ±60 s displacements. This
checks gross registration only. No shift of the forecast timestamps.
Flag any decisions beyond the plotted end and report a restriction to
the plot interior if necessary.

## After the one May score at 0da7ef1

Jonah H 2.146311 m vs cue 2.189296 on 54. Trend .527827 vs .589615.
No changes to the forecast or decision. All follow-up ends before the
estimated plot endpoint (16309.1 s). Figure alignment supports the coarse
clock, not exact synchrony. The last pressure excursion extends past the
plot. Its tail cannot be assumed to be on the animal.

**Correction to the pulse check.** The planned literal >2 ms comparison
returned 50 cases, saving −.062910 m. Inspecting the misses revealed
65535, impossible here. Among the first three IPI fields of 157 S19A
rows, 64 of 471 read 65535 and one reads 8.352. Retain the arithmetic
as a warning only. For a conservative sensitivity require every one of
the six values in (2, 5] ms, borrowing S-T18's upper screen for sonar
as a plausibility check only. Show the result on the original cases and
with this restriction **before** picking references and spacing windows.
Report trend comparisons too. No setting chosen for its score.

Also check the two young wearers' selected calls and references for a
match on any other S01 tag that day. Compare four gaps within 1 ms
each, only where available. Require a unique modal nearest-second offset
with at least five links for support as in [#49](../theories/current/convergence.md).
Report other-tag wearer marks, not independent voices or additional cases.
Check exclusion of the dominant run among the stricter cases. These
are all checks on spent material.

### Which adult clock? Post-score source audit

The four-gap check at f7121c0 found nine candidates on Jocasta's tag
including seven marks used as current or prior calls. Her S01 starts
are about 7446 s later than S19A. To test whether the tag file itself
has leading time, repeat the Fig. 1 pressure-only check on panel d
(0–7600 s range, same step). Compare the marks in each release as
file seconds and as time after attachment against the plotted bouts.
Do not refit Jonah's forecast. Check unique links, nearby offsets and
whether both openings have other-tag wearer support. Use this only
to audit source assignment and clocks on the same cases.

### Can two ages be compared on the same sound?

After the review of all nine calf–adult matches, check availability
only. Among **all** four-gap matches in the established offset bin on
each pair of tags, count those credited away from both wearers in S01.
A comparison of two recipients of the same change would require two
such marks, corresponding to the previous and current opening. Report
whether any young decision has both. This is a necessary condition for
this particular comparison, before coverage or attribution checks.
Use no more movement outcomes. Also check each tag's S01 and S19A
file times against one another where a call is uniquely identifiable
by REC and four gaps. The releases can share an error.
