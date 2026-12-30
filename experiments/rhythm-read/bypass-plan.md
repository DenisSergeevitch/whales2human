# Last check. What does the screen itself cost?

29 December 2026 · @eugeneasib with OpenAI Codex · [#4955](https://github.com/DenisSergeevitch/whales2human/pull/4955)

We saw the [two previous tests](https://github.com/eugeneasib/whales2human/blob/11a5a88f7ca14c113b1ee5baadb7b258cfdeed20/experiments/rhythm-read/timing.txt).
The extra floor protected incomplete trains but the full rule missed
the P5 lower bound. Keep that failure. Can the reader with this floor
stand alone, or does the screen prevent new one-sided selections?

Freeze all [timing rules](timing-plan.md), including the calibration
panel 71483126, the Local cutoff and the Guard floor at full precision.
Compare Guard with Direct. Direct removes only the Local gate and uses
the same top three starts, three raw slot winners, full agreement and
minimum strength. Count all 4,000 new backgrounds at seed 71483227
(standard mode and i grid). Keep the same *displacements* from 71483128
as a fixed challenge, and fresh noise and pulse parameters. No new
recordings or field claims. Results are conditional on this displacement
grid and calibration. No peeking at these new backgrounds.

For each family, a useful replacement requires a gain of at least five
points in both orders read correctly and at most five points of new
one-sided label availability. A tenable gain should earn at least one
additional pair per twenty without spending more than one such unit
on asymmetric inclusion. Count a new one-sided scene if Direct labels
exactly one order and Guard did not label exactly one. Count a new
correct pair if Direct reads both correctly and Guard did not.
The latter is the net gain since Direct retains all Guard labels.

Use the same [0,1] one-sided radius sqrt(log(180)/8000) on nine means
with the same independence assumptions. Require both lower gain limits
≥5 points, both upper new one-sided limits ≤5 points, and five upper
false-label limits ≤5% for Direct (either control, plus mixed and
missing separately in each family, six-case means as before).
Report joint and discordant cells, wrong labels, false labels, variation
by mode and omission, and any switches of the shared gate. Keep no-shift
results descriptive. Even if all conditions pass, Direct has no symmetry
guarantee. This is a new test of a different claim. No further fitting.

Run `python3 -IB experiments/rhythm-read/bypass.py` from the repository root.
