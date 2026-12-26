# Timing-only audit of outside support for a proposed singleton

Prior #2165 used supplied future marks to extend two given pairs.
#2190 found the cost of withholding 1+6 proposals. Here ask whether
additional evidence for a singleton is even present beyond the seven
input marks before considering a waveform-only confirmation rule.

Use #2190 unmodified unclipped two-row examples with a true 1+6
reference partition. Show all and the correctly issued subset
separately. As challenges use only the primary single-row replacement
(fourth mark, highest eligible peak), showing all supported and the
subset issued as a singleton on that position. No role for synthetic
caller labels. Original endpoints remain unchanged in both arms.

Freeze two 600 ms flanks, before the first and after the last mark
as in the #2165 timescale. Require full flanks plus 20 ms of filter
context on each side for any later acoustic comparison. Exclude
positions within 10 ms inclusive of the endpoints. Rebuild #2166
global mark isolation from each source worksheet. Count trials with
another isolated mark of the true singleton's row in these flanks,
before, after and either. On replacements count other isolated marks
of any row without claiming support for the substituted peak.
Check reuse of contexts across windows and coverage by file and
day or #2166 block. No acoustic scoring or maximizing over horizons.

Require at least 12 correctly issued natural 1+6 cases with a local
supporting mark and full coverage across >=3 files and >=3 blocks,
including at least four per panel. Require at least 12 issued isolated
replacement controls per panel with the same full flanks. If either
condition fails report the local audit alone. Otherwise prepare a
separate waveform plan, using identical detector opportunity and no
outside timing labels as classifier features.
