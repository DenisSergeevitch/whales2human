# Joint parallax certificate and ablation, after the main result

Known already. Direct evaluation passes, adding every combination of accepted
subband choices and sample shifts failed under coarse ±6° estimates and passed
after projection. Preliminary hand bounds suggest an improvement using BOTH
horizontal triangles. On the same data, check all admissible readings at once by
putting each horizontal direction in the closed range from its smallest to its
largest measured value expanded by 6° independently. Add the shared ±10° heading
uncertainty at each station for the angles relative to the baseline. Include
both rival and original, and the separate T-4535 re-pick. Allow even mismatched
bands and the full ±64-tick gap shift, though these need not coexist.
Allow all admissible times independently of all direction choices.
Use only the upper elevation bound of the initiating ray at the short-gap
receiver. Retain the original delay, movement and clock conditions.

Normalize by the true horizontal station spacing d. For any proposed floor
l on the normalized forward detour, prove the finite-range sufficient conditions
described below with a rationally checked angle enclosure. Aim at l=0.41
because an adversarial 10.75 ms short gap needs 0.39875 at d=250 m.
Fix a weakened speed ratio >=0.935, caller upper factor C<=1.10. Use
y0>=.93/1.09 for B's relative range, K>=.46/.35 for the contraction factor,
q>=.64 for the far sine, v<=.54/.37 for the loss of parallax, and
s=.29/.30 for the nonnegative algebraic multiplier. If a quantity fails
its test, keep the failure. Distinguish manual candidate choice from proof.
Check the entire allowed set with inequalities. Test removing information
on the disputed far B bearing. If possible, supply a common explicit homogeneous
configuration satisfying the other ray caps and both station times for all
readings, at or below the threshold. This is an ablation, not an accepted
physical model. Check synthetic controls, signs and exact equality boundaries.

Let z=x/d, y=R/d, a,b,U scaled by 1450/d. Use y>=y0 and
y/z >= q - v y from comparing the two parallaxes.
If s<=l(m-l/(2y0)), K>=s v and (K-s v)y0 + s q >= l C,
then K z y + l m y - l²/2 >= l C z. With the rotated lower bound
U² >= (a-b)² + 2 K z y and a<=Cz, b>=m y, this implies U+b-a>=l.
