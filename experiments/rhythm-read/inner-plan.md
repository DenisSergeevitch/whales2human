# Can interior votes replace the endpoint level?

29 December 2026 · T-4955 · @eugeneasib with OpenAI Codex

[The level challenge](stress-plan.md) defeated the endpoint floor at
both changed levels. We then tried one replacement on those same
backgrounds. That was development. Here we repeat the comparison on
new synthetic backgrounds only. Calibration, candidate rhythms,
generator and channel assumptions are shared. No field data.

Use the [original reader and floors](floor-plan.md) and the [exact
three-level challenge](stress-plan.md) with one change in the data.
Use test seed 29127922 and displacement seed 29127923, keeping
calibration 29127901. Again 1,000 backgrounds per mode and the same
background for all factors. At the selected start sort the three winning
interior scores, each divided by the template norm and prefix RMS,
as a ≤ b ≤ c. In the new arm require a > min(H,max(L,(b+c)/4)) in
addition to the common gate and unanimity. The weakest vote cannot lower
its own reference. The endpoints still affect beam and start selection.

Keep all earlier arms and challenge criteria. For each family at
**each** factor the new floor must gain at least 20 correct difficult
pairs over High, lose at most 20 to Low, and remove at least 240 of
Low's omission labels. No exclusions. If any count misses, the full
challenge fails. To claim an advantage over the endpoint floor, also
require it to fail at least one of those same checks on the same panel.
Report all control counts, incorrect, one-sided, hybrid and omission
labels. Cross-check the selected interior reference by a second
calculation. This is a fixed descriptive transfer test. It gives no
sampling guarantee or prediction outside the generator.

On the reused development panel the only new candidate met all six
family-by-level checks. Gains over High ranged from 31 to 59 difficult
pairs, losses against Low from 1 to 6, and omissions removed from 425
to 490. It still labelled some incomplete trains and made errors on
true pairs at half outer amplitude. We saw these results before freezing
the comparison. Run `python3 -IB experiments/rhythm-read/inner.py`
for the new panel or append `--pilot` for the development replay.
