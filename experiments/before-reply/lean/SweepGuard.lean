import Std

/-!
Propagation envelope for variable bearings. All inputs are in scaled lengths.
W=wR, loss=E R, p=m k, G=gR, lo=m²(k+w)R and hi=m²(1+w²+2kw)R².
P and Q are upper slant lengths at the common maximum height. The ray
inequalities are conditional inputs. This file proves the elimination step.
-/
namespace SweepGuard

private theorem square (a : Rat) : 0 ≤ a*a := by
  by_cases p : 0 ≤ a
  · exact Rat.mul_nonneg p p
  · have n : 0 ≤ -a := by grind
    have := Rat.mul_nonneg n n
    grind

private theorem root (x y : Rat) (ok : 0 ≤ x) (bound : y*y ≤ x*x) : y ≤ x := by
  by_cases p : y ≤ x
  · exact p
  · have := Rat.mul_pos (show 0 < y-x by grind) (show 0 < y+x by grind)
    grind

/-- Upper bound for a first arrival. The loss may be the full height
or the product of the height and half the maximum ray slope. -/
theorem caller (x a H s t L : Rat) (hor : 0 ≤ x) (alt : 0 ≤ a) (high : a ≤ H)
    (incline : a ≤ t*x) (pos : 0 ≤ t) (loss : 0 ≤ L)
    (cap : H ≤ L ∨ t*H ≤ 2*L) (first : s*s ≤ x*x+a*a) : s ≤ x+L := by
  apply root _ _ (by grind)
  cases cap with
  | inl h =>
    have := Rat.mul_nonneg (show 0 ≤ L-a by grind) (show 0 ≤ L+a by grind)
    have := Rat.mul_nonneg hor loss
    grind
  | inr h =>
    have t1 := Rat.mul_nonneg (show 0 ≤ t*x-a by grind) alt
    have t2 := Rat.mul_nonneg (show 0 ≤ H-a by grind) (Rat.mul_nonneg pos hor)
    have t3 := Rat.mul_nonneg (show 0 ≤ 2*L-t*H by grind) hor
    have := square L
    grind

/-- The lower difference of slants occurs at the common upper height. -/
theorem slants (m b d P Q : Rat) (speed : m ≤ 1) (b0 : 0 ≤ b)
    (q0 : 0 ≤ Q) (top : b ≤ P) (large : Q ≤ P)
    (compare : P*P+d*d ≤ Q*Q+b*b) : m*P-Q ≤ m*b-d := by
  have help := Rat.mul_nonneg b0 q0
  have dd := square d
  have left := root (Q+b) P (by grind) (by grind)
  have rearrange := Rat.mul_nonneg (show 0 ≤ P-b by grind) (show 0 ≤ P-Q by grind)
  have right := root (Q+b-P) d (by grind) (by grind)
  have := Rat.mul_nonneg (show 0 ≤ 1-m by grind) (show 0 ≤ P-b by grind)
  grind

/-- Uniform bound after contraction to a horizontally shifted endpoint. -/
theorem contract (U s z d x W L G lo hi : Rat) (far : W ≤ x)
    (positive : 0 ≤ U) (other : 0 ≤ z) (slant : W ≤ d)
    (allow : 0 ≤ L) (first : s ≤ x+L) (tri : s ≤ z+d)
    (rise : 0 ≤ G) (linear : G ≤ lo) (intercept : G*G+2*G*L ≤ hi)
    (compression : z*z+hi+2*lo*(x-W) ≤ U*U) : s-d+G ≤ U := by
  let v := max (s-d) 0
  have vz : v ≤ z := by unfold v; grind
  have floor : s-d ≤ v := by unfold v; grind
  have n : 0 ≤ v := by unfold v; grind
  have cap : v ≤ x-W+L := by unfold v; grind
  have sq := Rat.mul_nonneg (show 0 ≤ z-v by grind) (show 0 ≤ z+v by grind)
  have inc := Rat.mul_nonneg (show 0 ≤ lo-G by grind) (show 0 ≤ x-W by grind)
  have lv := Rat.mul_nonneg (show 0 ≤ x-W+L-v by grind) rise
  have := root U (v+G) positive (by grind)
  grind

/-- Any individual valid displacement gives a necessary delay condition.
Then the maximum over a finite list is valid for the same geometry. -/
theorem timeLimit (R x U s z d b P Q m p W L G lo hi K e dt : Rat)
    (speed : m ≤ 1) (m0 : 0 ≤ m) (projection : p ≤ 1) (radius : 0 ≤ R)
    (away : R ≤ b) (positive : 0 ≤ U) (other : 0 ≤ z) (q0 : 0 ≤ Q)
    (top : b ≤ P) (large : Q ≤ P) (compare : P*P+d*d ≤ Q*Q+b*b)
    (slant : W ≤ d) (allow : 0 ≤ L) (first : s ≤ x+L) (chord : m*R+p*x ≤ U)
    (rise : 0 ≤ G) (linear : G ≤ lo) (intercept : G*G+2*G*L ≤ hi)
    (tri : W ≤ x → s ≤ z+d)
    (compression : W ≤ x → z*z+hi+2*lo*(x-W) ≤ U*U)
    (nearBound : K ≤ 2*m*R-L-W*(1-p)) (farBound : K ≤ G+m*P-Q)
    (prior : U+m*b-s ≤ 1450*dt+e) : K ≤ 1450*dt+e := by
  by_cases far : W ≤ x
  · have diag := slants m b d P Q speed (by grind) q0 top large compare
    have core := contract U s z d x W L G lo hi far positive other slant allow first
      (tri far) rise linear intercept (compression far)
    grind
  · have now := Rat.mul_nonneg (show 0 ≤ W-x by grind) (show 0 ≤ 1-p by grind)
    have range := Rat.mul_nonneg (show 0 ≤ b-R by grind) m0
    grind

end SweepGuard
