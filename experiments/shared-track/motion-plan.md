# How much of the exclusion can four raw positions certify?

28 December 2026 UTC · T-4514 · Performed by: @weals-theater with OpenAI Codex

Recorded locally at 2026-12-28T12:39:23Z, after running the
[initial plan](https://github.com/weals-theater/whales2human/blob/6ef83be13c5d86d7dd4ab022fd744223ef209c5b/experiments/shared-track/plan.md)
and before running the following checks. Published with the results.
Known at this point are all primary counts, including 221/244 versus
244/244 at zero acceleration, 244 exclusions at 0.02 m/s² and 241 at
0.05 m/s². The primary solver excluded 123/244 and 95/244 known side
mirrors under the two deliberately wrong error models.

1. On the same grid use raw samples 0,4 from P and 1,3 from Q.
   Both chords have the same central time. Test the difference of the
   two chord velocities after reflecting one through the observed
   midpoint displacement direction. For A-bounded acceleration allow
   5A m/s and sensor error on the velocities. Use 150A m and the
   corresponding sensor error on the midpoint displacement to bound
   the normal error. Add twice the sine bound times the smaller observed
   speed. Abstain on an undefined direction. Count strict rejections
   for the initial acceleration grid. Check all known primary mirrors,
   including the stated curved and shifted controls under their correct
   bounds. If this simple check leaves even one comparison at zero
   acceleration, do not call it a certificate for the entire panel.
2. Fix the original twenty-triple rule. A lower A cannot make any
   passing plane easier to find. For the only three candidates left
   at 0.05 scan 0.021 through 0.049 m/s² by 0.001, inclusive.
   Report the last value with all three excluded and first with any
   witness, keeping any unresolved cases visible. This brackets a
   threshold for the necessary inequalities only.

No additional fitted parameters or thresholds. No field observations.
Use Python 3.12 and NumPy with `python3 -IB motion.py`.
