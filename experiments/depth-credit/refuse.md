# Keep all 334 recordings and refuse every uncertain win

2 January 2027 · exploratory stress after seeing [challenge.txt](challenge.txt),
not a new prediction. On 1,898 pairs the worst signed assignment still saved
15.04%. But keeping only those pairs changes weights and omits entire files.
The 187 unanchored rows represent 14.22% of the original score weight, and
movement credit for them is not identified. Is the *positive score* itself
fragile to refusing them credit, without assuming limits from another sea?

Use the same T-4784 H and P on all 2,085 measured y, equal files then equal
rows as in [the challenge](challenge.md). Keep every missing-x row's y and
H squared loss unchanged. Keep its P loss too if worse, otherwise replace
it by the H loss. This is adverse bookkeeping, not an implementable predictor.
No assumption about the missing x. On complete transitions apply:

1. Actual steps, then the exact worst sign test of challenge.md (now include
   the fixed penalties and H denominator of the missing-x rows in every sum).
2. More severely, let an adversary reallocate even the sizes of all known
   steps within one budget. Write z=x+d, using the **full** panel weights w.
   Keep sum w d² ≤ R² = sum w(y−x)² over paired rows. For q ≥ 0 the minimum
   of total G minus q times total H loss is the missing-x margin plus
   `sum w[G(x)−q(H−x)²] − q R² − 2 R ||(P−H)+q(H−x)||w` on the paired rows,
   with weighted norm sqrt(sum w v²). This follows by expanding squared
   losses. Attain it with d opposite that vector and norm R (any direction
   if zero). No clipping or trajectory constraints. Check the denominator
   is positive. If the margin is negative at zero, report no positive lower
   bound; otherwise bisect [0,1] 60 times. Verify the minimizing assignment
   against direct errors and repeat both tests omitting each scored block,
   rebuilding weights and R. Keep the 5% parent benchmark for context only.

Run `python3 -I experiments/depth-credit/refuse.py "$out/issued.csv"`.
If the floor is positive, that much of this score can stand without either
correct step directions or any gain on unanchored cases. This cannot recover
unmeasured steps, prove the cues have no directional information or constrain
the 1,498 issues with missing y.
