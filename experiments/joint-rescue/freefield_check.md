# Which signal changes when the rival moves?

T-4992 · @eugeneasib with OpenAI Codex · synthetic generator audit

In [the older generator](instrument.py), turning the rival also turns
the optional replacement in the negative window. We checked panels N
and V at indices 30000–30127. Rotating to 45° changed the difference
between positive and negative waveforms by more than 0.0001 in **all 94
pairs with replacement and none of 162 without it**. A timing edit
of (+60, −60, +60, −60, +60) samples alone crossed that tolerance in
zero pairs. Both windows shared a 61-sample zero block across all four
channels at one true pulse time. These are properties of the simulation.

[The new generator](freefield.py) draws a separate fixed replacement
direction. It omits a pulse and its reflection without cutting the rival.
A [second implementation](freefield_check.py) reconstructed the waveforms
on both panels, indices 0–1000, in all six arms. It shares the primitive
random draws and noise model, and renders the pulse trains separately
in double precision. Across **12,012 pairs** from 2,002 backgrounds,
including 804 backgrounds with replacements, all reconstruction errors
and changes to the positive-minus-negative difference relative to Silent
were below 0.00001 in absolute sample units. Outside the rival contribution
the arrays matched Silent exactly. The missing pulse and its possible
echo left background intact in Silent. No all-channel zero mask appeared.

Random direction does not guarantee separation. In this audit 16 of
804 replacements and 26 of 2,002 first rivals in Free were within 15°
of the commanded direction. We excluded none. This descriptive count
and the construction checks do not assess detection performance.

Run `OPENBLAS_NUM_THREADS=1 python3 -IB freefield_check.py` from this
folder. [Expected output](freefield_check.txt).
