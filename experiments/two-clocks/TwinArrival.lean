import Std

/- Conditional propagation bounds. No calibration, waveform or animal identity is assumed
   verified by these theorems. Time is in seconds and lengths are in metres. -/
open Std Lean.Grind Lean.Grind.OrderedRing

namespace TwinArrival

variable {R : Type} [Field R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R]
  [OrderedRing R]

/-- With p = AX, q = BX, s = AB and z the cosine of AXB, remove the unknown range p. -/
theorem projection (p q s z k : R) (hq : 0 ≤ q) (hs : 0 ≤ s)
    (lo : -1 ≤ z) (hi : z ≤ 1) (cap : k ≤ 1 - z)
    (cosine : s*s = p*p + q*q - 2*p*q*z) :
    k*q ≤ s + q - p := by
  have h1 := mul_nonneg (show 0 ≤ 1-z by grind) (show 0 ≤ 1+z by grind)
  have h2 := mul_nonneg h1 (mul_nonneg hq hq)
  have h3 := mul_le_mul_of_nonneg_right cap hq
  by_cases small : p-q*z ≤ s
  · grind
  · have h4 := mul_pos (show 0 < p-q*z-s by grind) (show 0 < p-q*z+s by grind)
    grind

/-- d is the emission gap. The listener can hear at time l relative to B's emission.
The ear-to-source allowance grows by at most v times the absolute value of l. -/
theorem budget (p q s c v d l g e h : R) (speed : 0 ≤ v) (slow : v ≤ c)
    (window : 0 ≤ h) (heard : l ≤ h) (recorded : c*d + q - p ≤ c*g)
    (motion : (l ≤ 0 ∧ s ≤ c*(d+l) + e - v*l) ∨ (0 ≤ l ∧ s ≤ c*(d+l) + e + v*l)) :
    s + q - p ≤ c*(g+h) + e + v*h := by
  cases motion with
  | inl past =>
    have a := mul_nonneg (show 0 ≤ c-v by grind) (show 0 ≤ -l by grind)
    have b := mul_nonneg (show 0 ≤ c+v by grind) window
    grind
  | inr future =>
    have a := mul_nonneg (show 0 ≤ c+v by grind) (show 0 ≤ h-l by grind)
    grind

/-- Unknown heading: a necessary condition using only the two local aperture bounds. -/
theorem two (x y k j d u v : R) (base : d ≤ x+y) (a : k*x ≤ u) (b : j*y ≤ v)
    (hk : 0 ≤ k) (hj : 0 ≤ j) :
    d*k*j ≤ j*u + k*v := by
  have r := mul_le_mul_of_nonneg_right base (mul_nonneg hk hj)
  have p := mul_le_mul_of_nonneg_left a hj
  have q := mul_le_mul_of_nonneg_left b hk
  grind

/-- The sine rule q*t = D*b is input. b is the sine of the opposite station
angle and t the sine of parallax. This form does not divide by a small sine. -/
theorem distance (q D b t Dmin low high : R) (rule : q*t = D*b)
    (base : Dmin ≤ D) (positive : 0 ≤ Dmin) (valid : 0 ≤ low)
    (opposite : low ≤ b) (parallax : t ≤ high) (hq : 0 ≤ q) :
    Dmin*low ≤ q*high := by
  have a := mul_le_mul_of_nonneg_right base valid
  have e := mul_le_mul_of_nonneg_left opposite (show 0 ≤ D by grind)
  have f := mul_le_mul_of_nonneg_left parallax hq
  grind

/-- Combine a lower range certificate with a strict budget violation.
No inference is made on equality. -/
theorem excluded (p q s z k c v d l g e h D b t Dmin low high : R)
    (hq : 0 ≤ q) (hs : 0 ≤ s) (lo : -1 ≤ z) (hi : z ≤ 1)
    (hk : 0 ≤ k) (cap : k ≤ 1 - z) (cosine : s*s = p*p + q*q - 2*p*q*z)
    (speed : 0 ≤ v) (slow : v ≤ c) (window : 0 ≤ h)
    (recorded : c*d + q - p ≤ c*g)
    (motion : (l ≤ 0 ∧ s ≤ c*(d+l) + e - v*l) ∨ (0 ≤ l ∧ s ≤ c*(d+l) + e + v*l))
    (rule : q*t = D*b) (base : Dmin ≤ D) (positive : 0 ≤ Dmin)
    (valid : 0 ≤ low) (opposite : low ≤ b) (parallax : t ≤ high) (sine : 0 ≤ high)
    (gap : high*(c*(g+h) + e + v*h) < k*(Dmin*low)) :
    h < l := by
  have angular := projection p q s z k hq hs lo hi cap cosine
  have lower := distance q D b t Dmin low high rule base positive valid opposite parallax hq
  have range := mul_le_mul_of_nonneg_left lower hk
  by_cases late : l ≤ h
  · have upper := budget p q s c v d l g e h speed slow window late recorded motion
    have a := mul_le_mul_of_nonneg_left angular sine
    have m := mul_le_mul_of_nonneg_left upper sine
    grind
  · grind

end TwinArrival
