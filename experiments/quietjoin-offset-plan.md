# Can the ten neighboring clips fix the origin before opening the two queries?

T-789 · 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[The competing dates](quietjoin-rival-plan.md) matched ten of ten
neighboring lengths but failed the acoustic test at 0.5 s. We have
not measured the neighbors' power curves. A time offset common to
the clip extraction process might make the catalogue intervals
recognizable elsewhere. Keep the earlier failure. The alternative
is that duration labels alone do not identify the recorded contents.

Use files 488–492 and 495–499 only. For the entry at each ID plus
824 in S01 DominicaCodas.csv take all gap offsets from the first
mark. Search one shared first-mark location over [0.002, 0.998] s
in 0.1 ms steps, dropping times with incomplete windows. Maximize
the mean across files of the mean log power ratios over all marks
using exactly the previous pooled power rule. Prefer the earliest
maximum. Apply this frozen location unchanged to 493 and 494, then
repeat omitting each training file. No per-query fitting.

Use the same interior rank against all permutations, including
repeated orderings. Independently repeat the calculation. Require
both pooled ranks in the best 1% with all ten training files and
under every omission to call this acoustic support for the alternative
crop. Otherwise report only the duration correspondence. If a window
does not fit, abstain. Exact waveform overlap among nearby clips
can make files dependent. Check this using T02's shared-PCM groups.
Do not increase the count of independent dates. No source credit
without recording metadata.

Correction to the preceding plan's description of controls. Coda
4985 has nine clicks. Retain its full permutation result and
add the first five only for comparison to 4987. Leave the 0.5 s
anchor unchanged for these two known crops.
