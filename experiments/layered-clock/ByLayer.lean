import Std

/- Algebra for a horizontal time-of-flight bound. The variational inequality
and the acoustic assumptions are separate, as explained in proof.md. -/

open Std Lean.Grind Lean.Grind.OrderedRing

namespace ByLayer

variable {F : Type} [Field F]

/-- Excess energy after splitting the horizontal displacement at a waypoint.
Sum this equality over two orthogonal horizontal coordinates. -/
theorem splice (x y B C : F) :
    (B+C)*(B*(x-y)*(x-y) + C*y*y) - B*C*x*x =
      ((B+C)*y-B*x)*((B+C)*y-B*x) := by
  grind

variable [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

/-- A nonnegative common multiplier can be cancelled if strictly positive. -/
theorem removeWeight (z p q : F) (positive : 0 < z) (ineq : z*p ≤ z*q) : p ≤ q := by
  by_cases good : p ≤ q
  · exact good
  · have h := mul_pos positive (show 0 < p-q by grind)
    grind

/-- The interval of admissible scale factors relating the two projections.
B is the integrated squared speed on the last segment and K on both.
The lower endpoint r is represented by the bound a ≥ r*S. -/
theorem multiplier (k a b S B K r m : F) (pa : 0 ≤ a) (pb : 0 < b)
    (kp : 0 ≤ k) (pr : 0 ≤ r) (pk : 0 < K) (ps : 0 < S)
    (short : a ≤ S) (endpt : r*S ≤ a)
    (low : k*b ≤ B) (high : B ≤ b) (sumlow : k*S ≤ K) (sumhigh : K ≤ S)
    (defn : b*K*m = B*a) :
    k*r ≤ m ∧ k*m ≤ 1 := by
  have p := mul_pos pb pk
  have h := mul_le_mul_of_nonneg_right low pa
  have i := mul_le_mul_of_nonneg_left endpt
    (mul_nonneg kp (show 0 ≤ b by grind))
  have j := mul_le_mul_of_nonneg_right sumhigh
    (mul_nonneg (mul_nonneg kp pr) (show 0 ≤ b by grind))
  have nonneg := mul_nonneg kp (show 0 ≤ b by grind)
  have u := mul_le_mul_of_nonneg_left high
    (mul_nonneg kp (show 0 ≤ S from le_of_lt ps))
  have v := mul_le_mul_of_nonneg_left short (mul_nonneg kp (show 0 ≤ B by grind))
  have t := mul_le_mul_of_nonneg_left sumlow (show 0 ≤ b by grind)
  have scale := congrArg (fun z : F ↦ k*z) defn
  change k*(b*K*m) = k*(B*a) at scale
  constructor
  · apply removeWeight (b*K) _ _ p
    grind
  · apply removeWeight (b*K) _ _ p
    grind

/-- With q ≤ 1/a and d nonnegative, w = q/(1+d*q) is at most 1/S. -/
theorem inverse (a S d q w : F) (_pos : 0 ≤ w) (pd : 0 ≤ d) (pq : 0 ≤ q)
    (small : S ≤ a+d) (lo : a*q ≤ 1) (defn : (1+d*q)*w = q) :
    w*S ≤ 1 := by
  have z : 0 < 1+d*q := by
    have p := mul_nonneg pd pq
    grind
  have h := mul_le_mul_of_nonneg_left small pq
  have scale := congrArg (fun z : F ↦ z*S) defn
  change (1+d*q)*w*S = q*S at scale
  apply removeWeight (1+d*q) _ _ z
  grind

/-- Harmonic weights cannot exceed their unweighted time budget. -/
theorem capacity (S b B C : F) (pb : 0 ≤ b) (pc : b ≤ S)
    (HB : 0 ≤ B) (HC : 0 ≤ C) (capB : B ≤ b) (capC : C ≤ S-b) :
    S*B*C ≤ b*(S-b)*(B+C) := by
  have h := mul_le_mul_of_nonneg_left capC (mul_nonneg pb HB)
  have i := mul_le_mul_of_nonneg_left capB (mul_nonneg (show 0 ≤ S-b by grind) HC)
  grind

/-- Convert the energy deficit to an unweighted bound for squared slope error. -/
theorem budget (a b S B C L d : F) (_pa : 0 ≤ a) (pb : 0 < b) (ps : 0 < S)
    (ta : a ≤ S) (tb : b ≤ S) (lag : S ≤ a+d)
    (hb : 0 < B) (hc : 0 ≤ C) (capB : B ≤ b) (capC : C ≤ S-b)
    (energy : S*(b*b*(B+C)*L) ≤ (S*S-a*a)*(B*C)) :
    b*S*L ≤ 2*d*(S-b) := by
  have bc := mul_nonneg (show 0 ≤ B by grind) hc
  have upper : S*S-a*a ≤ 2*S*d := by
    have u := mul_nonneg (show 0 ≤ S-a by grind) (show 0 ≤ S-a by grind)
    have v := mul_le_mul_of_nonneg_left lag (show 0 ≤ S by grind)
    grind
  have step := mul_le_mul_of_nonneg_right upper bc
  have first : b*b*(B+C)*L ≤ 2*d*B*C := by
    apply removeWeight S _ _ ps
    grind
  have h := capacity S b B C (by grind) tb (by grind) hc capB capC
  have g := mul_le_mul_of_nonneg_left h (show 0 ≤ 2*d by grind)
  have f := mul_le_mul_of_nonneg_left first (show 0 ≤ S by grind)
  apply removeWeight (b*(B+C)) _ _ (mul_pos pb (show 0 < B+C by grind))
  grind

/-- Rational bin test. L is the squared Euclidean norm of the difference of
the scaled horizontal directions. lo and hi bound 1/S below and 1/b above. -/
theorem response (a b S B C L d lo hi : F) (pa : 0 ≤ a) (pb : 0 < b) (ps : 0 < S)
    (ta : a ≤ S) (tb : b ≤ S) (lag : S ≤ a+d)
    (hb : 0 < B) (hc : 0 ≤ C) (capB : B ≤ b) (capC : C ≤ S-b)
    (energy : S*(b*b*(B+C)*L) ≤ (S*S-a*a)*(B*C))
    (lower : S*lo ≤ 1) (upper : 1 ≤ b*hi) :
    lo ≤ hi ∧ L ≤ 2*d*(hi-lo) := by
  have h := budget a b S B C L d pa pb ps ta tb lag hb hc capB capC energy
  have p := mul_pos pb ps
  have step : S-b ≤ (b*S)*(hi-lo) := by
    have v := mul_le_mul_of_nonneg_left lower (show 0 ≤ b by grind)
    have t := mul_le_mul_of_nonneg_left upper (show 0 ≤ S by grind)
    grind
  constructor
  · apply removeWeight (b*S) _ _ p
    grind
  · have w := mul_le_mul_of_nonneg_left step (show 0 ≤ 2*d by grind)
    apply removeWeight (b*S) _ _ p
    grind

end ByLayer
