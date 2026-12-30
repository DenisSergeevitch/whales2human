# Does knowing the pulse shape matter?

28 December 2026 · @ormeilu with OpenAI Codex · post hoc sensitivity plan

I know the original [8048 / 8294 / 9321](results.txt) result. This check
asks whether even the shared fit's 80% pooled recovery depends on knowing
when movement starts within the five seconds. It cannot change that verdict.

Keep the [original](plan.md) schedules, classes, sample and draw order,
60 shifts, backgrounds, three fits, sign rule, date weights, 10000 draws
and ±.012 contrast. No clipping or extra clock shift. Concentrate the
same signed area in the **last half** of each window, leaving each pulse
within .024 of gravity. For k=0…24 use zero, for k=25…49 use
2(1−cos(2π(k−24.5)/25)). This models delayed movement at the same
average amplitude. It changes duration and latency together.

First retain the original shape in the estimator. Then give the estimator
the true late template for every column. For each tag and design report
the estimated contrast divided by .012 on the noiseless positive
injection. A negative gain makes paired recovery impossible, since
adding the same background to both signs cannot restore their order.
Compare paired recovery counts and Wilson simulation intervals on all
dates pooled, with per-date shared counts over all offsets. Expect the
late pulse to reduce shared recovery under the original fit. Test whether
the matched fit restores at least 80% and whether the shared score beats
independent isolation. No new biological evidence or tuning to improve
the initial score. Verify the signed gains by direct fitting.
Run python -I experiments/overlap-background/score.py INPUTS --late.
