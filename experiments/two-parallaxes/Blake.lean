import Std

/-!
Algebra of two horizontal triangles. All lengths in the finite-range theorems
are divided by the distance between recorders. Physical and trigonometric premises
are supplied outside Lean. No assumptions about the identity of an emitter.
-/
open Std Lean.Grind Lean.Grind.OrderedRing

namespace Blake

variable {F : Type} [Field F] [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F]
  [OrderedRing F]

/-- Horizontal energy comparison and reverse triangle after rotating the endpoint. -/
theorem contraction (a b U V x y K : F) (same : (a-b)*(a-b) ≤ V*V)
    (energy : V*V + 2*K*x*y ≤ U*U) : (a-b)*(a-b) + 2*K*x*y ≤ U*U := by
  grind

/-- The coefficient from T-4890 is uncapped. C bounds a/x, K bounds m²(1-cos φ). -/
theorem direct (a b U x y K C H : F) (pa : 0 < a) (px : 0 ≤ x) (py : 0 ≤ y)
    (ph : 0 ≤ H) (lower : a ≤ U+b) (upper : U ≤ a+b) (angle : a ≤ C*x)
    (coef : H*C ≤ K) (rotate : (a-b)*(a-b) + 2*K*x*y ≤ U*U) :
    H*y ≤ U+b-a := by
  have h₁ := mul_le_mul_of_nonneg_left angle ph
  have h₂ := mul_le_mul_of_nonneg_right coef px
  have h₃ := mul_le_mul_of_nonneg_right (show H*a ≤ K*x by grind) py
  have h₄ := mul_le_mul_of_nonneg_right upper (show 0 ≤ U+b-a by grind)
  by_cases ok : H*y ≤ U+b-a
  · exact ok
  · have h₅ := mul_pos pa (show 0 < H*y-(U+b-a) by grind)
    grind

/-- f,g are the sines of the parallax angles, q bounds the far sine for B below. -/
theorem coupling (x y f g q v : F) (px : 0 ≤ x) (py : 0 ≤ y)
    (sineA : x*f ≤ 1) (sineB : q ≤ y*g) (loss : g ≤ f+v) :
    q*x ≤ y+v*x*y := by
  have p := mul_le_mul_of_nonneg_right sineA py
  have r := mul_le_mul_of_nonneg_right sineB px
  have t := mul_le_mul_of_nonneg_right loss (mul_nonneg px py)
  grind

/-- Sufficient condition involving only linear constraints and the rotated-square bound. -/
theorem finite (a b U x y m K C q v r l s : F)
    (px : 0 ≤ x) (pu : 0 ≤ U) (radius : r ≤ y)
    (pl : 0 ≤ l) (ps : 0 ≤ s) (pm : s ≤ l*m) (slope : s*v ≤ K)
    (cost : 2*s*r+l*l ≤ 2*l*m*r) (gain : l*C ≤ (K-s*v)*r+s*q)
    (triangle : q*x ≤ y+v*x*y) (ha : a ≤ C*x) (hb : m*y ≤ b)
    (rotate : (a-b)*(a-b) + 2*K*x*y ≤ U*U) :
    l ≤ U+b-a := by
  have h₁ := mul_le_mul_of_nonneg_left triangle ps
  have h₂ := mul_le_mul_of_nonneg_right gain px
  have h₃ := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right radius px)
    (show 0 ≤ K-s*v by grind)
  have h₄ := mul_le_mul_of_nonneg_left radius (show 0 ≤ l*m-s by grind)
  have h₅ := mul_le_mul_of_nonneg_left ha pl
  have h₆ := mul_le_mul_of_nonneg_left hb pl
  have bound : 2*l*(a-b) + l*l ≤ 2*K*x*y := by grind
  by_cases ok : l ≤ U+b-a
  · exact ok
  · have h₇ := mul_pos (show 0 < l+a-b-U by grind) (show 0 < l+a-b+U by grind)
    grind

/-- Fixed coarse input bounds, one disjunct per day. No choice of listener latency. -/
theorem both (a b U x y : F) (px : 0 ≤ x) (pu : 0 ≤ U)
    (ha : 10*a ≤ 11*x) (hb : 935*y ≤ 1000*b)
    (day :
      (93 ≤ 100*y ∧ 64*x ≤ 100*y+54*x*y ∧ 100*(a-b)*(a-b)+92*x*y ≤ 100*U*U) ∨
      (109 ≤ 100*y ∧ 64*x ≤ 100*y+37*x*y ∧ 100*(a-b)*(a-b)+70*x*y ≤ 100*U*U)) :
    41 ≤ 100*(U+b-a) := by
  by_cases ok : 41 ≤ 100*(U+b-a)
  · exact ok
  · have p := mul_pos (show 0 < 41+100*(a-b)-100*U by grind)
      (show 0 < 41+100*(a-b)+100*U by grind)
    rcases day with ⟨hy, ht, hr⟩ | ⟨hy, ht, hr⟩
    · have t := mul_le_mul_of_nonneg_left hy px
      grind
    · have t := mul_le_mul_of_nonneg_left hy px
      grind

/-- Clock conversion for 25 ms, 2 ms per mark, 20 m and 20 m/s. h, g are in ms. -/
theorem forward (d w g h : F) (baseline : 250 ≤ d) (floor : 41*d ≤ 100*w)
    (gap : 4*g ≤ 43) (clock : 1000*w-1450*(g+29)-20000 ≤ 1470*h) :
    1691 < 100*h := by
  grind

/-- Reverse direction uses only the large signed gap and the triangle inequality. -/
theorem reverse (w g h : F) (triangle : 0 ≤ w) (gap : 16*g ≤ -3157)
    (clock : 1000*w-1450*(g+29)-20000 ≤ 1470*h) : 152 < h := by
  grind

/-- Follow-up to #4953. Time gaps and the four mark errors are in ms.
At P use the upper endpoint of measured B minus A, at Q the lower.
Each signed correction uses two delays at the same station. -/
theorem delayPair (w wp wq gp gq high low ap bp aq bq ea eb fa fb h k : F)
    (rangeP : w ≤ wp) (rangeQ : 0 ≤ wq) (gapP : gp ≤ high) (gapQ : low ≤ gq)
    (pickAP : ea ≤ 2) (pickBP : -2 ≤ eb) (pickAQ : -2 ≤ fa) (pickBQ : fb ≤ 2)
    (limitP : 1450*(high+(ap-bp)+33) < 1000*w) (limitQ : 33 < low+(aq-bq))
    (clockP : 1000*wp-1450*(gp+(ap-bp)+(ea-eb))-20000 ≤ 1470*h)
    (clockQ : 1000*wq-1450*(-gq+(bq-aq)+(fb-fa))-20000 ≤ 1470*k) :
    15 < h ∧ 15 < k := by
  grind

end Blake
