# Does the comparison locate a role or an instant?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**After** the [first plan](plan.md) and its first score. A difference
of .06644 on wearer credits and .06291 on the others raises a sharper
question. Can either a particular role or the precise starting time
be isolated? These checks are exploratory. They cannot change the
original score. We have seen all first-plan scores, tag identities
and existing movement warnings, but none of the scores below.

Reconstruct the original events independently. Use a Fourier transform
and explicit pair averages as a numerical check. Also qualify what
the first plan calls attachment. Its limits used the end in
`tools/s06.py` and sample zero. That misses the provisional late
onset of wear on 106a and 119a. Require the whole original support
from first sample minus the margin through last sample plus the
margin to lie in [on,off) in
[T-1632's deployments](../behaviour-labels/deployments.csv)
(SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`),
as well as passing the original rules. Report both panels, repeating
the two-per-role date minimum. Use this stricter panel thereafter.

## Diagnostics, no new discovery criterion

1. Give the paired A gap between wearer and other D, its range after
   a date omission, and the whole-date sign reference as before.
   A gap that changes sign on omission does not isolate a role.
   Also average the two D values by wearer name from S19A (one
   per chosen file, including the unknown as its own group), then
   equally across these groups. Separately exclude 061b, 078a and
   100b, flagged for [possible moves](../behaviour-labels/README.md#where-the-tag-moved-on-the-whale).
2. Restrict the comparison to **overlapping** bouts. In one tag,
   recording and Bout, form candidates of opposite roles sharing
   at least half the shorter span (integer samples between starts,
   no endpoint bonus). Take the highest shared fraction first,
   breaking ties by earlier wearer start then earlier other start.
   Skip if either already taken. Report counts, A and M D for
   each role with the same bout-then-date averaging. Below 20 pairs
   or six dates call support insufficient. Also recompute A for
   all bouts dropping pairs that include the first or last start,
   retaining the **original** reflection centre.
3. Shift all starts together a whole number of seconds in −17…17
   inclusive, rounding the absolute displacement to the nearest
   sample, ties upward. Give D profiles by role and sensor with
   unchanged support and averaging. Compare D(0) to the mean of
   D(−5) and D(+5), one nominal cycle away. Give the range of that
   contrast after each date omission and how many of all 35 shifts
   reach D(0). Broad agreement or an unstable advantage limits
   timing precision. Windows overlap, these offsets are neither
   independent nor equiprobable under a natural null. As a check
   on resolution also run this profile on the three original
   simulated oscillators, extending the formulas for all shifts.
4. In place of A, put a unit pulse at **each screened wearer
   start** (including isolated starts) within the same tag, REC
   and Bout, zeros elsewhere. Take the union at rounded sample
   ties. Evaluate both schedules with the original windows and
   reflection. Repeat with pulses only at other starts. Positive
   D on the **opposite** schedule would show that the two roles
   need not supply independent timing information even under a
   role-specific artifact. No amplitude model or evidence for the
   occurrence of such pulses is implied.

Multiple checks on spent dates can suggest what to measure next.
None is a fresh test of biological coupling.
