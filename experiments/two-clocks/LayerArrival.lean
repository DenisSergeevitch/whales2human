import Std

/- Conditional algebra for a horizontal contraction in vertically stratified water.
Physical paths, Snell's invariant and the input angular intervals are external hypotheses. -/
open Std Lean.Grind Lean.Grind.OrderedRing

namespace LayerArrival

variable {F : Type} [Field F] [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F]
  [OrderedRing F]

/-- Transform the horizontal distance to |x - R| without changing either depth. -/
theorem saving (x R L k : F) (law : (x-R)*(x-R)+2*k*x*R ≤ L*L)
    (pos : 0 ≤ x) (nonneg : 0 ≤ R) (coef : 0 ≤ k) :
    (x-R)*(x-R) ≤ L*L := by
  have a := mul_nonneg coef (mul_nonneg pos nonneg)
  grind

/-- y is an upper envelope of max(s-b,0) in the contracted path estimate.
w is the nonnegative desired distance gain, no larger than b. -/
theorem shift (s b y U w : F) (ps : 0 ≤ s) (pu : 0 ≤ U) (pw : 0 ≤ w)
    (cap : w ≤ b) (py : 0 ≤ y) (leg : s-b ≤ y)
    (contract : y*y + 2*w*s ≤ U*U) :
    s-b+w ≤ U := by
  by_cases ok : s-b+w ≤ U
  · exact ok
  · have strict := mul_pos (show 0 < s-b+w-U by grind) (show 0 < s-b+w+U by grind)
    by_cases far : b ≤ s
    · have a := mul_nonneg (show 0 ≤ y-(s-b) by grind) (show 0 ≤ y+(s-b) by grind)
      have h := mul_nonneg pw (show 0 ≤ 2*b-w by grind)
      grind
    · have a := mul_nonneg (show 0 ≤ s-b+w by grind) (show 0 ≤ w-(s-b+w) by grind)
      have h := mul_nonneg pw (show 0 ≤ s-(s-b+w) by grind)
      have m := mul_nonneg py py
      have n := mul_nonneg ps pw
      grind

/-- A permissible coefficient g can be selected without estimating the caller's range x.
M denotes m² times the angular factor. s = uT(A,X), U = uT(A,B). -/
theorem lower (x R b s y U M g m A B : F) (px : 0 ≤ x) (pr : 0 ≤ R)
    (ps : 0 ≤ s) (py : 0 ≤ y) (pu : 0 ≤ U) (height : R ≤ b)
    (source : s ≤ A*x) (listener : b ≤ B*R) (speed : m ≤ 1)
    (pos : 0 ≤ g) (cap : g ≤ 1) (coef : g*A ≤ M) (leg : s-b ≤ y)
    (contract : y*y+2*M*x*R ≤ U*U) :
    (g - (1-m)*B)*R ≤ U + m*b - s := by
  have a := mul_le_mul_of_nonneg_left source pos
  have h := mul_le_mul_of_nonneg_right coef px
  have b1 := mul_le_mul_of_nonneg_right (show g*s ≤ M*x by grind) pr
  have k := mul_le_mul_of_nonneg_right cap pr
  have c := shift s b y U (g*R) ps pu (mul_nonneg pos pr) (by grind) py leg (by grind)
  have t := mul_le_mul_of_nonneg_left listener (show 0 ≤ 1-m by grind)
  grind

end LayerArrival
