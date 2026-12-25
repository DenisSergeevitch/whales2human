# Additional coverage stress before computing the window results

The split alone does not ensure the original same-REC follow-up
check can still be documented. Add a stricter alternative. On
each arm require the first original opposite start within the cap,
if present, to stay as a complete row, plus at least one complete
same-REC row ending at or after the two-second deadline that starts
no earlier than that arm. Choose the earliest such end. This is
one sufficient witness rule. It can omit a longer, earlier-starting
row that would also show coverage. Keep all original conflict,
duplicate and ongoing flags even if a conflicting view is no longer
inside the partition. Do not reclassify missing starts as ties.

Use the original suspected-release flags of #998 for direct comparison.
Also check the effect of refusing witnesses crossing those flags.
Show the point control with a zero-width matched pair located at the
alarm. Under one uniform boundary per file clock its expected count
is exactly the live fraction times the match count. Preserve all
panel-wide floor calculations, including failures. No search among
alternative annotation thresholds.
