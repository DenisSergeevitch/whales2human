# Does an accelerating opening predict a change of direction?

Owner @ormeilu. Exploratory extension of [W04](../discoveries/fourth-click.md)
and [F02](../theories/failed/descent-command.md). W04 concerned the caller's
own continuation. Here a sharper acceleration might precede reorientation
of a second animal. Unlike [#13](https://github.com/DenisSergeevitch/whales2human/pull/13)
we use relative timing at click four and the angle between two 3D body
directions. I saw launch results, related PRs including #19, #21 and #30,
table structure, role counts and archive metadata, no movement outcomes
for this test. These are reused recordings.

## Freeze before scoring

- Use the [Assayag et al. table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  and [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture). One tag
  per development date, sw106a, 114b, 119a, 061b, 078a, 085a, 090a.
  No six spent dates. Leave one date out. Freeze code before a single
  transfer to sw103a (12 April 2016) trained on all seven. This date
  appeared in #19 for acoustic timing. It is separate from training,
  insufficient by itself for replication.
- A = any non-focal mark (Focal 0, IDN 0, role >1), B = wearer of the
  recorder. Assignment by annotation, independent of B's measured turn,
  uncertain even when fields agree. Require three gaps each 15–600 ms.
  At fourth arrival t use log(mean of gaps 1 and 2 / gap 3), expecting
  a **larger** turn as this increases. Include all such prefixes so the
  rule requires neither a final length nor the W04 subset. Reject any
  prefix click within 2 ms of a competing mark observed by t, or a
  possible echo (another four-click prefix within 1 s with all gaps
  within 2 ms, already observed). Drop cross-tag lookalikes on the
  same day using that gap tolerance regardless of clock as a conservative
  provenance veto. Process in fourth-arrival order, taking the first
  eligible cue and skipping the following five seconds. Count every veto.
- Predict B's unsigned angle in degrees between its forward directions
  at t and t+5 s, from pitch and heading (roll alone does not count).
  Use the last 10 Hz sample at or before each time. Require finite
  sensor coverage from 10 s before onset through the endpoint. Respect
  W02 release cutoffs, also trim the final 30 s on each tag.
- Rival: ongoing turning and shared dive or social activity explain
  both the rhythms and the turns. Baseline uses depth, pitch, vertical
  speed over 5 s, angles over the last 1 and 5 s and preceding 5 s,
  angle from onset to t, counts of focal and non-focal starts in the
  10 s before onset, and log first-to-fourth duration. Add only the
  acceleration measure. Standardize from training rows, ridge least
  squares on degrees (sum of squared errors + 10 times sum of squared
  slopes, free intercept), clip forecasts to 0–180 degrees.
- Primary gain = baseline minus augmented mean absolute error, averaging
  dates equally. Show each date, all misses and largest-date removal
  with refit. Enumerate whole-date sign flips. Compare to moving the
  cue values one eligible event forward cyclically within each date
  (refit), and check cases with under 5 degrees of change in the
  preceding 5 s. Also check isolated openings with no other starts
  from 1 s before onset through t. These checks use the frozen predictions
  on subsets except where refit is specified.
- Retire this rule for nonpositive development or transfer gain.
  Require at least 0.5 degrees gain on both, positive full-training
  cue slope, development one-sided sign-flip fraction at most .05,
  positive development gain after deletion and in both subsets, and
  better than rotation in both samples for a candidate. Otherwise
  inconclusive, including fewer than four scored development dates
  or ten transfer windows. No inference about unmarked silence, hearing,
  agency or meaning. No tuning to rescue a miss.

Replay target: python3 -I experiments/bend.py INPUTS --events
(add --transfer for the separate date). Check counts and scores by an
independent implementation. Keep inputs outside the repository.
