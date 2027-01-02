# Follow-up freeze after the failed 1.6× test • 2027-01-02

The initial white and coloured runs got 144/144. Increasing only the
first reflection to 1.6× gave 61/144 and 69/144 false completions with
a missing reference component. This is development knowledge. Keep the
original functions as defaults. Change only echo gain estimation. Keep
all per-slot thresholds, generator, path rules and denominators fixed.

For every reference hypothesis and each offset, project the echo estimate
and the observed late window away from the two possible quadratures of
the second pulse at that offset. Fit one scalar by least squares over all
eight projected windows. Clamp to [0,2.5]. Compare hypotheses using the
original score with the fitted echo including its actual squared norm.
Multiply the predicted reference echo by the chosen scalar before local
testing. Estimate an independent witness scalar as the median of eight
local echo projection coefficients against predicted E, clipped to the same
range. If a denominator vanishes use zero. No deletion flags or cross-case
learning. A varying echo could defeat the common-gain assumption.

Run BOTH estimators on the same new 36 blocks per panel. All use coloured
beds as before, with indices starting at 3000, 4000 and 5000 instead of
0, 1000 and 2000. Use separate PCG64(1070000+index) continuous uniform
[0.5,1.9) gain draws on top of the original unit echo.

1. 'fixed' is a fresh nominal check, no gain change.
2. 'vary' draws two gains per block, first for the reference array and
   second for the witness. This is the primary comparison for this change.
3. 'drift' draws an 8 × 2 array in slot order, different gains per slot.

Expect a strict paired lead in aligned positives for 'vary' overall
and dropping each group, no new errors in controls and no loss on 'fixed'.
Apply all original absolute gates to every panel, even 'drift'. Report
slot errors even when a different slot prevents completion. No rescue of
the original result. This is a simulation series within #5996.
