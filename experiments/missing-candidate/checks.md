# Did the three trains really overlap?

25 December 2026, @Serouce with OpenAI Codex. Written **after** the
[primary](plan.md) scores at `8e1b44fa76`. Both implementations
reproduce the parent. On later trains, 281/321 correct without a
cutoff becomes 216 correct and 125 false acceptances at 0.100 ms.
The best single radius under the 10% budget keeps 85. The corresponding
far counts are 149/163, 123, 61 and 37. Both predictions retire.
The checks below cannot change that decision.

Three bearings in one minute could be successive directions of one
moving animal, or a split echo. The [T-2686 overlap check](../who-clicks/after.py)
looked for five clicks of each train inside the other on one sensor.
Here require all **three** inside one common interval on **two** local
hydrophones as well as the delay screen in the first plan.

- Use only the two [T-2686](../../discoveries/who-clicks.md) exports of
  [S09](../../SOURCES.md#s09-whalesonic) click times. SHA-256 as stored:
  `decisive-A.csv.gz` `bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1` and
  `decisive-B.csv.gz` `821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33`.
- Retain the original queries and choices without replacements.
  Match each reference by time, site and direction. If that key is
  not unique in the full voices table, or a key and hydrophone is
  repeated in the click export, mark that reference unavailable.
  Use A1/A2/A3 for A and B1/B2/B3 for B. Require ≥2 local hydrophones
  with nonempty click lists for all three references, else count as
  uncovered. On each, take the latest of the three first clicks and
  the earliest of the three last clicks. Count a channel if every
  train has ≥5 clicks strictly inside these bounds. Report coverage,
  how many have ≥2 such channels and how many also pass the original
  four-channel separation screen on all three pairs.
- On this intersection repeat the original counts and the 10% bound.
  Give a concrete false match with its row numbers, spacing distances,
  angles and overlap counts. These further cuts check robustness on
  the same data. They cannot establish identity or exclude every echo.
- For clarity also invert the original bound on the full panels and
  this intersection. Among strict I/J wins, the smallest radius that
  can recover 75% of all queries is the ceil(3N/4)th i distance in
  ascending order. If too few wins, impossible. Count all absent
  distances at or below it. Verify both bounds by a full sweep.
  Count exact I = K coincidences at the printed precision. For those
  queries even the two offered pairs of spacing values are identical.
