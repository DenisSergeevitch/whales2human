# Do the selected times matter for continuing B's motion?

2 January 2027 · second exploratory diagnostic, after the [direction check](CHECK.md).
At phase zero on Dominica the learned G and P triggers with B's last
direction saved .00614469 and .00565165. The original prediction failed.
We have also seen #5733's displaced panels with A direction. This check
cannot qualify as held.

Keep the trained model, detectors, rows and masks from [the plan](PLAN.md).
Test both detectors and both G and P triggers. Use the same probability
update with B's sign from the step ending at t. On the full issued panel
with measured outcomes, compare updating at the chosen times to updating
at every decision, including continued pauses, or never updating (C).
Also compare updating only when the pressure rule passes regardless
of opening. Report gains against C, total changed binary decisions and
the number that became correct. For P include failures and unavailable
pressures in all denominators, leaving them at C for P and the pressure
alternative. H, persistence and C are as before. No movement refitting.

**Timing comparison.** On each fixed scored panel reassign the same
number of triggers within each ordered direction and sign of B's
latest step. Keep B times and outcomes fixed. For P only permit reassignment
to pressure-passing rows. For G all scored rows can receive an update.
This is a hypothetical time control ignoring A's sound state and stability.
An assigned time only changes the odds by B's sign. Report exact number
of allocations, number of rows free to change, and average reassigned
gain by weighting each eligible row by that stratum's update fraction.
For ≤1,000,000 allocations enumerate and report fraction as good or
better than observed (include ties within 1e−12 in weighted gain).
Larger sets get only the exact mean. Compare with conditioning also on
the sign of A's last available step. Correlated observations, dive
phase and nonexchangeability preclude a population p value.

Use the Norwegian 241 and 248 primary panels and repeat on Dominica
at local seconds 0, 15, 30 and 45 of each minute with a common phase
for all devices. As in #5733, take fresh pressure histories and issue
clocks at that phase, no list trim for Dominica. Repeat phase zero
deleting one date at a time. Never pool phases. Primary diagnostic
is learned P, all others sensitivities. An incentive to test on fresh
encounters requires it to beat C, H, persistence, the pressure-only
update and updating always, score above both allocation averages on
all four grids and all deletions, and save something over C on 241.
Report failures even if sparse. The known-one-wearer panel is a control.
Treat this as a check of time selection conditional on prior forecasts,
never as evidence for intentional signaling.
