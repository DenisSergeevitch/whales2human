# Do the two lost crossings survive separate clocks?

T-531, [#531](https://github.com/DenisSergeevitch/whales2human/pull/531).
Retrospective correction on 21 December 2026 after
[@lazarevtill's revised #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
We know the original 68 development and 66 April opportunities from
[#509](https://github.com/DenisSergeevitch/whales2human/pull/509), our two
lost crossings and the published step estimates. No new scores yet.

## Prediction

Dropping flat minutes will still remove every warning for the same 078c
crossing (sample 140651) and 091a crossing (211416) after correction.
A rival explanation is that the original clock admitted the wrong windows.
For each crossing require ≥1 eligible minute before exclusion and none after,
for every listed correction. A retained warning defeats the prediction.
No eligible warning means the original coverage does not transfer and
leaves the exclusion effect there untestable. Preserve all original results.

## Procedure

Repeat [the original grid](ascent_grid.py), same S06 v2 and S429C files
and checksums, both directions on five date pairs, without fitting a model.
Use B's own pressure minutes at issue. B is a potential recipient only.
A is the other recorder with regular search detections, no verified caller.
Hold fixed all pressure, pitch, click-gap and shared-window rules. Test
dropping B's 30 s depth range ≤.25 m against retaining all eligible minutes.
Target is B's first 30 m crossing in the next 180 s followed by ten seconds
deeper than 20 m. Count by (tag, native crossing index), never independent
minutes or clicks. Also report minutes entering and leaving, missing outcomes,
positive minutes, and partial and complete losses. The two original cases
are the only primary comparison. No population inference or #509 model scores.

For a common axis use the original first-tag time and add the same pair
offset as before to the second, then add these steps to the named tag:

- 078c pressure and clicks from 16345.6 s inclusive, add 11.23 s.
  Repeat at 9, 13 and 17 s. These are stresses, not continuous bounds.
- 091a pressure from 6432.4 s inclusive, add 11.23 s. Keep raw search
  clicks on their original clock. The post-step sensor offset is 2000.24 s.
  Repeat also with 11.268 s (2000.202 s) crossed with all four March choices.
- Use the latest A pressure sample at or before issue minus five seconds,
  detections in (−25,−5] s on A, shared-click veto in (−60,0] s on B.
  Preserve A's original ≥600 s and file-end checks in file time.
  Discard B windows spanning a step anywhere from −60 through +190 s,
  or an A step or missing time from −25.9 through issue on the common
  axis. Include the jump interval between the adjacent pressure samples.
  Count discards after B shallow and A coverage checks, before A depth
  and click gates. Count B shallow windows spanning a step separately.
  No interpolation. Print the no-step replay first as a control.

This separates a measurement correction from a change in the flat rule.
Even perfect transfer would leave source, hearing, attachment and the
behavior of unobserved whales unresolved. No new encounters or test set.
