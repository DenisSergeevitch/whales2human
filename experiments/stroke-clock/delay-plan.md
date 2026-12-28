# Can a displaced sensor trace survive interpolation?

T-3809 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

After reading the two revision plans and reproducing the strict rotations,
masked scores and immediate impulses. Secondary diagnostic, decided
before calculating the displaced pulses. No change to the pass criteria.

Use exactly the 2.5 s strict cyclic support and all-click unit impulse
construction from artifact-plan.md. Move **all** wearer-labelled click
impulses 1 s later, including excluded calls. Round by the original
half-up rule after the shift. Keep a single unit at collisions and
drop out-of-file impulses. Compare 1 s earlier as a time-reversed
placement control. Keep the interpolation mask tied to **original**
annotations on both roles, unchanged. Other samples zero. Also report
immediate impulses after the same mask as a sanity check.

For each shift report both raw D and the residual against the same
admissible lag rotations. Require the residual for wearer schedules and
the residual difference between roles to reach or exceed **both**
observed values after interpolation, respectively .066971503 and
.088804903 at their higher sensor, and remain strictly positive
after every single group omission. Otherwise the construction fails
that comparison. Report the earlier control regardless. This threshold
compares summaries only. No threshold on raw D. No tuning of delays.
No calibration of impulse size, physical transfer or noise, no
inference that actual delayed traces are present.
